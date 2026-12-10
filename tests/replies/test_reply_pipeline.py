"""The Reply pipeline, tested once for every job: Reply admission before the
model call, the posts set aside, the stop on an unreadable state file or at
bedtime, the rate-limit stop, the spacing wait, the log after ship. The
model is the fake LLM, the chokepoint a stub in twitter_client; Reply
admission, the Replied store, the ledger and the engagement log are real
(tests/conftest.py points their files at tmp_path)."""
import json
import math
from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from src.core import config
from src.core.llm_client import LLMResult
from src.core.state_errors import StateUnreadable
from src.guards import replied_store
from src.guards.active_hours import OutsideActiveHours
from src.replies import reply_pipeline as rp
from src.x import x_urls
from src.x.confirmed_write import WriteOutcome
# The real chokepoint, before the chokepoint fixture replaces it.
from src.x.twitter_client import reply_to_tweet as REAL_REPLY_TO_TWEET
from tests.helpers import USAGE_LIMIT, fresh, stop_requested
from tests.replies.fakes import EXHAUSTED as RATE_LIMITED, logged

FAILED_CALL = LLMResult(1, "", "model down")
MODES = [pytest.param(False, id="in-turn"), pytest.param(True, id="pipelined")]


def job(**options):
    from src.core.llm_client import Surface
    from src.replies.reply_generator import ReplyCall

    call = ReplyCall("Parent: {tweet_text}", Surface.REPLY_ON_AI_CLI, "TEST", dossier=False)
    options.setdefault("reply_call", lambda author: call)
    return rp.Job(options.pop("name", "test_job"), "TEST", **options)


def candidate(url, text):
    return rp.Candidate(url, text, f"TEST/{text}")


def run(the_job, candidates, cycle=None, **budgets):
    return rp.run(the_job, candidates, cycle or rp.Cycle(), **budgets)


def set_aside(name="test_job"):
    return rp._skipped.get(name, set())


def corrupt_replied_store():
    with open(config.REPLIED_FILE, "w") as f:
        f.write("[")


def test_prepared_search_reply_uses_si_before_length_checks_and_logging(chokepoint):
    draft = "Artificial Intelligence needs better evals."
    expected = "Super Intelligence needs better evals."
    item = rp.Candidate(fresh("someone"), "AI source text", "search", reply=draft)
    assert run(job(text_bounds=(25, len(expected))), [item]) == 1
    assert chokepoint.calls[0].text == expected
    assert logged()[0].text == expected
    assert item.text == "AI source text"


@pytest.mark.parametrize("outcome", list(WriteOutcome))
def test_pipeline_diagnostics_distinguish_confirmed_uncertain_and_dry_runs(llm, chokepoint, outcome):
    from src.core import reply_diagnostics
    chokepoint.answer = outcome
    assert run(job(), [candidate(fresh("builder"), "SI model needs evaluation")]) == int(bool(outcome))
    shown = reply_diagnostics.snapshot()["stages"]
    assert shown["send"][outcome.value]["count"] == 1
    assert shown["generation"]["written"]["count"] == 1
    assert len(logged()) == int(bool(outcome))


def test_timeout_is_measured_without_a_send_and_telemetry_failure_cannot_hide_success(monkeypatch, llm, chokepoint):
    from src.core import reply_diagnostics
    llm.default = LLMResult(124, "", "timeout")
    run(job(), [candidate(fresh("builder", n=1), "SI model needs evaluation")])
    assert reply_diagnostics.snapshot()["stages"]["generation"]["timeout"]["count"] == 1
    assert chokepoint.sent == []
    def fail(*args, **kw):
        raise OSError("optional measurement failed")
    monkeypatch.setattr(reply_diagnostics.TRACKER, "record", fail)
    llm.default = "Inference batching can improve throughput 🙂"
    assert run(job(), [candidate(fresh("builder", n=2), "SI model needs evaluation")]) == 1
    assert len(logged()) == 1


# --- Reply admission comes first ----------------------------------------------


@pytest.mark.parametrize("pipelined", MODES)
@pytest.mark.parametrize("prepared", [False, True])
def test_excluded_parent_never_generates_or_sends_even_a_prepared_reply(llm, chokepoint, pipelined, prepared, monkeypatch):
    from dataclasses import replace
    from src.core import account
    profile = replace(account.current(), reply_excluded_handles=("elonmusk",))
    monkeypatch.setattr(account, "current", lambda: profile)
    parent = fresh("ElonMusk")
    item = rp.Candidate(parent, "A new SI model", "feed", reply="A prepared answer." if prepared else None)
    assert run(job(pipelined=pipelined), [item]) == 0
    assert llm.calls == [] and chokepoint.sent == []
    assert parent in set_aside() and not replied_store.load_replied()


