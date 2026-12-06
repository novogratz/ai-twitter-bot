"""src/core/llm_client: the fallback ladder, output reading and request routing."""
import json
from datetime import datetime, timedelta

import pytest

from src.core.llm_client import (TEXT_PROFILE, CallProfile, LLMResult, LLMStatus, Output,
                                 contains_post_unsafe_leak)
from src.core import llm_client
from src.editorial.editorial_schemas import draft_profile
from tests.helpers import USAGE_LIMIT


def read(stdout, output):
    from src.core.llm_client import _read_answer
    return _read_answer(stdout, output)


def test_structured_output_json_array_survives():
    arr = json.dumps([{"tweet_url": "https://x.com/a/status/1", "reply": "calm take"}])
    assert read(arr, Output.JSON).startswith("[")


def test_unstructured_json_array_blocked():
    arr = json.dumps([{"type": "step_start", "sessionID": "x"}])
    assert read(arr, Output.TEXT) == ""


def test_plain_text_passes_unwrap():
    assert read("just a tweet", Output.TEXT) == "just a tweet"


def test_post_unsafe_leak_detection():
    assert contains_post_unsafe_leak('{"type":"step_start","x":1}')
    assert not contains_post_unsafe_leak("a normal tweet about GPUs")


def test_structured_editorial_json_preserves_text_and_evidence():
    draft = {"text": "A useful post", "source_id": "1", "evidence": ["source quote"]}
    assert json.loads(read(json.dumps(draft), Output.JSON)) == draft


# --- The fallback ladder, behind fake adapters --------------------------------

TEXT = "Batching decides the margin, not the model."
ITEMS = [{"tweet_url": "https://x.com/someone/status/1", "reply": "Batching decides the margin.",
          "type": "reply", "pattern": "OTHER"}]
COMPACT = json.dumps(ITEMS, separators=(",", ":"))


def ask(profile=CallProfile(), provider="claude", **options):
    from src.core.llm_client import run_llm
    return run_llm("prompt", "cloud-model", label="TEST", profile=profile,
                   force_provider=provider, **options)


def claude_envelope(text):
    return json.dumps({"type": "result", "subtype": "success", "result": text})


def primary(p, answer):
    p.claude.answers = [claude_envelope(answer)]
    return "claude", ["claude"]


def fallback(p, answer):
    p.claude.answers = [LLMResult(1, "", "claude down")]
    p.codex.answers = [answer]
    return "claude", ["claude", "codex"]


def after_codex_lock(p, answer):
    p.settings(LLM_FALLBACK_CLI="ollama")
    p.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    p.ollama.answers = [answer]
    return "codex", ["codex", "ollama"]


def while_codex_locked(p, answer):
    from src.core import llm_client as llm
    p.settings(LLM_FALLBACK_CLI="ollama")
    llm._write_codex_lockout(datetime.now() + timedelta(days=1))
    p.ollama.answers = [answer]
    return "codex", ["ollama"]


RANKS = [primary, fallback, after_codex_lock, while_codex_locked]
MODES = {
    Output.TEXT: (TEXT, lambda stdout: stdout == TEXT),
    Output.JSON: (COMPACT, lambda stdout: json.loads(stdout) == ITEMS),
}


@pytest.mark.parametrize("output", list(MODES))
@pytest.mark.parametrize("rank", RANKS)
def test_every_rank_returns_the_answer_read_in_the_declared_mode(providers, rank, output):
    """Issue #175: whichever provider answers, and at whichever rank, the
    caller gets the model's text or its JSON, never a provider's output. A
    compact JSON array is not read as a stream of events."""
    answer, as_expected = MODES[output]
    provider, ladder = rank(providers, answer)

    result = ask(CallProfile(output=output), provider)

    assert [name for name, _ in providers.calls] == ladder
    assert result.returncode == 0 and as_expected(result.stdout), result


def test_a_codex_usage_limit_is_cached_for_the_next_calls(providers):
    after_codex_lock(providers, TEXT)
    assert ask(provider="codex").stdout == TEXT
    providers.calls.clear()
    assert ask(provider="codex").stdout == TEXT
    assert [name for name, _ in providers.calls] == ["ollama"]


def test_a_codex_lockout_cannot_reenable_disabled_fallbacks(providers):
    providers.settings(LLM_DISABLE_FALLBACK=True, LLM_FALLBACK_CLI="ollama")
    providers.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    providers.ollama.answers = [TEXT]

    for _ in range(2):
        result = ask(provider="codex")
        assert (result.status, result.provider, result.model, result.stdout) == (
            LLMStatus.EXHAUSTED, "codex", "cloud-model", "")
    assert [name for name, _ in providers.calls] == ["codex"]


@pytest.mark.parametrize("fallback", ["", "  ", "codex"])
def test_a_cached_codex_lockout_never_invents_a_local_fallback(providers, fallback):
    providers.settings(LLM_DISABLE_FALLBACK=False, LLM_FALLBACK_CLI=fallback)
    providers.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    for _ in range(2):
        result = ask(provider="codex")
        assert (result.status, result.provider, result.stdout) == (LLMStatus.EXHAUSTED, "codex", "")
    assert [name for name, _ in providers.calls] == ["codex"]


def test_a_cached_codex_lockout_uses_only_the_explicit_fallback(providers):
    providers.settings(LLM_FALLBACK_CLI="gemini", LLM_FALLBACK_MODEL="explicit-model")
    providers.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    providers.gemini.answers = [TEXT]
    for _ in range(2):
        result = ask(provider="codex")
        assert (result.provider, result.model, result.stdout) == ("gemini", "explicit-model", TEXT)
    assert [name for name, _ in providers.calls] == ["codex", "gemini", "gemini"]


@pytest.mark.parametrize("primary", ["", "  "])
def test_a_blank_primary_provider_uses_codex(providers, primary):
    from src.core import config, llm_client as llm

    providers.settings(AI_CLI=primary, LLM_DISABLE_FALLBACK=True)
    providers.codex.answers = [TEXT]
    result = llm.run_llm("prompt", config.REPLY_MODEL, label="TEST")
    assert result.provider == "codex" and result.stdout == TEXT
    assert [name for name, _ in providers.calls] == ["codex"]


@pytest.mark.parametrize("surface_name", [
    "REPLY", "PRIORITY_REPLY", "REPLY_SEARCH", "RELATION_REPLY",
    "REPLY_ON_AI_CLI", "PRIORITY_REPLY_ON_AI_CLI",
])
def test_codex_reply_routes_pass_the_model_and_effort_to_the_cli(
        monkeypatch, settings_override, surface_name):
    from src.core import llm_client as llm

    settings_override(AI_CLI="codex", REPLY_LLM_PROVIDER="codex",
                      REPLY_MODEL="gpt-6.1-sol", PRIORITY_REPLY_MODEL="gpt-6.1-sol",
                      CODEX_REASONING_EFFORT="xhigh", LLM_DISABLE_FALLBACK=True)
    commands = []

    def run(cmd, **options):
        commands.append((cmd, options))
        return LLMResult(0, TEXT, "")

    monkeypatch.setattr(llm, "_run_cmd", run)
    route = llm.resolve(llm.Surface[surface_name])
    result = llm.run_llm("prompt", route.model, label="TEST", force_provider=route.provider,
                         output_json=route.options.output_json, allowed_tools=route.options.allowed_tools,
                         timeout=route.options.timeout, cwd=route.options.cwd)

    assert (result.stdout, result.provider, result.model) == (TEXT, "codex", "gpt-6.1-sol")
    [(cmd, options)] = commands
    assert cmd[cmd.index("--model") + 1] == "gpt-6.1-sol"
    assert cmd[cmd.index("-c") + 1] == 'model_reasoning_effort="xhigh"'
    assert cmd[cmd.index("--sandbox") + 1] == "read-only"
    assert "--ephemeral" in cmd and "--skip-git-repo-check" in cmd
    assert options["cwd"] == route.options.cwd
    assert ("--search" in cmd) == (surface_name == "REPLY_SEARCH")
    assert "--json" in cmd
    assert ('web_search="disabled"' in cmd) == (surface_name != "REPLY_SEARCH")
    assert ("features.shell_tool=false" in cmd) == (surface_name != "REPLY_SEARCH")


