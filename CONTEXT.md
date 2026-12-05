# @TheAIShrink

A persona-driven X account that publishes a few sourced AI posts a day and
converses through replies, within a ceiling set by the operator.

Current November 20 overlay: curated AI slopcore artist Replies and short technical
comments, up to 100/day; ordinary Originals are disabled. **Curated Reply** means a
source selected with audience evidence and, for artist videos, temporal visual review.
It does not require a public question. **Watched action** is a separately scoped like
or selectively reviewed native repost; neither authorizes a Reply. Older baseline
terms below do not override the current Account policy.

## Language

### Studio (2026-12-04)

**Studio post**:
A post of the account's own made by the studio: a Grok Imagine clip posted through Grok's own
"Post to X" (fresh, the daily dance, or quoting a hot AI post), an AI news take quoting a fresh
popular AI post, or a watched response. Counted in `creative_posts.json`, never in the Original
budget.
_Avoid_: original, video share

**Watched response**:
A Grok Imagine clip quoting a new original of the watched author, a few minutes after it appears.
_Avoid_: watched Reply (that one is text, under the post)

**Coach**:
The Operator's Grok bot in X chat that posts a game plan every half hour. A **coach pick** is a post
it tells us to answer, with its line; the pick lifts only the AI-topic and like-floor checks.
_Avoid_: Relation, VIP

**Follow-up heart**:
The like given to a reply to one of our Replies: one Reply per thread, then hearts only.
_Avoid_: thank-you

**Style card**:
The delivery chosen for one Reply draft (tiny with emoji, short, medium, funny, sharp, smart,
question), so Replies never all sound the same.

### Publishing

**Original**:
A top-level post the account writes itself from a source, carrying the source
link. At least three are targeted per day, six planned, eight at most.
_Avoid_: post, tweet, profile post

**Profile publication**:
Anything that appears on the account's profile timeline as its own: Originals,
quotes and reposts. Eight per Toronto calendar day, all kinds combined.
_Avoid_: profile post, post

**Slot**:
A fixed daily time window, with an Angle, in which at most one Original may be
published.
_Avoid_: window, schedule entry

**Angle**:
The brief a Slot gives its Original, set by the Account; every Trend slot
shares the Account's trend angle.
_Avoid_: purpose, brief

**Exceptional slot**:
The optional 20:45 Slot, reserved for news under twelve hours old or a useful
teaching source that the Editor judges exceptional.
_Avoid_: eighth post, breaking slot

**Trend slot**:
A Slot whose topic is the common thread of the Trending posts, told from a
fresh trusted article: 10:00, 13:00, 15:00 and the Startup post.
_Avoid_: viral slot, hot take

**Trending posts**:
The five fastest-rising posts of the Account's domain on X from the last 24
hours, found by its `[searches] trending` queries, stripped of
handles, mentions and links. They choose a Trend slot's topic and never supply
a fact.
_Avoid_: top tweets, viral posts

**Startup post**:
A Trend slot opened for 45 minutes each time the bot starts in waking hours,
restarts included, keyed by the start time.
_Avoid_: startup burst, boot post

**Pending slot**:
A Slot whose Original was submitted without a definite outcome; it is never
retried until the operator clears it, and until then it counts as a Profile
publication for the day's ceiling and the post spacing.

**Slot journal**:
The one owner of the Toronto day's editorial state, kept in
`editorial_state.json`: the day change, each Slot's Attempts and the
Editor's feedback, the Pending slot reserved, confirmed or released, the
Slots closed for the day, the source URLs already used, the recent texts
(published and pending), the day's submissions and the latest one. The
editorial cycle and the reach report ask it; neither reads the file.
_Avoid_: editorial state, state dict

**Write outcome**:
What one write to X (post, Reply, follow, like, pin) came to:
shipped, refused, failed before anything was sent, unconfirmed (it may have
reached X, the page never showed it), or dry run. Only a shipped write is
recorded in the ledger or counted by a job. A like names its outcomes
finely: liked is its shipped write, already liked and blocked are its
refusals; failed, unconfirmed and dry run keep their meaning. A follow
too: followed is its shipped write, already followed and each Follow
refusal are its refusals.
_Avoid_: success, result, ok

### Drafting and review

**Draft**:
A candidate Original produced for a Slot, tied to one source and to exact
passages quoted from it.

**Evidence**:
The exact source sentences a Draft relies on, attached by the application
rather than written by the generator.
_Avoid_: quote, citation

**Editor**:
The review, separate from drafting, that must explicitly approve a Draft
before it can be published: fixed checks on the text and its Evidence, then an
independent judgement of grounding, relevance, value, voice and novelty.
_Avoid_: reviewer, critic, gate

**Attempt**:
One Draft submitted to the Editor for a given Slot; a Slot allows three. A pass
that yields no Draft is not an Attempt.
_Avoid_: try, cycle, poll

### Conversation

**SI Reply wording**:
An Account's optional `reply_si_wording` preference: Reply prose replaces AI
with SI and Artificial Intelligence with Super Intelligence before validation.
Research keeps both vocabularies; evidence and literal references are preserved.
This vocabulary makes no claim about a system's achieved capabilities.