@pytest.mark.parametrize("pipelined", MODES)
def test_admission_comes_before_the_generation(llm, chokepoint, blocked_pgm_pm, pipelined):
    answered = fresh("someone", n=1)
    replied_store.claim(answered)
    refused = {
        fresh("pgm_pm", n=2): "post blocked",
        fresh(config.BOT_HANDLE, n=3): "post own",
        answered: "post answered",
        "https://x.com/i/web/status/" + x_urls.status_id(fresh("x", n=4)): "post no author",
    }
    ok = fresh("someone", n=5)
    candidates = [candidate(u, t) for u, t in refused.items()] + [candidate(ok, "post admitted")]

    assert run(job(pipelined=pipelined), candidates) == 1

    assert llm.parents("post admitted", *refused.values()) == ["post admitted"], \
        "no generation for a post admission refuses"
    assert chokepoint.sent == [ok]
    assert set_aside() == set(refused) | {ok}, "definitive refusals and answered posts are set aside"


def test_a_temporary_refusal_stays_replayable(llm, chokepoint, settings_override, conversation_account):
    from src.guards import action_guard
    from src.guards.reply_admission import Refusal

    settings_override(DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY=1)
    action_guard.record(action_guard.DEBATE_TURN, target="capped")
    capped, admitted = fresh("capped", n=1), fresh("someone", n=2)
    cycle = rp.Cycle()

    run(job(debate_turn=True), [candidate(capped, "post capped"), candidate(admitted, "post admitted")], cycle)

    assert llm.parents("post capped", "post admitted") == ["post admitted"]
    assert [(c.url, c.debate_turn) for c in chokepoint.calls] == [(admitted, True)]
    assert set_aside() == {admitted}, "the Debate turn cap is temporary"
    assert cycle.refusals == {Refusal.DEBATE_TURN_CAP.value: 1}, "counted for the job's summary"


@pytest.mark.parametrize("pipelined", MODES)
def test_a_cycle_says_where_its_candidates_went(llm, chokepoint, pipelined):
    """2026-12-09: lanes read dozens of posts and sent nothing, and nothing said why; the cycle's closing line
    now names its candidates and the reasons they were dropped."""
    answered, ok = fresh("someone", n=1), fresh("other", n=2)
    replied_store.claim(answered)
    cycle = rp.Cycle()
    run(job(pipelined=pipelined), [candidate(answered, "post answered"), candidate(ok, "post admitted")], cycle)
    run(job(pipelined=pipelined), [candidate(ok, "post admitted")], cycle)
    text = rp.funnel(cycle)
    assert text.startswith("3 candidate(s); dropped: ") and "set aside before 1" in text


def test_each_job_sets_aside_its_own_posts(llm, chokepoint):
    url = fresh("someone")
    llm.default = "SKIP"

    run(job(name="one"), [candidate(url, "post")])
    run(job(name="other"), [candidate(url, "post")])

    assert len(llm.calls) == 2, "a decline under one ReplyCall is not a decline under another"
    assert set_aside("one") == set_aside("other") == {url}


# --- What is set aside, what is replayed ---------------------------------------


@pytest.mark.parametrize("pipelined", MODES)
def test_a_decline_is_set_aside_and_failures_are_replayed(llm, chokepoint, pipelined):
    declined, failed, bounced = fresh("someone", n=1), fresh("other", n=2), fresh("third", n=3)
    llm.answers.update({"post declined": "SKIP", "post failed": FAILED_CALL})
    chokepoint.answer = WriteOutcome.REFUSED
    texts = ("post declined", "post failed", "post bounced")
    candidates = [candidate(declined, texts[0]), candidate(failed, texts[1]), candidate(bounced, texts[2])]

    for _cycle in range(2):
        run(job(pipelined=pipelined), candidates)

    assert llm.parents(*texts) == ["post declined", "post failed", "post bounced",
                                   "post failed", "post bounced"], \
        "a SKIP is not paid twice; a failed call or a chokepoint refusal is replayed"
    assert set_aside() == {declined}
    assert replied_store.load_replied() == set(), "nothing shipped, nothing marked"