def test_blank_codex_effort_keeps_the_cli_default(settings_override):
    from src.core.llm_client import _build_cmd

    settings_override(CODEX_REASONING_EFFORT=" ")
    assert not any("model_reasoning_effort" in part
                   for part in _build_cmd("prompt", "model", True, None, "codex"))


GROK_MODEL = "grok-4.7"


def grok_events(text=TEXT):
    return [
        {"type": "system", "subtype": "init", "model": GROK_MODEL,
         "tools": [], "skills": [], "mcp_servers": []},
        {"type": "assistant", "parent_tool_use_id": None,
         "message": {"model": GROK_MODEL, "content": [
             {"type": "thinking", "thinking": "private reasoning never published"},
             {"type": "text", "text": text}], "stop_reason": "end_turn"}},
        {"type": "result", "subtype": "success", "is_error": False, "result": text,
         "stop_reason": "end_turn", "num_turns": 1,
         "modelUsage": {GROK_MODEL: {"webSearchRequests": 0, "modelCalls": 1}},
         "usage": {"server_tool_use": {"web_search_requests": 0}}},
    ]


@pytest.fixture
def grok_process(monkeypatch, settings_override):
    """No process, signed-in CLI environment, network or provider state is read."""
    from types import SimpleNamespace
    from src.core import llm_client as llm, settings
    settings_override(AI_CLI="grok", REPLY_LLM_PROVIDER="grok", PROFILE_LLM_PROVIDER="",
                      REPLY_MODEL=GROK_MODEL, PRIORITY_REPLY_MODEL=GROK_MODEL,
                      GROK_REASONING_EFFORT="low", LLM_DISABLE_FALLBACK=True)
    state = SimpleNamespace(events=grok_events(), raw=None, calls=[], config=None, home_mode=None)
    monkeypatch.setattr(llm.shutil, "which", lambda name: "/mock/bin/grok" if name == "grok" else None)
    monkeypatch.setattr(settings, "process_environment", lambda overrides: {
        "TEST_ENV": "isolated", "HOME": "/test/operator", **overrides})
    def run(cmd, **options):
        import os
        from pathlib import Path
        import tomllib
        home = Path(options["env"]["GROK_HOME"])
        state.config = tomllib.loads((home / "config.toml").read_text())
        state.home_mode = os.stat(home).st_mode & 0o777
        assert not (home / "auth.json").exists(), "credentials must never be copied into a draft workspace"
        state.calls.append((cmd, options))
        return state.raw or LLMResult(0, "\n".join(json.dumps(event) for event in state.events), "")
    monkeypatch.setattr(llm, "_run_cmd", run)
    return state


@pytest.mark.parametrize("surface_name", ["REPLY", "PRIORITY_REPLY"])
@pytest.mark.parametrize("output", [Output.TEXT, Output.JSON])
def test_grok_reply_routes_read_only_completed_text_or_json(grok_process, surface_name, output):
    from pathlib import Path
    from src.core import llm_client as llm
    text = TEXT if output is Output.TEXT else json.dumps({"approved": True, "reply": "Nice upgrade"})
    grok_process.events = grok_events(text)
    route = llm.resolve(llm.Surface[surface_name])
    result = llm.run_llm("draft from supplied evidence", route.model, label="TEST",
                         force_provider=route.provider, output_json=False,
                         cwd="/must/not/use/project", timeout=20, profile=CallProfile(output=output))
    assert (result.status, result.stdout, result.provider, result.model) == (
        LLMStatus.ANSWERED, text, "grok", GROK_MODEL)
    [(cmd, options)] = grok_process.calls
    assert cmd[:1] == ["grok"] and cmd[cmd.index("--model") + 1] == GROK_MODEL
    assert cmd[cmd.index("--reasoning-effort") + 1] == "low"
    assert cmd[cmd.index("--output-format") + 1] == "streaming-messages-json"
    assert cmd[cmd.index("--permission-mode") + 1] == "dontAsk"
    assert cmd[cmd.index("--sandbox") + 1] == "read-only"
    assert cmd[cmd.index("--max-turns") + 1] == "1"
    assert {"--disable-web-search", "--no-subagents", "--no-memory", "--no-auto-update", "--verbatim"} <= set(cmd)
    assert cmd[cmd.index("--tools") + 1] == "read_file"
    denied = set(cmd[cmd.index("--disallowed-tools") + 1].split(","))
    assert {"read_file", "Agent", "search_tool", "use_tool", "CallMcpTool", "GetMcpTools"} <= denied
    assert {cmd[i + 1] for i, part in enumerate(cmd) if part == "--deny"} == {
        "Read", "Bash", "Write", "Edit", "Grep", "WebFetch", "MCPTool"}
    assert cmd[-2:] == ["--single", "draft from supplied evidence"]
    assert options["timeout"] == 20
    assert options["cwd"] == cmd[cmd.index("--cwd") + 1]
    assert options["cwd"].startswith("/tmp/bot-grok-") and not Path(options["cwd"]).exists()
    env = options["env"]
    assert env["TEST_ENV"] == "isolated" and env["GROK_DISABLE_AUTOUPDATER"] == "1"
    assert env["HOME"] == "/test/operator" and env["GROK_AUTH_PATH"] == "/test/operator/.grok/auth.json"
    assert env["GROK_HOME"] == options["cwd"] + "/grok-home" and grok_process.home_mode == 0o700
    assert grok_process.config == {
        "cli": {"auto_update": False, "use_leader": False}, "skills": {"ignore": ["/"]},
        "memory": {"enabled": False}, "features": {"subagent_bundle": False},
    }
    assert env["GROK_HEADLESS_RETRY_DEADLINE_SECS"] == "20"
    assert all(env[key] == "0" for key in ("GROK_MEMORY", "GROK_WORKFLOWS", "GROK_SUBAGENTS", "GROK_SUBAGENT_BUNDLE",
                                           "GROK_MAX_RETRIES", "GROK_SHARED_DAEMON", "GROK_SESSION_REGISTRY"))
    assert all(env[f"GROK_{provider}_{feature}_ENABLED"] == "0"
               for provider in ("CLAUDE", "CURSOR", "CODEX")
               for feature in ("AGENTS", "HOOKS", "MCPS", "RULES", "SKILLS"))
    assert llm.unknown_providers() == []


@pytest.mark.parametrize("inherited,expected", [
    ({"GROK_AUTH_PATH": "/existing/login.json", "GROK_HOME": "/existing/grok"}, "/existing/login.json"),
    ({"GROK_HOME": "/existing/grok"}, "/existing/grok/auth.json"),
])
def test_grok_isolation_reuses_the_configured_auth_path_without_changing_parent_environment(
        grok_process, monkeypatch, inherited, expected):
    from src.core import llm_client as llm, settings
    parent = {"HOME": "/test/operator", **inherited}
    before = dict(parent)
    monkeypatch.setattr(settings, "process_environment", lambda overrides: {**parent, **overrides})
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert result.status is LLMStatus.ANSWERED
    assert grok_process.calls[0][1]["env"]["GROK_AUTH_PATH"] == expected
    assert parent == before