**Reply**:
A post answering someone else's post. Never a Profile publication, and no
daily total applies to Replies.
_Avoid_: comment, response, draft (reserved for Originals)

**Voice**:
The account's persona, written by the Operator in the Account's folder,
`voice_fr.md` for a French reply and `voice_en.md` for an English reply or an
Original, and rendered as one block, under the
configured handle, at the top of every Original and Reply prompt. A prompt
says what to write; only the Voice says who writes it.
_Avoid_: core identity, persona prompt, spine

**Call surface**:
What a model call is for, as its caller names it: a Reply, a priority
Reply, the reply search, a Relation's Reply, an Original. `llm_client`
declares each once, in `SURFACES`, with its model setting, its provider
setting and its CLI options; a caller names a surface and reads no model or
provider setting. Only a Relation's CLI, forced by its caller, overrides the
provider. Debate, replyback and the VIP scan run, for now, on surfaces bound
to `AI_CLI` rather than `REPLY_LLM_PROVIDER`, pending the Operator's decision.
_Avoid_: route, model setting, provider (each only a part of it)

**Reply call**:
What a Reply job asks of the model: its prompt template, Call surface, log
label, language rule, the Relation's CLI when forced, and call profile
(`reply_generator.ReplyCall`). It says what
to write; the Voice, never the Reply call, says who writes it.
_Avoid_: voice (reserved for the persona)

**Relation**:
How the Replies treat one particular account, set by the Account under its
handle: its own Reply prompt and the CLI that writes it, or a fixed dossier.
The Account also sets the VIP scan's default prompt, for a scanned handle
without a prompt of its own. The engine names no one.
_Avoid_: VIP prompt, persona, special case

**Reply generator**:
The one step that turns a post and a job's Reply call into reply text: it always
opens the prompt on the Voice and adds the hard rules, picks the reply language, and reads the
model's answer as reply text, a decline (SKIP), a failure or a rate limit.
Reply text comes with the provider and model that wrote it.
_Avoid_: reply drafter, reply writer

**Provider exhausted**:
A model call on which every provider tried, the primary and its fallback,
hit its usage limit, as the CLI or the transport reported it; a model's
answer about rate limits never counts. The Reply generator reads it as a rate limit, and the
Reply pipeline ends the job's cycle with the post left replayable. A limit
on the primary alone is no exhaustion: the fallback answers, and the Reply
is recorded under the fallback's provider and model.
_Avoid_: rate-limit code, quota error, exit 75

**Reply source**:
The selection that turns the posts a Reply job scraped into its candidates,
from what the job declares: the oldest post it answers, root posts only or
not, the author a scanned profile's posts must carry, the Account's niche or
not, and the order. A post without a URL or text, or of unknown or negative
age, is never a candidate. The job keeps what it scrapes, its budget and its
Reply call.
_Avoid_: selection filters, candidate filter

**Reply pipeline**:
The one path from a job's candidates to shipped Replies: Reply admission
before the Reply generator, the write, then the engagement log for a Reply
that shipped. It sets aside, until restart, the posts a job is done with
(refused for good, declined, answered) and leaves the others replayable.
_Avoid_: reply loop, reply engine

**Debate turn**:
A Reply to an Engager, in answer to what they said to the account. Disabled
for the live Account by its standalone-only policy; legacy Accounts without
that policy retain their per-Engager daily bound.
_Avoid_: rally, round, comeback

**Reply admission**:
The Operator's rules a Reply must pass before it ships: first on the post
it answers (author, Blocked account, own post, already Replied, Waking hours,
Debate turn cap), then again with the spacing since the last Reply and the
final text. Only a Reply it admits is sent.
_Avoid_: gate, prefilter, reply filter

**Replied store**:
The record of every post the account has Replied to, keyed on the post's
status ID: one Reply per standalone original, ever for the live Account.
Entries never expire or get evicted. Claims use a process lock and survive
uncertain submissions and restarts. While it is unreadable, no Reply ships.
_Avoid_: replied set, replied cache, dedup file

### Accounts