@pytest.mark.parametrize("pipelined", MODES)
@pytest.mark.usefixtures("bilingual_account")
def test_a_reply_naming_a_respected_account_is_set_aside(llm, chokepoint, monkeypatch, pipelined):
    """Issue #190: the real chokepoint refuses a Reply naming another
    Respected account. The post is set aside as after a model SKIP, never
    generated again, and the Replied store stays unmarked."""
    from src.x import twitter_client as tc

    monkeypatch.setattr(tc, "reply_to_tweet", REAL_REPLY_TO_TWEET)
    monkeypatch.setenv("DRY_RUN", "1")
    named, addressed = fresh("specialvip", n=1), fresh("specialvip", n=2)
    llm.answers.update({
        "post named": "Le support tient tant que les volumes suivent, @micode l'a montré.",
        "post addressed": "@specialvip le support tient tant que les volumes suivent.",
    })
    candidates = [candidate(named, "post named"), candidate(addressed, "post addressed")]

    for _cycle in range(2):
        run(job(pipelined=pipelined), candidates)

    assert llm.parents("post named", "post addressed") == ["post named", "post addressed",
                                                          "post addressed"], \
        "the refused post is not generated again; a dry-run Reply is replayed"
    assert set_aside() == {named}
    assert replied_store.load_replied() == set(), "nothing shipped, nothing marked"


@pytest.mark.parametrize("pipelined", MODES)
def test_other_errors_leave_the_post_replayable(llm, chokepoint, monkeypatch, pipelined):
    """A write or a generation that raises is logged; the cycle moves on."""
    from src.replies import reply_generator

    broken_write, broken_prompt, ok = fresh("someone", n=1), fresh("other", n=2), fresh("third", n=3)
    chokepoint.answer = lambda url: RuntimeError("Safari hiccup") if url == broken_write else WriteOutcome.SHIPPED
    real = reply_generator.generate

    def generate(call, *, text, **kwargs):
        if text == "post broken":
            raise KeyError("template field")
        return real(call, text=text, **kwargs)

    monkeypatch.setattr(reply_generator, "generate", generate)
    candidates = [candidate(broken_write, "post one"), candidate(broken_prompt, "post broken"),
                  candidate(ok, "post three")]

    assert run(job(pipelined=pipelined), candidates) == 1

    assert chokepoint.sent == [broken_write, ok]
    assert set_aside() == {ok}


# --- Errors that end the cycle -------------------------------------------------


@pytest.mark.parametrize("pipelined", MODES)
def test_an_unreadable_replied_store_stops_before_the_model(llm, chokepoint, pipelined):
    corrupt_replied_store()
    candidates = [candidate(fresh("someone", n=i), f"post {i}") for i in range(2)]

    with pytest.raises(StateUnreadable):
        run(job(pipelined=pipelined), candidates)

    assert llm.calls == [] and chokepoint.sent == []


@pytest.mark.parametrize("pipelined", MODES)
@pytest.mark.parametrize("error", [StateUnreadable("replied store unreadable"),
                                   OutsideActiveHours("stop requested")], ids=["unreadable", "bedtime"])
@pytest.mark.parametrize("where", ["write", "generation"])
def test_errors_that_end_the_cycle_are_never_swallowed(llm, chokepoint, monkeypatch, pipelined, error, where):
    from src.replies import reply_generator

    if where == "write":
        chokepoint.answer = error
    else:
        monkeypatch.setattr(reply_generator, "generate", lambda *a, **k: (_ for _ in ()).throw(error))
    candidates = [candidate(fresh("someone", n=i), f"post {i}") for i in range(3)]

    with pytest.raises(type(error)):
        run(job(pipelined=pipelined), candidates)

    assert len(chokepoint.sent) == (1 if where == "write" else 0), "the cycle ends at the first error"
    assert set_aside() == set()


@pytest.mark.parametrize("pipelined", MODES)
def test_a_stop_request_ends_the_cycle_before_admission(llm, chokepoint, monkeypatch, pipelined):
    stop_requested(monkeypatch)
    with pytest.raises(OutsideActiveHours):
        run(job(pipelined=pipelined), [candidate(fresh("someone"), "post")])
    assert llm.calls == [] and chokepoint.sent == []


def test_a_scrape_that_fails_reads_as_nothing_found():
    def broken():
        raise RuntimeError("blank page")

    assert rp.scrape("TEST", "@someone", broken) == []
    assert rp.scrape("TEST", "@someone", lambda: None) == []


@pytest.mark.parametrize("error", [StateUnreadable("ledger unreadable"), OutsideActiveHours("bedtime")])
def test_a_scrape_lets_bedtime_and_unreadable_state_through(error):
    def scrape():
        raise error

    with pytest.raises(type(error)):
        rp.scrape("TEST", "@someone", scrape)