@pytest.mark.parametrize("model,effort,tools", [
    ("gpt-6.1-sol", "low", None), ("", "low", None),
    ("grok-4.7 --unsafe", "low", None), (GROK_MODEL, "unbounded", None),
    (GROK_MODEL, "low", ("WebSearch",)),
])
def test_grok_rejects_invalid_models_effort_and_tool_requests_before_process(
        grok_process, settings_override, model, effort, tools):
    from src.core import llm_client as llm
    settings_override(GROK_REASONING_EFFORT=effort)
    result = llm.run_llm("prompt", model, label="TEST", force_provider="grok", allowed_tools=tools)
    assert result.status is LLMStatus.FAILED and not result.stdout
    assert "nothing was run" in result.stderr and not grok_process.calls


def test_missing_grok_cli_does_not_substitute_codex(grok_process, monkeypatch):
    from src.core import llm_client as llm
    monkeypatch.setattr(llm.shutil, "which", lambda name: None)
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert result.returncode == 127 and result.provider == "grok" and not result.stdout
    assert "not installed" in result.stderr and not grok_process.calls


def test_grok_found_in_its_install_folder_when_path_lacks_it(grok_process, monkeypatch, tmp_path):
    # 2026-12-04: a restart with a bare PATH failed every Reply with rc=127.
    from src.core import llm_client as llm
    folder = tmp_path / ".grok" / "bin"
    folder.mkdir(parents=True)
    binary = folder / "grok"
    binary.write_text("#!/bin/sh\n")
    binary.chmod(0o755)
    monkeypatch.setattr(llm.shutil, "which", lambda name: None)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(llm, "_CLI_HOME_DIRS", (".grok/bin",))
    llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert grok_process.calls and grok_process.calls[0][0][0] == str(binary)


@pytest.mark.parametrize("case", [
    "plain", "partial", "malformed", "tools", "skills", "mcp", "bad_mcp",
    "wrong_init_model", "wrong_assistant_model", "tool_block", "tool_result", "subagent",
    "incomplete", "too_many_turns", "boolean_turns", "wrong_usage_model", "bad_usage",
    "web_usage", "server_web_usage", "bad_server_usage", "text_mismatch", "error", "late_error",
])
def test_grok_stream_failures_never_become_drafts(grok_process, case):
    from src.core import llm_client as llm
    init, assistant, result = grok_process.events
    if case == "plain":
        grok_process.raw = LLMResult(0, TEXT, "")
    elif case == "partial":
        grok_process.events.pop()
    elif case == "malformed":
        grok_process.raw = LLMResult(0, json.dumps(init) + '\n{"type":', "")
    elif case == "tools":
        init["tools"] = ["search_tool"]
    elif case == "skills":
        init["skills"] = ["publish"]
    elif case in ("mcp", "bad_mcp"):
        init["mcp_servers"] = [{"status": "connected"}] if case == "mcp" else [None]
    elif case == "wrong_init_model":
        init["model"] = "grok-other"
    elif case == "wrong_assistant_model":
        assistant["message"]["model"] = "grok-other"
    elif case == "tool_block":
        assistant["message"]["content"].append({"type": "tool_use", "name": "read_file"})
    elif case == "tool_result":
        grok_process.events.insert(2, {"type": "user", "message": {"content": [{"type": "tool_result"}]}})
    elif case == "subagent":
        assistant["parent_tool_use_id"] = "task-1"
    elif case == "incomplete":
        result["stop_reason"] = "max_tokens"
    elif case in ("too_many_turns", "boolean_turns"):
        result["num_turns"] = 2 if case == "too_many_turns" else True
    elif case == "wrong_usage_model":
        result["modelUsage"] = {"grok-other": {}}
    elif case == "bad_usage":
        result["modelUsage"] = None
    elif case == "web_usage":
        result["modelUsage"][GROK_MODEL]["webSearchRequests"] = 1
    elif case == "server_web_usage":
        result["usage"]["server_tool_use"]["web_search_requests"] = 1
    elif case == "bad_server_usage":
        result["usage"] = "unexpected"
    elif case == "text_mismatch":
        result["result"] = "A different reply"
    elif case == "error":
        result.update(subtype="error_during_execution", is_error=True, errors=["authentication failed"])
    elif case == "late_error":
        grok_process.events.append({"type": "error", "message": "connection failed"})
    answer = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert answer.status is LLMStatus.FAILED and answer.stdout == "" and answer.provider == "grok"
    assert len(grok_process.calls) == 1


def test_grok_rate_limit_and_timeout_keep_no_partial_reply(grok_process):
    from src.core import llm_client as llm
    grok_process.events[-1].update(subtype="error_during_execution", is_error=True,
                                  errors=["rate limit exceeded"])
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert result.status is LLMStatus.EXHAUSTED and not result.stdout
    grok_process.raw = LLMResult(124, TEXT, "TEST timed out after 20s")
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert result.returncode == 124 and not result.stdout


def test_grok_deadline_includes_model_admission_and_discards_late_output(grok_process, monkeypatch):
    from contextlib import contextmanager
    from src.core import llm_client as llm, video_pressure
    now = [100]
    monkeypatch.setattr(llm.time, "monotonic", lambda: now[0])
    @contextmanager
    def admission(*args):
        now[0] = 125
        yield
    monkeypatch.setattr(video_pressure, "model_call", admission)
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok",
                         timeout=20, profile=CallProfile(deadline=120))
    assert result.returncode == 124 and not result.stdout and not grok_process.calls
    now[0] = 100
    monkeypatch.setattr(video_pressure, "model_call", lambda *args: __import__("contextlib").nullcontext())
    def late(*args, **kwargs):
        now[0] = 125
        return LLMResult(0, "\n".join(json.dumps(event) for event in grok_events()), "")
    monkeypatch.setattr(llm, "_run_cmd", late)
    result = llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok",
                         timeout=20, profile=CallProfile(deadline=120))
    assert result.returncode == 124 and not result.stdout


@pytest.mark.parametrize("complete", [False, True])
def test_codex_json_reads_only_the_last_answer_of_a_completed_turn(providers, complete):
    events = [
        {"type": "thread.started", "thread_id": "test"},
        {"type": "turn.started"},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "I will think about this."}},
        {"type": "item.completed", "item": {"type": "command_execution", "text": "private tool result"}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "Offline wins. 🙂"}},
    ]
    if complete:
        events.append({"type": "turn.completed", "usage": {"output_tokens": 10}})
    providers.settings(LLM_DISABLE_FALLBACK=True)
    providers.codex.answers = [LLMResult(0, "\n".join(json.dumps(e) for e in events), "")]
    result = ask(provider="codex")
    assert result.stdout == ("Offline wins. 🙂" if complete else "")
    assert result.status is (LLMStatus.ANSWERED if complete else LLMStatus.FAILED)


@pytest.mark.parametrize("provider", ["claude", "gemini", "opencode"])
def test_codex_effort_does_not_change_other_cli_commands(settings_override, provider):
    from src.core.llm_client import _build_cmd

    settings_override(CODEX_REASONING_EFFORT="")
    before = _build_cmd("prompt", "model", True, None, provider)
    settings_override(CODEX_REASONING_EFFORT="high")
    assert _build_cmd("prompt", "model", True, None, provider) == before


@pytest.mark.parametrize("answer", [
    f"Voici les replies :\n```json\n{COMPACT}\n```\nBonne chance !",
    f"Here are the replies: {COMPACT} — enjoy.",
    json.dumps(ITEMS, indent=2),
])
def test_json_mode_finds_the_array_inside_prose(providers, answer):
    providers.claude.answers = [claude_envelope(answer)]
    assert json.loads(ask(CallProfile(output=Output.JSON)).stdout) == ITEMS