**Account**:
The X account the bot runs, one per process, chosen at start by
`BOT_ACCOUNT`. Its folder `accounts/<name>/` holds `account.toml`: the
handle and language, the domain its prompts name, the Slots and their angles, the feeds, Evergreen
topics and trusted hosts, the relevance filter, its network and niche:
the accounts the jobs answer, scan, visit or skip, the niche patterns and
the X searches, and the Relations; and next to it the Voice files and the
Relations' prompts. An Account may tighten an engine ceiling or floor,
never lift it, and add Blocked accounts, never remove one.
_Avoid_: profile (the account's page on X), bot, persona

**Engager**:
Someone who replied to or mentioned the account. The follow policy knows
narrower: only the authors the account answered with a Debate turn (and,
until about 2026-12-22, the frozen `replied_back.json`).
_Avoid_: commenter, fan

**Seed account**:
An account the Operator lists as worth following, in the whitelist, or that
the curator promoted to it; the only kind the account follows without a
prior relationship, and never unfollows.
_Avoid_: whitelisted account, tier, discovered account

**Follow-back**:
Following an account that already follows this one.
_Avoid_: reciprocal follow, reciprocity

**Growth pick**:
An account the growth routine chose to follow (2026-12-05): a relevant big AI account, or a big or
verified account that liked or reposted one of our posts. Followed under every follow cap, then its
pinned post is liked and answered once and one other post liked.
_Avoid_: target, lead

**Stranger**:
An account that is neither a Seed account, a growth pick, a follower, nor an Engager; never
followed, whoever asks. The follow policy finds the relation itself; no job
declares it.
_Avoid_: discovered account, feed account

**Follow refusal**:
The named cause of a follow the follow policy stops before the click:
Blocked account (matched as Reply admission and likes match it), too soon
(the follow spacing), cap reached (the daily cap, the following
ceiling or the ratio brake, reached or unreadable), quality rejected (the
quality gate, on the profile or within 30 days), or refused (every other
rule: handle, Stranger, whitelist, anti-churn). Too soon and cap reached concern the
account's follow budget, so a later cycle may follow the same account. A
whitelist or action ledger unreadable before the profile opens is no
refusal: it stops the job, and no account is marked tried.
_Avoid_: policy transient, follow error, skip

**Followed accounts**:
The record of the accounts the account followed, or found already followed,
kept by the follow chokepoint alone; the follow jobs read it to skip them,
whatever the case of the handle once they go through a Follow run. While it
is unreadable, those jobs stop.
_Avoid_: followed list, registry, follow cache

**Follow run**:
One cycle of a follow job, from its candidates to the follow chokepoint:
it skips the Followed accounts and the accounts it already tried, asks
nothing more once the follow budget's cap is reached, and hands each
outcome back to the job, which keeps its own caps. Bedtime or an
unreadable state file ends it; any other error costs one pick, which the
job counts in its per-cycle bound and reports as a failed cycle.
_Avoid_: follow loop, follow batch

**Blocked account**:
An account the Operator bars from any interaction: a token of the engine's
`BLOCKLIST`, or one the Account adds to it.
_Avoid_: banned, blacklisted

**Respected account**:
An account engaged normally but never criticised or named in the account's
own commentary. A Reply to its post may address it by its `@handle`, never
mock it by name.
_Avoid_: protected account, influencer

### Time and people

**Waking hours**:
The period when the account interacts on X, 04:30 to 00:00 Toronto
time, ending at the next midnight. `active_hours.WAKE` and
`active_hours.BEDTIME` hold the two bounds.
_Avoid_: active hours, working day, awake

**Scheduled break**:
An optional pause during Waking hours, shared by all jobs and browser activity.
The Account disables these pauses with `HOURLY_BREAK_MINUTES=0`. If enabled for
another configuration, the clock derives the same plan after a restart; it does
not spend an action quota or create state.

**Overnight**:
00:00 through 04:29:59 Toronto time, when X interactions and publication pause.
Independent video discovery/media work can continue.
_Avoid_: bedtime, asleep, off hours

**Operator**:
The person who owns the account and alone sets its ceiling, voice and
guardrails.
_Avoid_: user, owner, admin

### Sources

**News item**:
A source from a first-party AI lab feed, published within the last 48 hours.
_Avoid_: article, story

**Evergreen topic**:
A curated AI documentation page used for teaching on quiet news days, never
presented as new.
_Avoid_: knowledge doc, knowledge source, curated documentation

### State

**Guarded state file**:
A JSON state file the bot cannot lose without acting more or dropping an
Operator list: a guardrail, a cap counter, a record of what already shipped.
While it is unreadable, the job that needs it refuses and nothing overwrites
it.
_Avoid_: critical file, protected file, strict file

**Disposable state file**:
A JSON state file the bot can lose without acting more: a cache, a report,
a harvested list. Unreadable, it reads as its default and the next write
replaces it.
_Avoid_: cache file, temp file, optional file

**Operator file**:
A file the Operator keeps in the Account folder, versioned: the follow
whitelist, the respect list, the following baseline. The bot reads it and
never writes it; missing or unreadable, the job that needs it stops, and
nothing recreates it. What the bot keeps beside it is a state file.
_Avoid_: config file, Operator state, seed file

## Reply outcome measurements (2026-10-26)

A **Reply receipt** is an exact own status URL captured after SHIPPED; it is not
the parent URL and never an admission claim. A **Reply sample** selects one in
five parent IDs independently of results. Its **1h/24h observations** are bounded
windows (1–3h/24–36h), with actual ages and nullable counters. A **cohort** groups
observations by topic, source, parent freshness, send hour and Reply length;
it describes associations, not causal uplift. The **daily Reply target** is an
advisory range, distinct from a publication cap or a requirement to send.

A **watched discovery** (2026-10-31) is a candidate offered by a feed/search
viewport into a bounded process-local queue. It is never a Reply or repost
claim. **Work priority** orders waiting browser/send transactions: watched work,
other ready Replies, routine work; FIFO within each class. A current browser
transaction finishes before priority takes effect. An idle spacing wait may
yield, then re-read the ledger gap.