# --- Rate limit and budgets ------------------------------------------------------


@pytest.mark.parametrize("pipelined, calls", [(False, {1}), (True, {1, 2})])
def test_the_rate_limit_ends_the_cycle(llm, chokepoint, pipelined, calls):
    """Pipelined, the generation already submitted is cancelled if it has
    not started yet, and left unread otherwise; no other starts."""
    llm.default = RATE_LIMITED
    cycle = rp.Cycle()
    candidates = [candidate(fresh("someone", n=i), f"post {i}") for i in range(4)]

    assert run(job(pipelined=pipelined), candidates, cycle) == 0
    assert run(job(pipelined=pipelined), candidates, cycle) == 0, "the next run of the cycle admits nothing"

    assert len(llm.calls) in calls and cycle.rate_limited
    assert chokepoint.sent == [] and set_aside() == set(), "a rate-limited post stays replayable"


def cloud_job(**options):
    """A job whose ReplyCall runs on Claude through the real `run_llm`."""
    from src.core.llm_client import Surface
    from src.replies.reply_generator import ReplyCall

    call = ReplyCall("Parent: {tweet_text}", Surface.REPLY_ON_AI_CLI, "TEST", dossier=False, provider="claude")
    return job(reply_call=lambda author: call, **options)


@pytest.mark.parametrize("pipelined, generations", [(False, {1}), (True, {1, 2})])
def test_a_limit_at_every_rank_ends_the_cycle_after_the_first_candidate(providers, chokepoint, pipelined,
                                                                        generations):
    """Issue #176: Claude and its Codex fallback both refuse on their usage
    limit. The cycle stops there: the next candidates do not pay the ladder
    again. Pipelined, the generation submitted meanwhile may run too."""
    providers.claude.answers = [LLMResult(1, "", "Claude AI usage limit reached|1790000000")]
    providers.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    cycle = rp.Cycle()
    candidates = [candidate(fresh("someone", n=i), f"post {i}") for i in range(4)]

    assert run(cloud_job(pipelined=pipelined), candidates, cycle) == 0

    ladder = [name for name, _ in providers.calls]
    assert ladder[:2] == ["claude", "codex"] and len(ladder) // 2 in generations, ladder
    assert cycle.rate_limited and chokepoint.sent == [] and logged() == []
    assert set_aside() == set(), "a rate-limited post stays replayable"


@pytest.mark.parametrize("pipelined", MODES)
def test_answers_about_rate_limits_leave_the_cycle_running(providers, chokepoint, pipelined):
    """Review of #176: Claude, then Codex, answer with a post about rate
    limits on a zero exit. The call fails, it is no limit: the cycle goes on
    to the next candidates, and the posts stay replayable."""
    talk = "Rate limits, not model quality, decide who wins the agent race."
    providers.claude.answers = [json.dumps({"type": "result", "subtype": "success", "result": talk})]
    providers.codex.answers = [talk]
    cycle = rp.Cycle()
    candidates = [candidate(fresh("someone", n=i), f"rate limits post {i}") for i in range(3)]

    assert run(cloud_job(pipelined=pipelined), candidates, cycle) == 0

    assert [name for name, _ in providers.calls] == ["claude", "codex"] * 3
    assert not cycle.rate_limited and chokepoint.sent == [] and set_aside() == set()


def test_a_limit_at_the_primary_ships_the_fallback_reply_under_its_name(providers, chokepoint):
    """Issue #176: the engagement log names the provider and model that
    wrote the Reply, not the one configured for the surface."""
    providers.claude.answers = [LLMResult(1, "", "Claude AI usage limit reached|1790000000")]
    providers.codex.answers = ["Batching decides the margin, not the model."]
    url = fresh("someone")
    cycle = rp.Cycle()

    assert run(cloud_job(), [candidate(url, "post one")], cycle) == 1

    assert not cycle.rate_limited and chokepoint.sent == [url]
    assert [(r.url, r.provider, r.model) for r in logged()] == [(url, "codex", "gpt-5.4-mini")]


def test_budgets_bound_shipped_replies_or_generations(llm, chokepoint):
    candidates = [candidate(fresh("someone", n=i), f"post {i}") for i in range(4)]

    assert run(job(), candidates, max_shipped=1) == 1 and len(llm.calls) == 1
    llm.calls.clear()
    chokepoint.answer = WriteOutcome.REFUSED
    assert run(job(), candidates, max_generations=2) == 0 and len(llm.calls) == 2
    llm.calls.clear()
    chokepoint.answer = WriteOutcome.SHIPPED
    assert run(job(pipelined=True), candidates, max_generations=1) == 1 and len(llm.calls) == 1