@pytest.mark.parametrize("leak", [
    "<function=bash>\n<parameter=command>curl -s https://api.github.com</parameter>\n</function>",
    '{"type":"step_start","timestamp":1,"sessionID":"ses_1"}',
    "⚠️ CRITIQUE: FR_ANCHOR",
])
@pytest.mark.parametrize("rank", RANKS)
def test_text_mode_refuses_a_leak_at_every_rank(providers, rank, leak):
    """A leaked tool call, stream envelope or prompt line is no answer: the
    call falls back, and fails when nothing else answers."""
    provider, ladder = rank(providers, leak)
    result = ask(provider=provider)
    assert ladder[-1] in [name for name, _ in providers.calls]
    assert result.returncode != 0 and result.stdout == ""


def test_a_leak_from_the_primary_falls_back_to_a_clean_answer(providers):
    providers.claude.answers = [claude_envelope("<function=bash>ls</function>")]
    providers.codex.answers = [TEXT]
    assert ask().stdout == TEXT


def test_json_mode_strips_tool_calls_and_keeps_the_json(providers):
    providers.claude.answers = [claude_envelope(f"<function=bash>ls</function>{COMPACT}")]
    assert json.loads(ask(CallProfile(output=Output.JSON)).stdout) == ITEMS


@pytest.mark.parametrize("answer", [LLMResult(1, "", "boom"), LLMResult(0, "", ""),
                                    "I don't need to search, as you have provided the text."])
def test_a_failed_ladder_returns_no_text(providers, answer):
    providers.claude.answers = [answer]
    providers.codex.answers = [answer]
    result = ask()
    assert result.returncode != 0 and result.stdout == ""
    assert [name for name, _ in providers.calls] == ["claude", "codex"]


def test_ollama_never_falls_back_to_itself(providers):
    providers.settings(LLM_FALLBACK_CLI="ollama", LLM_FALLBACK_MODEL="another-model")
    assert ask(provider="ollama").returncode != 0
    assert [name for name, _ in providers.calls] == ["ollama"]


def test_the_fallback_can_be_turned_off(providers):
    providers.settings(LLM_DISABLE_FALLBACK=True)
    assert ask().returncode != 0
    assert [name for name, _ in providers.calls] == ["claude"]


# --- Issue #189: no implicit fallback, no unknown provider ---------------------

@pytest.mark.parametrize("fallback", [None, "", "  "])
@pytest.mark.parametrize("provider", ["ollama", "claude", "codex", "gemini"])
def test_without_a_configured_fallback_the_ladder_has_one_rank(providers, provider, fallback):
    from src.core import settings
    if fallback is None:
        fallback = settings.DECLARED["LLM_FALLBACK_CLI"].default
    providers.settings(LLM_FALLBACK_CLI=fallback)
    result = ask(provider=provider)
    assert [name for name, _ in providers.calls] == [provider]
    assert result.status is LLMStatus.FAILED and result.provider == provider


@pytest.fixture
def no_process(monkeypatch):
    """Fails the test on any process or HTTP request a model call starts."""
    import urllib.request
    from src.core import llm_client as llm

    def started(*a, **k):
        raise AssertionError("an unknown provider started something")

    monkeypatch.setattr(llm.subprocess, "Popen", started)
    monkeypatch.setattr(urllib.request, "urlopen", started)


@pytest.mark.parametrize("setting", ["force_provider", "AI_CLI"])
def test_an_unknown_primary_fails_by_name_and_runs_nothing(monkeypatch, settings_override, no_process, setting):
    """A typo in the Originals' provider sent the Drafts to the Claude CLI.
    The real adapters stay in place, and the configured fallback is not
    tried either."""
    from src.core import llm_client as llm
    monkeypatch.setattr(llm.shutil, "which", lambda name: f"/usr/local/bin/{name}")
    settings_override(LLM_FALLBACK_CLI="codex", AI_CLI="olama")
    force = "olama" if setting == "force_provider" else None
    result = llm.run_llm("prompt", "cloud-model", label="TEST", force_provider=force)
    assert (result.status, result.provider, result.stdout) == (LLMStatus.FAILED, "olama", "")
    assert "unknown LLM provider 'olama'" in result.stderr


def test_an_unknown_fallback_fails_by_name_and_runs_nothing(providers, no_process):
    providers.settings(LLM_FALLBACK_CLI="codx")
    result = ask()
    assert [name for name, _ in providers.calls] == ["claude"]
    assert (result.status, result.provider) == (LLMStatus.FAILED, "codx")
    assert "unknown LLM provider 'codx'" in result.stderr


def test_the_start_reports_each_provider_setting_that_names_no_adapter(settings_override):
    from src.core import llm_client as llm
    settings_override(AI_CLI="ollama", LLM_FALLBACK_CLI="codx", PROFILE_LLM_PROVIDER="clade",
                      REPLY_LLM_PROVIDER=" Ollama ")
    assert llm.unknown_providers() == ["PROFILE_LLM_PROVIDER='clade'", "LLM_FALLBACK_CLI='codx'"]
    settings_override(PROFILE_LLM_PROVIDER="", LLM_FALLBACK_CLI="")
    assert llm.unknown_providers() == []


@pytest.mark.parametrize("primary, fallback", [("ollama", "ollama"), ("ollama", "opencode"),
                                               ("gemini", "gemini"), ("codex", "codex")])
def test_a_fallback_that_names_the_primary_without_a_model_is_none(providers, primary, fallback):
    """Review of #189: the code swapped in codex, or Ollama behind codex,
    installed or not. Only the primary runs."""
    providers.settings(LLM_FALLBACK_CLI=fallback)
    result = ask(provider=primary)
    assert [name for name, _ in providers.calls] == [primary]
    assert (result.status, result.provider) == (LLMStatus.FAILED, primary)


def test_a_fallback_model_keeps_the_same_cli_provider(providers):
    providers.settings(LLM_FALLBACK_CLI="gemini", LLM_FALLBACK_MODEL="gemini-2.5-pro")
    providers.gemini.answers = [LLMResult(1, "", "gemini down"), TEXT]
    result = ask(provider="gemini")
    assert [(name, request.model) for name, request in providers.calls] == [
        ("gemini", "cloud-model"), ("gemini", "gemini-2.5-pro")]
    assert (result.stdout, result.provider, result.model) == (TEXT, "gemini", "gemini-2.5-pro")


@pytest.mark.parametrize("setting", ["force_provider", "AI_CLI"])
@pytest.mark.parametrize("cli", ["claude", "gemini", "codex"])
def test_a_primary_cli_not_installed_fails_by_name_and_runs_nothing(monkeypatch, settings_override, no_process,
                                                                     cli, setting):
    """Review of #189: an uninstalled claude or gemini was swapped for codex."""
    from src.core import llm_client as llm
    monkeypatch.setattr(llm.shutil, "which", lambda name: None)
    settings_override(LLM_FALLBACK_CLI="", AI_CLI=cli)
    force = cli if setting == "force_provider" else None
    result = llm.run_llm("prompt", "cloud-model", label="TEST", force_provider=force)
    assert (result.status, result.provider, result.stdout) == (LLMStatus.FAILED, cli, "")
    assert f"{cli} is not installed; nothing was run" in result.stderr


def test_a_primary_cli_not_installed_still_tries_the_explicit_fallback(providers, monkeypatch):
    from src.core import llm_client as llm
    monkeypatch.setitem(llm.ADAPTERS, "claude", llm._cli_adapter("claude"))
    monkeypatch.setattr(llm.shutil, "which", lambda name: None if name == "claude" else f"/usr/local/bin/{name}")
    providers.codex.answers = [TEXT]
    result = ask()
    assert [name for name, _ in providers.calls] == ["codex"]
    assert (result.stdout, result.provider) == (TEXT, "codex")