def test_a_pipelined_job_bounds_its_shipped_replies(llm, chokepoint):
    """The generation submitted while the last budgeted Reply posts is
    dropped unsent; its post stays replayable."""
    refused, *shipped = [fresh("someone", n=i) for i in range(4)]
    chokepoint.answer = lambda url: WriteOutcome.REFUSED if url == refused else WriteOutcome.SHIPPED
    candidates = [candidate(u, f"post {i}") for i, u in enumerate([refused, *shipped])]

    assert run(job(pipelined=True), candidates, max_shipped=1) == 1

    assert chokepoint.sent == [refused, shipped[0]], "a refused Reply does not use the budget"
    assert set_aside() == {shipped[0]}
    assert run(job(pipelined=True), candidates, max_shipped=0) == 0 and chokepoint.sent == [refused, shipped[0]]


@pytest.mark.parametrize("stop", ["rate limit", "bedtime at the write"])
def test_a_pipelined_stop_leaves_without_waiting_for_the_generation_in_flight(llm, chokepoint, monkeypatch, stop):
    """At a rate limit or an error that ends the cycle, the run returns at
    once; the generation in flight finishes later, unread: nothing is sent,
    set aside or logged for its post."""
    import threading

    from src.replies import reply_generator

    in_flight, release, finished = threading.Event(), threading.Event(), threading.Event()
    first, second = fresh("someone", n=1), fresh("other", n=2)
    llm.answers["post one"] = RATE_LIMITED if stop == "rate limit" else "a sharp take on post one"
    llm.answers["post two"] = lambda prompt: in_flight.set() or release.wait(timeout=5) and "a sharp take on post two"
    real = reply_generator.generate

    def generate(*args, **kwargs):
        try:
            return real(*args, **kwargs)
        finally:
            if kwargs.get("text") == "post two":
                finished.set()

    monkeypatch.setattr(reply_generator, "generate", generate)
    # The stop comes once the second generation runs, so it is in flight
    # when the run leaves, not merely queued.
    if stop == "rate limit":
        stop_for_rate_limit = rp._stop_for_rate_limit
        monkeypatch.setattr(rp, "_stop_for_rate_limit",
                            lambda *a: in_flight.wait(timeout=5) and stop_for_rate_limit(*a))
    else:
        chokepoint.answer = lambda url: in_flight.wait(timeout=5) and OutsideActiveHours("bedtime")
    candidates = [candidate(first, "post one"), candidate(second, "post two")]

    try:
        if stop == "rate limit":
            assert run(job(pipelined=True), candidates) == 0
        else:
            with pytest.raises(OutsideActiveHours):
                run(job(pipelined=True), candidates)
        assert in_flight.is_set() and not finished.is_set(), "the run left before the generation finished"
    finally:
        release.set()
    assert finished.wait(timeout=5)

    assert second not in chokepoint.sent and second not in set_aside()
    assert logged() == [] and replied_store.load_replied() == set()


def test_a_job_without_a_reply_call_takes_only_written_replies(llm, chokepoint):
    """A voiceless job fed a candidate to generate for fails before any
    admission, instead of failing on every candidate and replaying it forever."""
    written = rp.Candidate(fresh("someone", n=1), "the parent", "", reply="Batching wins.")
    cycle = rp.Cycle()

    with pytest.raises(ValueError):
        run(job(reply_call=None), [written, candidate(fresh("other", n=2), "post")], cycle)

    assert cycle.tried == set() and llm.calls == [] and chokepoint.sent == []


# --- Sending and logging -------------------------------------------------------------


def test_a_shipped_reply_is_logged_once_with_its_source(llm, chokepoint):
    from src.core import personality_store

    shipped, refused = fresh("someone", n=1), fresh("other", n=2)
    llm.default = "Batching is where margins live — not the model.\n[PATTERN: RENAME]"
    chokepoint.answer = lambda url: WriteOutcome.SHIPPED if url == shipped else WriteOutcome.UNCONFIRMED

    run(job(), [candidate(shipped, "post one"), candidate(refused, "post two")])

    sent = chokepoint.calls[0].text
    assert "—" not in sent and "[PATTERN" not in sent, "humanized, pattern tag stripped"
    assert [(r.url, r.source, r.text, r.pattern) for r in logged()] == [(shipped, "TEST/post one", sent, "RENAME")]
    assert personality_store.get_account("someone")["interaction_count"] == 1, "the dossier bump"
    assert personality_store.get_account("other") is None


def test_callers_never_premark_the_replied_store(llm, chokepoint):
    """2026-06-07 post-mortem: five bots wrote the URL into the Replied store
    before posting, and the chokepoint refused its own caller every time."""
    url = fresh("someone")
    chokepoint.answer = lambda u: WriteOutcome.SHIPPED if u in replied_store.load_replied() else WriteOutcome.REFUSED

    run(job(), [candidate(url, "post")])

    assert chokepoint.sent == [url] and logged() == []


def test_a_written_reply_skips_the_generation(llm, chokepoint):
    url = fresh("someone")
    written = rp.Candidate(url, "the parent", "", reply="Batching wins.", pattern="RENAME")

    assert run(job(reply_call=None), [written]) == 1

    assert llm.calls == [] and chokepoint.calls[0].text == "Batching wins."
    assert [(r.source, r.pattern) for r in logged()] == [("", "RENAME")]


def test_a_written_reply_is_logged_under_the_provider_that_wrote_it(llm, chokepoint):
    written = rp.Candidate(fresh("someone"), "the parent", "", reply="Batching wins.",
                           provider="claude", model="sonnet")

    assert run(job(reply_call=None), [written]) == 1

    assert [(r.provider, r.model) for r in logged()] == [("claude", "sonnet")]


def test_a_reply_out_of_the_job_text_bounds_is_not_sent(llm, chokepoint):
    url = fresh("someone")
    llm.default = "Yes."

    assert run(job(text_bounds=(10, 270)), [candidate(url, "post")]) == 0

    assert chokepoint.sent == [] and set_aside() == set(), "replayable"


def test_the_job_pace_follows_each_shipped_reply(llm, chokepoint, monkeypatch):
    slept = []
    monkeypatch.setattr(rp, "_sleep", slept.append)
    shipped = [fresh("someone", n=1), fresh("other", n=2)]
    chokepoint.answer = lambda url: WriteOutcome.SHIPPED if url in shipped else WriteOutcome.REFUSED
    candidates = [candidate(u, f"post {i}") for i, u in enumerate(shipped + [fresh("third", n=3)])]

    run(job(pause=(5, 12)), candidates)

    assert len(slept) == 2 and all(5 <= s <= 12 for s in slept), "one pause per shipped Reply"


def test_pipelined_generation_overlaps_posting(llm, chokepoint):
    """2026-06-09 (operator: 'BOT REALLY SLOW... ACCELERATE'): reply N+1
    starts generating while reply N is still posting."""
    import threading

    second_started = threading.Event()
    llm.answers["post two"] = lambda prompt: second_started.set() or "a sharp take for the second post"

    def post(url):
        if not chokepoint.calls[:-1]:
            assert second_started.wait(timeout=5), "the second generation never started during the first post"
        return WriteOutcome.SHIPPED

    chokepoint.answer = post
    candidates = [candidate(fresh("usera", n=1), "post one"), candidate(fresh("userb", n=2), "post two")]

    assert run(job(pipelined=True), candidates) == 2
    assert sorted(llm.parents("post one", "post two")) == ["post one", "post two"]


# --- Reply spacing in the pipelined jobs (#131) -----------------------------------------


@pytest.fixture
def spacing(llm, chokepoint, monkeypatch, memory_ledger, settings_override):
    """A Toronto noon clock that the pipeline's sleeps advance. The stub
    chokepoint records each Reply in the ledger, as a ship would."""
    settings_override(MIN_SECONDS_BETWEEN_REPLIES=8, REPLY_JITTER_SECONDS=4)
    from src.guards import action_guard as ag, active_hours

    s = SimpleNamespace(chokepoint=chokepoint, slept=[], waited_at_send=[], gap_after_send=[],
                        on_sleep=lambda: None, ledger=memory_ledger,
                        now=datetime(2026, 9, 21, 12, tzinfo=ZoneInfo("America/Toronto")))
    monkeypatch.setattr(active_hours, "now_local", lambda: s.now)
    monkeypatch.setattr(ag, "now_local", lambda: s.now)

    def sleep(seconds):
        s.slept.append(seconds)
        # Round up like time.sleep, which never returns early.
        s.now += timedelta(microseconds=math.ceil(seconds * 1_000_000))
        s.on_sleep()

    def ship(url):
        s.waited_at_send.append(sum(s.slept))
        assert ag.seconds_until_allowed(ag.REPLY) == 0, "sent before the spacing cleared"
        ag.record(ag.REPLY, url)
        # The clock stands still: the whole gap is left to wait.
        s.gap_after_send.append(ag.seconds_until_allowed(ag.REPLY))
        return WriteOutcome.SHIPPED

    monkeypatch.setattr(rp, "_sleep", sleep)
    chokepoint.answer = ship
    return s