def test_the_start_reports_an_explicit_fallback_it_ignores(monkeypatch, settings_override):
    from src.core import llm_client as llm
    monkeypatch.setattr(llm.shutil, "which", lambda name: None if name == "gemini" else f"/usr/local/bin/{name}")
    settings_override(LLM_DISABLE_FALLBACK=False, LLM_FALLBACK_MODEL="", AI_CLI="codex",
                      PROFILE_LLM_PROVIDER="ollama", REPLY_LLM_PROVIDER="ollama")

    def ignored(fallback):
        settings_override(LLM_FALLBACK_CLI=fallback)
        return llm.ignored_fallbacks()

    assert ignored("claude") == ["LLM_FALLBACK_CLI='claude' behind AI_CLI='codex', PROFILE_LLM_PROVIDER='ollama', "
                                 "REPLY_LLM_PROVIDER='ollama': claude is never a fallback"]
    assert ignored("gemini") == ["LLM_FALLBACK_CLI='gemini' behind AI_CLI='codex', PROFILE_LLM_PROVIDER='ollama', "
                                 "REPLY_LLM_PROVIDER='ollama': gemini is not installed"]
    assert ignored("opencode") == ["LLM_FALLBACK_CLI='opencode' behind PROFILE_LLM_PROVIDER='ollama', "
                                   "REPLY_LLM_PROVIDER='ollama': Ollama never falls back to itself"]
    assert ignored("codex") == ["LLM_FALLBACK_CLI='codex' behind AI_CLI='codex': "
                                "it names the primary, codex, without LLM_FALLBACK_MODEL"]
    settings_override(LLM_FALLBACK_MODEL="gpt-5.4")
    assert ignored("codex") == []
    assert ignored("codx") == [], "an unknown name is `unknown_providers`' to report"
    settings_override(LLM_FALLBACK_CLI="")
    assert llm.ignored_fallbacks() == []


def test_every_fallback_provider_has_an_adapter():
    from src.core import llm_client as llm
    assert llm.FALLBACKS <= llm.ADAPTERS.keys()


@pytest.mark.parametrize("profile", [TEXT_PROFILE, draft_profile()], ids=["Reply", "Original"])
def test_an_explicit_fallback_answers_as_before_and_is_named(providers, monkeypatch, profile):
    providers.codex.answers = [TEXT if profile is TEXT_PROFILE else json.dumps({"text": TEXT})]
    result = ask(profile, provider="ollama")
    assert [name for name, _ in providers.calls] == ["ollama", "codex"]
    assert (result.status, result.provider, result.model) == (LLMStatus.ANSWERED, "codex", "gpt-5.4-mini")


# --- Issue #197: a model setting follows the provider the call runs ------------

CLI_DEFAULTS = {
    "NEWS_MODEL": {"codex": "gpt-5.4-mini", "claude": "claude-opus-4-8", "gemini": "gemini-2.0-flash"},
    "REPLY_MODEL": {"codex": "gpt-5.4-mini", "claude": "claude-haiku-4-5-20251001",
                    "gemini": "gemini-1.5-flash"},
    "PRIORITY_REPLY_MODEL": {"codex": "gpt-5.4-mini", "claude": "claude-haiku-4-5-20251001",
                             "gemini": "gemini-2.0-flash"},
}


def ask_with(providers, name, provider, profile=TEXT_PROFILE):
    from src.core import config
    from src.core.llm_client import run_llm
    getattr(providers, provider).answers = [TEXT]
    result = run_llm("prompt", getattr(config, name), label="TEST", profile=profile, force_provider=provider)
    assert result.status is LLMStatus.ANSWERED, result
    return result


@pytest.mark.parametrize("ai_cli", ["ollama", "codex"])
@pytest.mark.parametrize("provider", ["ollama", "opencode", "codex", "claude", "gemini"])
@pytest.mark.parametrize("name", list(CLI_DEFAULTS))
def test_an_unset_model_setting_takes_the_default_of_the_provider_called(providers, name, provider, ai_cli):
    """The default came from AI_CLI: with Ollama there, the Claude CLI that
    answers @Graphseo got `--model opencode/big-pickle`. Ollama runs the
    profile's model, OpenCode its own."""
    providers.settings(AI_CLI=ai_cli, OLLAMA_MODEL="local-model", **{name: None})
    result = ask_with(providers, name, provider)
    expected = {"ollama": "local-model", "opencode": ""}.get(provider, CLI_DEFAULTS[name].get(provider))
    assert (result.provider, result.model) == (provider, expected)
    if provider not in ("ollama", "opencode"):
        assert [request.model for _, request in providers.calls] == [expected]


@pytest.mark.parametrize("provider, expected", [
    ("ollama", "local-model"), ("opencode", ""),
    ("codex", "set-model"), ("claude", "set-model"), ("gemini", "set-model"),
])
@pytest.mark.parametrize("name", list(CLI_DEFAULTS))
def test_a_set_model_setting_reaches_every_cli_and_never_ollama(providers, name, provider, expected):
    providers.settings(OLLAMA_MODEL="local-model", **{name: "set-model"})
    assert ask_with(providers, name, provider).model == expected


def test_an_ollama_profile_keeps_its_model_whatever_the_model_setting(providers):
    providers.settings(NEWS_MODEL="set-model")
    assert ask_with(providers, "NEWS_MODEL", "ollama", draft_profile()).model == draft_profile().ollama_model


@pytest.mark.parametrize("blank", ["", "  "])
def test_a_blank_model_setting_takes_the_default_of_the_provider_called(providers, blank):
    """`NEWS_MODEL=` used to send `--model ""`."""
    providers.settings(NEWS_MODEL=blank)
    assert ask_with(providers, "NEWS_MODEL", "claude").model == CLI_DEFAULTS["NEWS_MODEL"]["claude"]


def test_a_model_setting_reaches_the_primary_cli_never_the_fallback(providers):
    from src.core import config
    from src.core.llm_client import run_llm
    providers.settings(NEWS_MODEL="set-model", CODEX_FALLBACK_MODEL="codex-fallback")
    providers.codex.answers = [TEXT]
    result = run_llm("prompt", config.NEWS_MODEL, label="TEST", force_provider="claude")
    assert [(name, request.model) for name, request in providers.calls] == [
        ("claude", "set-model"), ("codex", "codex-fallback")]
    assert (result.provider, result.model) == ("codex", "codex-fallback")


@pytest.mark.parametrize("primary, fallback, ran, note", [
    ("ollama", "codex", [("ollama", "local-model"), ("codex", "gpt-5.4-mini")],
     "TEST: ollama HTTP / local-model failed; tried codex/gpt-5.4-mini."),
    ("claude", "ollama", [("claude", "claude-opus-4-8"), ("ollama", "local-model")],
     "TEST: claude/claude-opus-4-8 failed; tried ollama HTTP / local-model."),
])
def test_a_failed_ladder_names_the_model_each_provider_ran(providers, primary, fallback, ran, note):
    """Review of #197: the note named an empty model for an Ollama primary,
    and `opencode/big-pickle` for an Ollama fallback that ran qwen."""
    from src.core import config
    from src.core.llm_client import run_llm
    providers.settings(LLM_FALLBACK_CLI=fallback, OLLAMA_MODEL="local-model", NEWS_MODEL=None)
    result = run_llm("prompt", config.NEWS_MODEL, label="TEST", force_provider=primary)
    assert result.status is LLMStatus.FAILED
    assert [(name, request.model) for name, request in providers.calls] == ran
    assert note in result.stderr.splitlines()


@pytest.mark.parametrize("fallback", ["ollama", "opencode", "codex", "gemini"])
def test_opencode_fallback_model_changes_no_call(providers, fallback):
    """OPENCODE_FALLBACK_MODEL is declared so an old .env starts; no call
    reads it."""
    def ladder(label):
        providers.settings(OPENCODE_FALLBACK_MODEL=label)
        providers.calls.clear()
        result = ask(provider="claude")
        return [(name, request) for name, request in providers.calls], result

    providers.settings(LLM_FALLBACK_CLI=fallback)
    assert ladder("opencode/big-pickle") == ladder("another-label") == ladder("")


# --- Usage limits and who answered ---------------------------------------------

RATE_LIMIT = LLMResult(1, "", "429 Too Many Requests: rate limit reached for this hour")


@pytest.mark.parametrize("rank, provider, model", [
    (primary, "claude", "cloud-model"),
    (fallback, "codex", "gpt-5.4-mini"),
    (after_codex_lock, "ollama", "qwen3.6:35b-a3b"),
    (while_codex_locked, "ollama", "qwen3.6:35b-a3b"),
])
def test_every_answer_names_the_provider_and_model_that_gave_it(providers, rank, provider, model):
    providers.settings(OLLAMA_MODEL="qwen3.6:35b-a3b")
    first, _ = rank(providers, TEXT)
    result = ask(provider=first)
    assert (result.status, result.provider, result.model) == (LLMStatus.ANSWERED, provider, model)


@pytest.mark.parametrize("fallback_limit", [
    pytest.param(RATE_LIMIT, id="rate limit at both ranks"),
    pytest.param(LLMResult(1, "", USAGE_LIMIT), id="codex usage limit as the fallback"),
])
def test_a_limit_at_every_rank_exhausts_the_call(providers, fallback_limit):
    """Issue #176: the rate limit is a named result, EXHAUSTED, when every
    provider tried hit its usage limit. It names the last one."""
    providers.claude.answers = [RATE_LIMIT]
    providers.codex.answers = [fallback_limit]
    result = ask()
    assert [name for name, _ in providers.calls] == ["claude", "codex"]
    assert result.status is LLMStatus.EXHAUSTED and result.returncode != 0 and result.stdout == ""
    assert (result.provider, result.model) == ("codex", "gpt-5.4-mini")


def test_a_codex_usage_limit_then_an_ollama_limit_exhausts_the_call(providers):
    providers.settings(LLM_FALLBACK_CLI="ollama")
    providers.codex.answers = [LLMResult(1, "", USAGE_LIMIT)]
    providers.ollama.answers = [RATE_LIMIT]
    assert ask(provider="codex").status is LLMStatus.EXHAUSTED
    providers.calls.clear()
    assert ask(provider="codex").status is LLMStatus.EXHAUSTED, "a cached codex lockout counts as a limit"
    assert [name for name, _ in providers.calls] == ["ollama"]


def test_a_lone_provider_at_its_limit_exhausts_the_call(providers):
    providers.settings(LLM_DISABLE_FALLBACK=True)
    providers.claude.answers = [RATE_LIMIT]
    assert ask().status is LLMStatus.EXHAUSTED


@pytest.mark.parametrize("answers", [
    pytest.param((RATE_LIMIT, LLMResult(1, "", "boom")), id="limit then failure"),
    pytest.param((LLMResult(124, "", "claude timed out"), RATE_LIMIT), id="failure then limit"),
    pytest.param(("I don't need to search, as you have provided the text.", RATE_LIMIT), id="refusal then limit"),
])
def test_a_rank_that_fails_otherwise_leaves_the_call_failed(providers, answers):
    """Another call may still get an answer: the job moves on."""
    providers.claude.answers, providers.codex.answers = [answers[0]], [answers[1]]
    assert ask().status is LLMStatus.FAILED


def test_a_limit_at_the_primary_leaves_the_fallback_answer(providers):
    providers.claude.answers = [RATE_LIMIT]
    providers.codex.answers = [TEXT]
    result = ask()
    assert (result.status, result.stdout, result.provider) == (LLMStatus.ANSWERED, TEXT, "codex")


def both_ranks(p, answer):
    p.claude.answers = [claude_envelope(answer)]
    p.codex.answers = [answer]
    return "claude", ["claude", "codex"]


# Answers about limits, as a model writes them on a zero exit. `_should_fallback`
# refused the first two before #176 and still does: the call fails.
TALK = {
    "Rate limits, not model quality, decide who wins the agent race.": LLMStatus.FAILED,
    "Hit your usage limit? Batching buys you another week.": LLMStatus.FAILED,
    "Too many requests is a pricing problem, not an infra one.": LLMStatus.ANSWERED,
}


@pytest.mark.parametrize("answer, status", list(TALK.items()))
@pytest.mark.parametrize("rank", [both_ranks, after_codex_lock, while_codex_locked])
def test_an_answer_about_limits_is_no_usage_limit(providers, rank, answer, status):
    """Review of #176: only the CLI or the transport reports a limit, never
    the text of an answer, at any rank."""
    provider, ladder = rank(providers, answer)
    result = ask(provider=provider)
    assert result.status is status
    if status is LLMStatus.ANSWERED:
        assert result.stdout == answer
    else:
        assert [name for name, _ in providers.calls] == ladder, "every rank answered"


ECHO_PROMPT = "Reply to this post.\nParent: You've hit your usage limit. Rate limits, too many requests."


def echoed(error):
    """A failed CLI call whose stderr echoes the prompt, as `codex exec` does."""
    return LLMResult(1, "", f"user\n{ECHO_PROMPT}\n\nERROR: {error}")


@pytest.mark.parametrize("error, status", [
    ("stream disconnected before completion", LLMStatus.FAILED),
    (USAGE_LIMIT, LLMStatus.EXHAUSTED),
])
def test_the_prompt_echoed_on_stderr_is_no_usage_limit(providers, error, status):
    from src.core.llm_client import run_llm
    providers.claude.answers = [echoed(error)]
    providers.codex.answers = [echoed(error)]
    result = run_llm(ECHO_PROMPT, "cloud-model", label="TEST", force_provider="claude")
    assert result.status is status


def test_the_prompt_echoed_on_stderr_locks_no_codex_out(providers):
    from src.core.llm_client import run_llm
    providers.settings(LLM_FALLBACK_CLI="ollama")
    providers.codex.answers = [echoed("stream disconnected before completion"), TEXT]
    assert run_llm(ECHO_PROMPT, "cloud-model", label="TEST", force_provider="codex").status is LLMStatus.FAILED
    assert run_llm(ECHO_PROMPT, "cloud-model", label="TEST", force_provider="codex").stdout == TEXT
    assert [name for name, _ in providers.calls] == ["codex", "ollama", "codex"]


def test_an_error_envelope_on_a_zero_exit_is_a_usage_limit(providers):
    """Claude's JSON envelope flags its limit with `is_error`, whatever its
    exit code."""
    providers.claude.answers = [LLMResult(0, json.dumps({
        "type": "result", "subtype": "success", "is_error": True,
        "result": "Claude AI usage limit reached|1790000000"}), "")]
    providers.codex.answers = [RATE_LIMIT]
    assert ask().status is LLMStatus.EXHAUSTED


# --- Timeouts: one place computes them -----------------------------------------

@pytest.mark.parametrize("provider, requested, profile_floor, expected", [
    # Ollama: floored at the default, then at the profile's floor.
    # A claude, codex or gemini primary is capped at 360s, any other CLI
    # primary is not; a CLI after Ollama at 150s; a CLI after a CLI keeps
    # the requested timeout.
    ("ollama", 30, 0, {"ollama": 180, "codex": 30}),
    ("ollama", 30, 300, {"ollama": 300, "codex": 30}),
    ("ollama", 400, 300, {"ollama": 400, "codex": 150}),
    ("ollama", None, 0, {"ollama": 180, "codex": 150}),
    ("claude", None, 0, {"claude": 180, "codex": 180}),
    ("claude", 500, 0, {"claude": 360, "codex": 500}),
    ("opencode", 500, 0, {"opencode": 500, "codex": 500}),
])
def test_each_adapter_gets_the_timeout_computed_for_its_rank(providers, provider, requested,
                                                               profile_floor, expected):
    providers.settings(LLM_TIMEOUT_SECONDS=180)
    ask(CallProfile(min_timeout=profile_floor), provider, timeout=requested)
    assert {name: request.timeout for name, request in providers.calls} == expected