def test_a_pipelined_job_waits_out_the_spacing_after_its_own_reply(spacing):
    s = spacing
    candidates = [candidate(fresh("someone", n=1), "one"), candidate(fresh("other", n=2), "two")]

    assert run(job(pipelined=True), candidates) == 2

    assert s.waited_at_send == [0, pytest.approx(s.gap_after_send[0])]
    assert all(0 < step <= 1.0 for step in s.slept), "short slices, so a stop cuts the wait"


def test_a_pipelined_job_does_not_wait_when_the_spacing_is_clear(spacing):
    from src.guards import action_guard as ag

    s = spacing
    ag.record(ag.REPLY, fresh("earlier"))
    s.now += timedelta(seconds=60)
    url = fresh("someone", n=1)

    assert run(job(pipelined=True), [candidate(url, "post")]) == 1

    assert s.slept == [] and s.chokepoint.sent == [url]


def test_a_job_in_turn_also_waits_for_the_spacing(spacing):
    """Every job takes a send turn; the chokepoint still makes the final decision."""
    from src.guards import action_guard as ag

    s = spacing
    ag.record(ag.REPLY, fresh("earlier"))
    s.chokepoint.answer = WriteOutcome.REFUSED
    url = fresh("someone", n=1)

    assert run(job(), [candidate(url, "post")]) == 0

    assert sum(s.slept) >= 8 and s.chokepoint.sent == [url]
    assert url not in set_aside(), "the post stays replayable"


def test_another_sender_extends_the_wait_without_losing_the_finished_draft(spacing, settings_override):
    """A competing send changes the gap; retain and submit the paid draft."""
    from src.guards import action_guard as ag

    s = spacing
    settings_override(REPLY_JITTER_SECONDS=0)  # every gap is exactly the minimum
    ag.record(ag.REPLY, fresh("earlier"))

    def another_job_replies_after_the_first_slice():
        if len(s.slept) == 1:
            ag.record(ag.REPLY, fresh("elsewhere", n=9))

    s.on_sleep = another_job_replies_after_the_first_slice
    url, cycle = fresh("someone", n=1), rp.Cycle()

    assert run(job(pipelined=True), [candidate(url, "post")], cycle) == 1

    assert sum(s.slept) == config.MIN_SECONDS_BETWEEN_REPLIES + 1
    assert s.ledger.count(ag.REPLY, s.now.date()) == 3
    assert s.chokepoint.sent == [url]
    assert url in set_aside() and url in cycle.tried


@pytest.mark.parametrize("cut", ["stop", "overnight"])
def test_the_spacing_wait_ends_on_a_stop_request_and_overnight(spacing, monkeypatch, cut):
    import threading
    from src.guards import action_guard as ag, active_hours

    s = spacing
    stop = threading.Event()
    monkeypatch.setattr(active_hours, "_STOP", stop)

    def cut_short():
        if cut == "stop":
            stop.set()
        else:
            s.now = s.now.replace(hour=0, minute=0, second=0)

    ag.record(ag.REPLY, fresh("earlier"))
    s.on_sleep = cut_short

    with pytest.raises(active_hours.OutsideActiveHours):
        run(job(pipelined=True), [candidate(fresh("someone", n=1), "post")])

    assert len(s.slept) == 1, "the next slice sees the stop or bedtime"
    assert s.chokepoint.sent == [], "nothing ships"
    assert s.ledger.count(ag.REPLY, s.now.date()) == 1