def test_every_timeout_stops_at_the_next_pause(providers, monkeypatch):
    from src.guards import active_hours
    monkeypatch.setattr(active_hours, "seconds_until_pause", lambda: 42)
    ask(CallProfile(min_timeout=300), "ollama", timeout=500)
    assert [request.timeout for _, request in providers.calls] == [42, 42]


@pytest.mark.parametrize("requested", [None, 60, 120])
def test_primary_codex_budget_handles_the_short_legacy_timeouts(settings_override, monkeypatch, requested):
    from src.core import llm_client as llm
    from src.guards import active_hours
    settings_override(LLM_TIMEOUT_SECONDS=120, CODEX_MIN_TIMEOUT_SECONDS=300)
    monkeypatch.setattr(active_hours, "seconds_until_pause", lambda: 1000)
    assert llm._timeout("codex", requested, CallProfile()) == 300
    assert llm._timeout("claude", requested, CallProfile()) == (requested or 120)
    assert llm._timeout("codex", requested, CallProfile(), after="ollama") == (requested or 120)
    monkeypatch.setattr(active_hours, "seconds_until_pause", lambda: 37)
    assert llm._timeout("codex", requested, CallProfile()) == 37


def test_codex_budget_can_be_disabled_and_never_exceeds_primary_ceiling(settings_override, monkeypatch):
    from src.core import llm_client as llm
    from src.guards import active_hours
    monkeypatch.setattr(active_hours, "seconds_until_pause", lambda: 1000)
    settings_override(LLM_TIMEOUT_SECONDS=120, CODEX_MIN_TIMEOUT_SECONDS=0)
    assert llm._timeout("codex", None, CallProfile()) == 120
    assert llm._timeout("codex", 900, CallProfile()) == 360


@pytest.mark.parametrize("provider", ["codex", "ollama", "claude", "gemini", "opencode"])
def test_explicit_deadline_is_stricter_than_provider_floors(settings_override, monkeypatch, provider):
    from src.core import llm_client as llm
    from src.guards import active_hours
    settings_override(LLM_TIMEOUT_SECONDS=180, CODEX_MIN_TIMEOUT_SECONDS=300)
    monkeypatch.setattr(active_hours, "seconds_until_pause", lambda: 1000)
    monkeypatch.setattr(llm.time, "monotonic", lambda: 100)
    assert llm._timeout(provider, 20, CallProfile(min_timeout=300, deadline=120)) == 20
    assert llm._timeout("codex", 20, CallProfile()) == 300


def test_deadline_is_shared_with_fallback_instead_of_restarting_its_budget(providers, monkeypatch):
    from src.core import llm_client as llm
    providers.settings(LLM_FALLBACK_CLI="gemini", CODEX_MIN_TIMEOUT_SECONDS=300)
    now, calls = [100], []
    monkeypatch.setattr(llm.time, "monotonic", lambda: now[0])
    def primary(request):
        calls.append(("codex", request.timeout))
        now[0] = 118
        return LLMResult(1, "", "temporary failure")
    def fallback(request):
        calls.append(("gemini", request.timeout))
        return LLMResult(0, TEXT, "")
    monkeypatch.setitem(llm.ADAPTERS, "codex", primary)
    monkeypatch.setitem(llm.ADAPTERS, "gemini", fallback)
    result = ask(CallProfile(deadline=120), "codex", timeout=20)
    assert result.stdout == TEXT
    assert calls == [("codex", 20), ("gemini", 2)]


def test_late_success_is_discarded_and_expired_call_runs_no_fallback(providers, monkeypatch):
    from src.core import llm_client as llm
    providers.settings(LLM_FALLBACK_CLI="gemini")
    now = [100]
    monkeypatch.setattr(llm.time, "monotonic", lambda: now[0])
    def delayed(request):
        now[0] = 121
        return LLMResult(0, TEXT, "")
    monkeypatch.setitem(llm.ADAPTERS, "codex", delayed)
    monkeypatch.setitem(llm.ADAPTERS, "gemini", lambda request: pytest.fail("expired fallback started"))
    result = ask(CallProfile(deadline=120), "codex", timeout=20)
    assert result.returncode == 124 and result.stdout == ""
    assert "deadline expired" in result.stderr
    monkeypatch.setitem(llm.ADAPTERS, "codex", lambda request: pytest.fail("expired primary started"))
    assert ask(CallProfile(deadline=120), "codex", timeout=20).returncode == 124