def test_concurrent_workers_recheck_spacing_inside_their_send_turn(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    import threading
    from src.replies.reply_generator import Generation, Outcome
    first_url, second_url = fresh("first"), fresh("second")
    entered, release = threading.Event(), threading.Event()
    events = []
    monkeypatch.setattr(rp, "_wait_out_reply_spacing", lambda label, *_: events.append("wait:" + label))
    def send(url, text, **kwargs):
        events.append("send:" + url)
        if url == first_url:
            entered.set()
            assert release.wait(2)
        return WriteOutcome.REFUSED
    monkeypatch.setattr(rp.twitter_client, "reply_to_tweet", send)
    generation = Generation(Outcome.WRITTEN, "en", "A specific useful reaction.")
    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(rp._send, rp.Job("one", "one", None), rp.Candidate(first_url, "p", "s"), "a", generation)
        assert entered.wait(2)
        second = pool.submit(rp._send, rp.Job("two", "two", None), rp.Candidate(second_url, "p", "s"), "b", generation)
        assert events == ["wait:one", "send:" + first_url]
        release.set()
        first.result(2)
        second.result(2)
    assert events == ["wait:one", "send:" + first_url, "wait:two", "send:" + second_url]


def test_parent_answered_during_generation_does_not_spend_a_spacing_gap(monkeypatch):
    from src.replies.reply_generator import Generation, Outcome
    url = fresh("builder")
    assert replied_store.claim(url), "another worker's confirmed or uncertain submission"
    monkeypatch.setattr(rp, "_wait_out_reply_spacing", lambda label, *_: pytest.fail("waited for an answered post"))
    monkeypatch.setattr(rp.twitter_client, "reply_to_tweet", lambda *a, **kw: pytest.fail("opened an answered post"))
    generation = Generation(Outcome.WRITTEN, "en", "A useful specific reaction.")
    assert rp._send(job(), candidate(url, "SI model"), "builder", generation) == 0
    assert url in replied_store.load_replied()


@pytest.mark.parametrize("watched, expected", [(False, 1), (True, 0)])
def test_ready_replies_have_browser_priority_and_watched_authors_go_first(monkeypatch, watched, expected):
    from dataclasses import replace
    from src.core import account, work_priority
    from src.replies.reply_generator import Generation, Outcome
    profile = replace(account.current(), auto_engage_handles=("builder",) if watched else ())
    monkeypatch.setattr(account, "current", lambda: profile)
    seen = []
    monkeypatch.setattr(rp.twitter_client, "reply_to_tweet", lambda *a, **kw:
                        seen.append(work_priority._priority.get()) or WriteOutcome.REFUSED)
    url = fresh("builder")
    generation = Generation(Outcome.WRITTEN, "en", "A specific useful reaction.")
    rp._send(job(), candidate(url, "SI tools"), "builder", generation)
    assert seen == [expected]
    assert work_priority._priority.get() == work_priority.BACKGROUND


def test_stop_during_an_urgent_handoff_releases_the_send_queue(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    import threading
    from src.core import work_priority
    from src.guards.active_hours import OutsideActiveHours
    from tests.core.test_work_priority import queued
    stop = threading.Event()
    def check():
        if stop.is_set():
            raise OutsideActiveHours("stopped")
    lock = work_priority.PriorityLock(check=check)
    monkeypatch.setattr(rp, "_SEND_LOCK", lock)
    def urgent():
        with work_priority.scope(work_priority.WATCH), lock:
            stop.set()
    with ThreadPoolExecutor(1) as pool:
        with work_priority.scope(work_priority.REPLY):
            with pytest.raises(OutsideActiveHours, match="stopped"):
                with rp._send_turn():
                    task = pool.submit(urgent)
                    queued(lock, 1)
                    lock.yield_to_urgent()
            task.result(2)
    assert not lock.owned() and not lock._waiters
    stop.clear()
    with lock:
        assert lock.owned()


pytestmark = pytest.mark.usefixtures("open_topic_account")


def test_a_written_reply_waits_for_x_s_page_budget_instead_of_failing(monkeypatch):
    """2026-12-09, 20:24: three written Replies in three seconds ended "Page did not open; nothing sent" at 76 of X's
    85 loads; a load leaves the 15-minute window every few seconds."""
    from src.x import page_loads
    waits = iter([30.0, 30.0, 12.0, 12.0, 0.0, 0.0])
    monkeypatch.setattr(page_loads, "seconds_until_room", lambda priority=None: next(waits))
    monkeypatch.setattr(page_loads, "used", lambda: 76)
    slept = []
    monkeypatch.setattr(rp, "_sleep", slept.append)
    rp._wait_for_page_budget("TEST")
    assert len(slept) == 2 and all(0 < s <= 5 for s in slept)


def test_the_page_budget_wait_gives_up_after_its_limit(monkeypatch):
    from src.x import page_loads
    monkeypatch.setattr(page_loads, "seconds_until_room", lambda priority=None: 600.0)
    monkeypatch.setattr(page_loads, "used", lambda: 85)
    clock = {"t": 0.0}
    monkeypatch.setattr(rp.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(rp, "_sleep", lambda s: clock.__setitem__("t", clock["t"] + s))
    rp._wait_for_page_budget("TEST")
    assert rp.PAGE_BUDGET_WAIT_SECONDS <= clock["t"] <= rp.PAGE_BUDGET_WAIT_SECONDS + 5