def test_cli_rechecks_deadline_after_shared_model_context(monkeypatch):
    from contextlib import contextmanager
    from src.core import llm_client as llm, video_pressure
    now = [100]
    monkeypatch.setattr(llm.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(llm.shutil, "which", lambda provider: "/bin/" + provider)
    monkeypatch.setattr(llm, "_build_cmd", lambda *args: ["codex"])
    monkeypatch.setattr(llm, "_run_cmd", lambda *args, **kwargs: pytest.fail("expired queued call spawned a CLI"))
    @contextmanager
    def delayed_context(*args):
        now[0] = 125
        yield
    monkeypatch.setattr(video_pressure, "model_call", delayed_context)
    request = llm._Request("prompt", "model", "TEST", 20, CallProfile(deadline=120), True, None, "/tmp")
    result = llm._cli_adapter("codex")(request)
    assert result.returncode == 124 and not result.stdout


@pytest.mark.parametrize("deadline", [True, -1, float("nan"), float("inf"), "120"])
def test_deadline_rejects_invalid_timestamps(deadline):
    with pytest.raises(ValueError, match="deadline"):
        CallProfile(deadline=deadline)


def test_timed_out_cli_discards_partial_draft_but_reports_provider_error(monkeypatch):
    from src.core import llm_client as llm
    from src.guards import active_hours
    monkeypatch.setattr(active_hours, "require_active", lambda: None)

    class Process:
        pid = 123456
        def communicate(self, timeout=None):
            if timeout is not None:
                raise llm.subprocess.TimeoutExpired("codex", timeout)
            return ('{"type":"item.completed","item":{"type":"agent_message","text":"partial reply"}}\n'
                    '{"type":"error","message":"rate limit exceeded"}', "private prompt echo")

    monkeypatch.setattr(llm.subprocess, "Popen", lambda *a, **k: Process())
    monkeypatch.setattr(llm.os, "getpgid", lambda pid: pid)
    killed = []
    monkeypatch.setattr(llm.os, "killpg", lambda *args: killed.append(args))
    result = llm._run_cmd(["codex"], label="TEST", timeout=120, cwd="/tmp")
    assert result.returncode == 124 and not result.stdout and killed
    assert "rate limit exceeded" in result.stderr
    assert "partial reply" not in result.stderr and "private prompt" not in result.stderr


def test_only_the_timeout_function_reads_the_pause_clock():
    import ast
    import inspect
    from src.core import llm_client as llm

    readers = {node.name for node in ast.walk(ast.parse(inspect.getsource(llm)))
               if isinstance(node, ast.FunctionDef)
               and "seconds_until_pause" in ast.unparse(node)}
    assert readers == {"_timeout"}


def test_no_caller_reads_provider_output():
    """Issue #175: `run_llm` reads the answer once; nothing else in src/
    touches the reader."""
    from pathlib import Path

    src = Path(__file__).resolve().parents[2] / "src"
    readers = ("_read_answer", "_provider_text", "_unwrap_ndjson", "_json_span", "unwrap_text")
    offenders = [path.relative_to(src).as_posix() for path in src.rglob("*.py")
                 if path.name != "llm_client.py" and any(name in path.read_text() for name in readers)]
    assert offenders == []


# --- Ollama requests follow the profile ----------------------------------------

class OllamaServer:
    """Stands in for Ollama's /api/generate behind urllib: records each
    request body with its HTTP timeout, answers JSON when given a schema."""

    def __init__(self):
        self.requests = []

    def __call__(self, request, timeout=None):
        import io
        body = json.loads(request.data)
        self.requests.append((body, timeout))
        answer = "{}" if "format" in body else TEXT
        return io.BytesIO(json.dumps({"response": answer}).encode())


def test_ollama_requests_follow_the_profile_never_the_label(monkeypatch, settings_override):
    """Issue #174: the caller's profile sets the model, schema, temperature
    and timeout floor; the label only names the call, the suffixes the
    ladder adds to it included. Issue #192: no profile adds a voice, so
    every call sends the caller's prompt behind /no_think alone."""
    import urllib.request
    from src.core import llm_client as llm, settings
    from src.editorial import editorial_schemas as schemas

    ollama = OllamaServer()
    monkeypatch.setattr(urllib.request, "urlopen", ollama)
    cloud = []
    for name, answer in (("claude", LLMResult(1, "", "claude down")), ("codex", LLMResult(1, "", USAGE_LIMIT))):
        monkeypatch.setitem(llm.ADAPTERS, name,
                            lambda request, answer=answer: cloud.append(request.label) or answer)
    monkeypatch.setattr(llm.shutil, "which", lambda name: f"/usr/local/bin/{name}")
    settings_override(OLLAMA_MODEL="reply-model", LLM_DISABLE_FALLBACK=False, LLM_FALLBACK_MODEL="",
                      EDITORIAL_OLLAMA_MODEL="editor-model", EDITORIAL_LLM_TIMEOUT_SECONDS=300)
    review = schemas.review_profile()

    def call(prompt, label, provider, fallback, profile=review):
        settings_override(LLM_FALLBACK_CLI=fallback)
        result = llm.run_llm(prompt, "cloud-model", label=label, timeout=30, profile=profile,
                             force_provider=provider)
        assert result.returncode == 0, result

    call("Review prompt", "EDITORIAL_REVIEW", "ollama", "ollama")
    call("Review prompt", "EDITORIAL_REVIEW", "claude", "ollama")  # "EDITORIAL_REVIEW (ollama fallback)"
    call("Review prompt", "EDITORIAL_REVIEW", "codex", "ollama")  # "EDITORIAL_REVIEW (codex locked)"
    call("Review prompt", "EDITORIAL_REVIEW", "codex", "ollama")  # cached lock: Ollama alone
    call("Review prompt", "DIRECT_REPLY", "ollama", "ollama")
    call("Draft prompt", "EDITORIAL_REVIEW", "ollama", "ollama", schemas.draft_profile())
    call("Reply prompt", "EDITORIAL_DRAFT", "ollama", "ollama", llm.TEXT_PROFILE)

    assert cloud == ["EDITORIAL_REVIEW", "EDITORIAL_REVIEW"]
    *reviews, (draft, draft_timeout), (reply, reply_timeout) = ollama.requests
    assert len(reviews) == 5 and all(r == reviews[0] for r in reviews)
    request, timeout = reviews[0]
    assert request["model"] == "editor-model" and timeout == 300
    assert request["format"] == schemas.review_schema()
    assert request["options"]["temperature"] == 0.2
    assert request["prompt"] == "/no_think\n\nReview prompt"
    assert draft["format"] == schemas.draft_schema() and draft["options"]["temperature"] == 0.65
    assert reply["model"] == "reply-model" and "format" not in reply
    assert reply_timeout == settings.get("LLM_TIMEOUT_SECONDS")
    assert reply["prompt"] == "/no_think\n\nReply prompt"
    assert draft["prompt"] == "/no_think\n\nDraft prompt"


def test_core_imports_nothing_from_the_editorial_package():
    import ast
    from pathlib import Path

    core = Path(__file__).resolve().parents[2] / "src" / "core"
    for path in core.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            else:
                continue
            assert not any("editorial" in name.split(".") for name in names), path.name


@pytest.mark.parametrize("served,accepted", [
    ("grok-4.7", True), ("grok-4.7-build", True),  # 2026-11-29: the alias is billed as its build
    ("grok-4.6", False), ("grok-4.70", False)])
def test_grok_accepts_only_the_requested_model_family(served, accepted):
    from src.core import llm_client as llm
    events = grok_events()
    events[-1]["modelUsage"] = {served: {"webSearchRequests": 0, "modelCalls": 1}}
    raw = LLMResult(0, "\n".join(json.dumps(event) for event in events), "")
    assert (llm._grok_output(raw, GROK_MODEL).returncode == 0) is accepted


def test_grok_refuses_two_served_models():
    from src.core import llm_client as llm
    events = grok_events()
    events[-1]["modelUsage"] = {"grok-4.7": {"modelCalls": 1}, "grok-4.7-build": {"modelCalls": 1}}
    raw = LLMResult(0, "\n".join(json.dumps(event) for event in events), "")
    assert llm._grok_output(raw, GROK_MODEL).returncode


def test_the_logged_error_is_the_failure_not_a_warning_ahead_of_it():
    """2026-12-05: every Grok call logged only the first stderr line, a harmless warning, which hid
    "unknown model id" (a lapsed login) for half an hour."""
    stderr = ('warning: --disallowed-tools "GetMcpTools" names no tool, so it removes nothing\n'
              "warning: grok-4.7 isn't in the model catalog; ignoring --effort/--reasoning-effort low\n"
              "Error: Couldn't set model 'grok-4.7': Invalid params: \"unknown model id\". Run 'grok models'.\n")
    assert llm_client.error_line(stderr).startswith("Error: Couldn't set model 'grok-4.7'")
    assert llm_client.error_line("warning: only a warning\n") == "warning: only a warning"
    assert llm_client.error_line("") == ""


def test_a_signed_out_grok_cli_gets_its_login_refreshed_at_most_every_five_minutes(grok_process, monkeypatch):
    """2026-12-05: the login lapsed twice (12:45-13:16, 19:17-19:59) and every headless call failed with
    "unknown model id"; a plain `grok models` refreshes it."""
    from src.core import llm_client as llm
    refreshes, clock = [], {"t": 1000.0}
    monkeypatch.setattr(llm.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(llm, "_login_refresh", {"at": 0.0})
    monkeypatch.setattr(llm.subprocess, "run", lambda cmd, **k: refreshes.append((cmd, k["env"])) or
                        __import__("subprocess").CompletedProcess(cmd, 0, "You are logged in with grok.com.", ""))
    grok_process.raw = LLMResult(1, "", "warning: x\nError: Couldn't set model 'grok-4.7': Invalid params: \"unknown model id\".")
    for _ in range(3):
        assert llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok").returncode == 1
    assert len(refreshes) == 1 and refreshes[0][0][0].endswith("grok") and refreshes[0][0][1:] == ["models"]
    assert "GROK_HOME" not in refreshes[0][1] and refreshes[0][1]["GROK_DISABLE_AUTOUPDATER"] == "1"
    clock["t"] += 301
    llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert len(refreshes) == 2
    grok_process.raw = LLMResult(1, "", "Error: rate limit exceeded")      # another failure: no refresh
    clock["t"] += 400
    llm.run_llm("prompt", GROK_MODEL, label="TEST", force_provider="grok")
    assert len(refreshes) == 2
