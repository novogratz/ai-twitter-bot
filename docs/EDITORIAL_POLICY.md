# Editorial policy — November 20, 2026

2026-12-16, an even pace after X's account check — X asked Benoit to authenticate again on his phone after a night of Replies 8 seconds apart and likes with no spacing at all (181 actions in the busiest hour). Every like, heart, Reply, repost, quote and follow now waits on one shared clock: `ACTION_GAP_SECONDS` plus a random `ACTION_GAP_JITTER_SECONDS` after the last action (60 and 120 by default, floors 30 and 15; 30 and 30 locally, Benoit's choice, with the daily ceiling still 1,500 Replies). The Reply that follows the like on the same post waits 6 to 20 seconds. No "push hard" lifts this clock. When a Safari tab is on X's own login or account-check page, the bot opens and sends nothing on X until Benoit has answered the check by hand and started it again; it never answers that check. After a start the coach's backlog comes first, three hours at most, then the usual loops run beside him. The coach's outward picks are answered up to 24 hours old. A Reply holding five of the post's words in a row is refused, the coach's lines included, and a coach line of emoji alone or repeating one of our last 50 Replies is liked only. The Daily Banger Factory is paused at Benoit's request ("Please stop doing the post yourself"). Grok Imagine and redothat stay off until he says so, at the earliest 2026-12-23. No DMs.

2026-12-14, Grok Imagine and redothat stay out — After the Daily Banger Factory, Benoit asked to take Grok Imagine and redothat.ai out of the loop for now. The studio and the face-swap job are not scheduled. Replies, the coach and the factory stay. Those two come back only when he asks.

2026-12-14, Daily Banger Factory — The operator asked for the video day to run itself. ChatGPT's existing morning task prepares up to ten attributed AI meme videos, and the bot posts the ones that qualify. This is an explicit exception to the December 4 rule that no video from anyone else is posted, and to the eight combined profile posts a day, and only for this pipeline. A video posts when the day's queue names a permitted person, the caption already credits the creator and says the clip is AI, and the file is 1920×1080 or 1080×1920, about 60 fps, H.264, with AAC when the source has sound. A repair may scale with Lanczos and interpolate to 60 fps when the aspect already fits. It never crops, pads, or draws a watermark. Fewer than ten qualifying videos means fewer posts. Nothing is invented to fill a slot. Posts use the queue's caption and time, from 07:00 to 19:00 Toronto, never after 19:30, and never all at once. They are recorded as `banger`, outside the eight, and capped at ten. An upload that times out is checked on the profile before one retry. A second uncertain upload pauses publishing, and so does an X account warning. `bin/banger.sh pause` and `resume` do not stop Replies. Grok Imagine, redothat and direct messages stay off.

2026-12-14, the coach as far as he goes — Benoit asked to use the Grok coach as much as possible and to talk to him so the reports get better. The coach is read every 5 minutes. One turn sends up to 30 of his ready Replies and 60 likes, the ceilings. A post with a ready Reply is done before the fresh comments, and the likes after those, so a pile of comments we only like no longer fills the turn. He was asked to lead with outward replies and big friends, to list only first-level comments under our posts, and to put replies to our own Replies in Like only at the end. Grok Imagine and redothat stay off. No DMs.

2026-12-14, push hard — Benoit asked for a restart and a harder push. Replies are 8 seconds apart plus up to 4 seconds, the spacing floor. Searches run every 3 minutes and the feeds every 2. The coach sent up to 20 ready Replies a turn (raised to 30 the same morning). The daily ceiling stays 1,500. Past X's page budget a Reply waits. What a Reply says stays. Grok Imagine and redothat stay off. No DMs.

2026-12-14, new conversations, no DMs — Benoit gave the day full autonomy except DMs, and asked for more replies, more followers, and comments on new stuff. Searches now also look for today's model talk (GPT-6.3 Astra, Gemini 4, Nano Banana, Claude Fable, the OpenAI maths proofs, Grok in Tesla, Unitree with Claude or Codex). Every alternative stays on the AI niche. No direct messages. Grok Imagine and redothat stay off.

2026-12-14, followers and likes — Benoit set the goal as lots of followers and likes. Ordinary Replies prefer the Account's big AI authors when several posts are ready, then likes, one author per round. Follow-backs of accounts that already liked or reposted us, and relevant picks, sit at the coded ceilings (20 and 20, 40 follows a day). A Reply never asks for a follow, a like, or a repost. The voice is live on the next draft. The ranking and follow counts load on the next restart. Grok Imagine and redothat stay off.

2026-12-14, cool Replies — Benoit asked to review the messages and make them sound cool. Ordinary Replies and comment answers aim at a short, specific, dry line, warm by being on the person's side. Caption stock and performed feelings ("has me grinning", "took over my scroll", "my kind of", "such a relief", and the earlier caption list) are refused. The coach's line is still sent as written.

2026-12-14, Grok Imagine and redothat off; harder Replies; no caption slop — Benoit asked to take Grok Imagine and redothat generation out of the algo and focus on Replies and the SI coach, then to push hard on Replies and sound like a person. The studio and the face-swap job do not run. Replies are 10 seconds apart plus up to 8 seconds, targets 1,200 to 1,500, ceiling 1,500. A Reply that is a caption glued to the post ("living in my head", "pause the scroll", "such a sweet", and the same stock) is refused; the coach's line is still sent as written. What a Reply may say otherwise stays.

2026-12-13, 16:05, emoji back for emoji — Benoit at 16:00 asked that comments of emoji alone under our posts be
answered with emoji. They are answered with one or two emoji in their mood, after a like; any other comment answer and
every Reply keep words. This reverses the like-only rule of 2026-12-12, 15:50 for those comments, at the Operator's
explicit request.

2026-12-13, 14:50, the lost-person rule at one second — Takes of Trump on the pizza post showed the source's face
or a generic one for 1 to 1.25 s at a time; posted remakes dip 0.5 s at most. `FACESWAP_LIKENESS_LOST_SECONDS`
defaults to 1 (2). A tightening.

2026-12-13, 12:30, a face swap that loses its person for seconds is not posted — A remake of our pizza post lost
Trump in three 3-second parts (a generic face in his place) and still measured a likeness median of 0.48 over his
floor of 0.35. With the likeness check on, a remake whose samples run under the person's floor for
`FACESWAP_LIKENESS_LOST_SECONDS` (2) in a row is not posted. A tightening: over the 26 measures logged since
December 10 it changes one verdict, a remake the review had already rated 4/10.

2026-12-13, 11:00, Replies 20 s apart plus up to 20 s — Benoit at 10:25: "Yeah I want to push harder and do more
reply". The Reply lanes waited out the spacing with drafts ready. Locally `MIN_SECONDS_BETWEEN_REPLIES=20` and
`REPLY_JITTER_SECONDS=20` (30 and 30); the daily ceiling (1,500), X's page budget and every rule on what a Reply says
stay.

2026-12-13, 10:45, the coach's longer lines — Benoit in the lab group at 10:25: "Yeah I want to push harder and do
more reply", "I'm cool following the grok bot advices", answering whether the coach's lines past the ordinary Reply
length may go out (5 of its 41 that morning, up to 37 words and 201 characters). The coach's exact line may hold 40
words and 220 characters on one line (30 and 160 before). Our own drafts keep the ordinary limits; every other rule on
what a Reply says stays.

2026-12-12, 18:55, more Replies, still specific — Benoit in the lab group at 18:53: "Can you push harder and do more
replies on X just be smarter in how you reply". From 18:25 to 18:55 the bot sent 6 ordinary Replies and 8 coach Replies,
one every two minutes: the spacing of 15:50 was the limit, and 748 had gone out by 18:54 against the cap of 900.
Locally `MIN_SECONDS_BETWEEN_REPLIES=45` and `REPLY_JITTER_SECONDS=45` (75 and 75), about 50 an hour,
`MAX_REPLIES_PER_DAY=1200` (900), targets 700 to 1,000 (400 to 600). Every rule of 15:50 on what a Reply says stays:
one concrete thing only that post has, no generic praise, no repeated opening, no emoji alone, emoji-only comments liked.

2026-12-12, 15:50, fewer, specific Replies; an emoji-only comment gets a like — Benoit in the lab group at 15:29 and
15:33, passing on advice after one of our comments was filtered: "Slow the pace — Avoid commenting on many posts in a
short window. Space them out", "Make every reply specific — Reference something concrete from the video/post ...
Generic "love this / fire / banger" style replies get filtered more easily", "Vary the language hard — Different
openings, lengths, and structures", "Prioritize original posts over heavy commenting", then "Also Emoji-only comments
Like them instead" and "Implement all changed then restart bot". This reverses the push for 1,000+ Replies a day.
- Pace: locally `MIN_SECONDS_BETWEEN_REPLIES=75` and `REPLY_JITTER_SECONDS=75` (12 and 10), about 30 an hour,
  `MAX_REPLIES_PER_DAY=900` (1,400), targets 400 to 600 (1,000 to 1,400). Comment answers and the coach keep their place
  first in the queue. (A cap of 600, loaded at 15:55, refused every Reply and comment answer: 685 had gone out that
  day already. The spacing does the slowing; the cap stays above a day at that pace.)
- Specific: every style card names one concrete thing only that post has (`reply_style.SPECIFIC`), and no card asks for
  an emoji any more; an ordinary Reply made only of generic praise, stop words and emoji is refused
  (`reply_selection.generic_refusal`, one rewrite as for any text refusal).
- Openings: a Reply may not start with the first word of one of the last three (`structure_refusal`).
- Emoji alone: no Reply or comment answer, the coach's lines included, is ever only emoji (`reply_style.wordless`); a
  comment under our post that is only emoji is liked and closed in the Replied store, never answered, and the coach's
  emoji-only comments are liked only (`twitter_client.coach_reply`).
- Benoit's "check your account status" (x.com/i/under_the_hood) is his to read while logged in.

2026-12-11, many Replies to one author, still one per post — Benoit: "i want to be able to do more than 1 post
reply per day per account ... what i dont want is you to reply 2 times on same posts or do replies on a thread
unlimited .... but you can absolutely reply to all posts of a big account if you want". The one Reply per author a
day (invited mode, 2026-11-20) no longer applies to ordinary Replies: an author may be answered on each of their
posts. One Reply per post for ever, standalone posts only (never inside a Reply thread), first-level comment answers
with the per-person turn cap, the daily ceiling, spacing and every content rule are unchanged. This supersedes the
"one per author a day" / "one ordinary author/day" lines below.

2026-12-05, clips people get at once; fresher Replies to real accounts — The Operator, on the Sam
Altman "chalkboard" clip: "i never understand anything lol ... we can do up to 4000 characters for the
prompt", "your chinese guy doesnt look like Jensen Huang you need to say Jensen Huang from Nvidia" and
"people should understand the joke or the thing just looking at the grok imagine". `creative_prompt.md`
now asks for a one-sentence premise a 12-year-old gets (a familiar situation, one twist, no metaphors or
abstract visuals) and a timed storyboard of 1,800–3,400 characters; every cast member is named with the
company ("Jensen Huang, CEO of Nvidia"); `_finish_prompt` keeps up to 3,800 characters. The viewer check
judges the premise and the storyboard as a phone watch with the sound off, and refuses a metaphor.
Replies: "ideally reply to posts that are like 30 mins max old ... at least 3 4 likes ... account >2000
followers". Broad discovery ranks the first half hour first, then the first hour, then older; the like
floor is 3; `REPLY_BROAD_MIN_FOLLOWERS` (2000 locally) reads the author's profile once (kept six hours)
before drafting; the watched author and coach picks are exempt.

2026-12-04, more Grok Imagine — The Operator: "i dont see enough grok imagine stuff though ...
increase it", then "10 per day is cool". The studio schedules nine Grok Imagine slots and the daily
dance (`CREATIVE_IMAGINE_PER_DAY=10` locally, within the existing ceiling of 12) and four news takes.
Forty minutes between studio posts and the first-viewer check stay: a slot is an opportunity, never
filler.

2026-11-29, a human pace — The Operator: "i dont want to look too spammy or like a
bot". Ordinary Replies are two to five minutes apart (120 s plus 0–180 s jitter),
200 a day at most including uncertain sends; one Reply in five skips the parent
like (`REPLY_PARENT_LIKE_SHARE = 0.8`). The watched author keeps an 8-second gap
for his two-minute window, at most 20 Replies and 25 reposts a day. A post the
Operator already answered by hand, seen on our Replies tab, joins the permanent
Replied store and is never answered by the bot.

2026-11-25, later the same day — Videos the bot uploads carry no watermark:
neither the source's nor the Account's. A thank-you answers only a first-level
comment under a post of ours that starts its thread; a comment under one of our
Replies, or a reply to our answer, gets nothing. Where the Operator already
answered by hand, the bot does not answer again.

2026-11-25, shares every ninety minutes with the cast — The Operator: "1 repost
every 1h30 all day ... with Elon trump jensen or the other tech ceo". Locally one
share per ninety minutes between 07:00 and 23:20, eleven at most, and only a clip
whose creator text or captions name someone of the video taste
(`VIDEO_SHARE_REQUIRE_CAST`). This replaces the coach's four windows for this
Account. No fitting clip, no share.

2026-11-25, no own uploads — The Operator: "dont post new things except the post
from a X video". Own video uploads stop for this Account (`VIDEO_WITH_REPLIES=0`
locally). Replies, thank-yous, watched-author actions and video shares continue.

2026-11-25, video shares — Besides its own uploads, the Account may post another
account's viral AI video through X's "Post Video" (the clip stays credited to
its author) with a two to four word take and at most one emoji. Windows:
08:00-09:00 (five), 12:00-13:00 (three), 17:00-18:00 (six), around 22:00 (two);
sixteen a day at most, ten minutes apart and from our own videos. Each clip
needs 500 likes on its page, a sampled-frame review, and the video taste rule
(Trump and Elon shown well). One share per post and per media, for ever. No
quota: an empty window posts nothing.

2026-11-25, thanks to commenters and a selective watched author — One short
Reply answers each person who comments directly on one of our posts: once per
comment, once per author a day, never a second turn in the same thread, inside
the daily Reply ceiling and spacing. In the first thirty minutes after a video
post every comment may be answered. This is the only exception to "no
conversation follow-ups"; Debate, replyback and babysitter remain disabled.
For the watched author the bot answers about three posts in ten (relevant
subjects, no politics, no quota), within two minutes of the post when it can,
optionally with a GIF from X's own picker. Answered posts are always liked and
reposted; half of his other posts are liked and reposted. This replaces
"like and repost every new original" (2026-11-21).

2026-11-25, hourly videos, outside X only, no mark but ours — The Operator sets
one video opportunity an hour, 07:00 to 23:00 Toronto (seventeen), replacing the
twenty of the day before; an empty reserve still skips. A video must come from
outside X and have no matching copy found on X: X sources are refused and the
earlier allowance for copies under 50,000 views ends (`x_exclusive`). The
finished video may carry no logo, handle or credit but the Account's watermark
(`clean_watermarks_only`); a clip where one remains is held. Subtitles and scene
text may stay. Besides audience-proven reels, an underdog (at least 5,000 plays
or 200 likes) may publish when the inspector's own judgments reach 75/100.
`trend_cast` (Jensen today) is searched more often and chosen first among
comparable clips. Cast, the Trump/Elon portrayal rule, 1080p60, inspection,
permanent dedup and fifteen-minute spacing are unchanged.

2026-11-24, twenty video windows — The Operator sets twenty daily video
opportunities, every fifty minutes from 07:00 to 22:50 Toronto, replacing the
five of the night before. No posting quota: a window without an eligible clip
skips. Fifteen-minute spacing, audience floors, inspection, novelty and dedup are
unchanged. A persistent creator handle or name in the source frame is removed.
The opening-shot floor for an audience-proven clip is 5/10 (was 6).

2026-11-24, video render — Every video renders at 1080p and 60 fps (`upscale`).
Small persistent corner logos and credits of the source are removed
(`remove_source_logos`); subtitles stay. Our handle watermark and every other
gate are unchanged. During the Operator's absence the agent may restart the bot
through `bin/run.sh` to load a merged fix ("you are the one running the bot").

2026-11-24, short video captions and English-only — A verified short video
caption (at most 45 characters, a cast name, one heart) whose language cannot be
detected passes the final check for the video publisher only. Detected French
and French cues still refuse; Replies and other Originals are unchanged.

2026-11-24, video preparation starvation — No publication rule changes. The
Safari account proof for video read turns waits up to 25 seconds and is reused
for fifteen minutes (sixty seconds before a publication); the shared daily
source request budget is 3,000. Both had left the 07:00 slot without a clip.

2026-11-23, Operator pause at 21:50 Toronto — Stop and keep the bot stopped
until a new explicit start/restart request. This overrides the latest resume
authorization. The worker stopped at 21:50:35; no main process or active
supervisor remained, and `.bot_disabled` is armed. Preserve configuration,
publication history, uncertain submissions, opt-outs and manual decisions.
The day closed at 529 confirmed Replies after the pic-alias, affiliation-badge
and reply-restricted-skip refinements; all merged code loads on the next
explicitly requested start.

2026-11-21, resume at 23:45 after the link-card alias fix — The Operator says
"ok restart go", lifting the 23:43 pause. The normal launcher started the
worker at 23:45:04 Toronto on the merged code, including the trailing
link-card URL extension to the composer copy check. X confirmed a Reply with
an own receipt at 23:50:20:
https://x.com/thesimaximalist/status/2124364826616979478 — no composer
refusals since the resume. All publication, uncertain-send, opt-out and
manual records were preserved. Normal midnight sleep applies; the worker
wakes at 04:30. Later stop/pause requests override this authorization.

2026-11-21, Operator pause at 23:43 Toronto — Stop and keep the bot stopped
until a new explicit start/restart request. This overrides tonight's resume
authorization. The worker stopped at 23:43:04; no main process or active
supervisor remained, and `.bot_disabled` is armed. Preserve configuration,
publication history, uncertain submissions, opt-outs and manual decisions.
After the restart, the evening ran 28 confirmed Replies in 90 minutes with
two residual composer refusal classes; the validated trailing link-card
alias extension to the composer copy check is merged but loads only on the
next explicitly requested start.

2026-11-21, warmer emotional voice and repaired composing throughput — The
Operator reports only 50–100 actual Replies against the 1,400 target, asks for
at least 500 today, more emotion — hearts, blue hearts, a thumbs up — warmer
feminine delivery, Grok responses, and accepts a plain "Love it!!" on an
artistic slopcore post. They request fix, PR, merge, push, release, restart
and monitoring. This explicit restart request lifts the 21:35 pause.

The day's audit found 250 shipped Replies from 655 attempts: 280 drafts died at
the final composing check ("Invitation or exact source changed"), each wasting
its full browser cycle. A live empty-composer reproduction showed X's compact
parent copy appends alias display text the standalone source never renders in
its own text: the quoted-status permalink, usually ellipsis-truncated
("x.com/GiorgioPatrini…"), and a glued pic.x.com token for native media; short
copies expose no Show more control. Exact equality could therefore never pass
on a quote or short media parent, and the two reads also render whitespace
around inline mentions differently. The composing comparison now strips only
those trailing alias tokens and compares the copy with whitespace removed —
every letter, digit and symbol in order; the standalone source behind the
dialog is still strictly exact-matched in the same read, Show more expansion
remains, a bare prefix still refuses, and every composer DOM refusal now logs
a labeled branch reason with the first divergence. Grok `grok-4.7-build-fast` at low effort
remains the Reply route.

Both Voice files put feeling first: hearts ❤️/💙/🩷 lead for affection (blue
suits tech and SI art), one 👍 can carry simple agreement or support, and
"Love it!!" with or without a heart can be a whole reply to artist slopcore.
The heart gap drops to two heartless sends between hearts; hearts extend from
artist reactions to warm share replies; a single thumbs up is allowed on
ordinary lanes and never for watched authors. The artist short-reaction closed
set adds "so good", "so cute", "love it so much" and "love everything about
this". Unbound generic hype ("Beautiful", "Amazing") still refuses; no emoji
quota, rotation or filler follows. All caps, pacing, parent likes, opt-outs,
permanent histories and repetition checks remain unchanged.

Validation also repaired a latent test-clock inconsistency: the suite froze the
Toronto clock at noon while fixtures and buffer TTLs used the real clock, so
afternoon runs falsely refused watch fixtures. Tests keep the real clock in
daytime and clamp only the 23:00–05:00 edge; `x_urls.age` defaults to the
shared Toronto clock, and numpy joins requirements for video fingerprints.
4,003 tests and the dry-run schedule check passed. Restart through the normal
launcher, verify an actual own-X Reply receipt, and monitor the composing
refusal rate.

2026-11-21, Operator pause at 21:35 Toronto — Stop and keep the bot stopped
until a new explicit start/restart request. This overrides the latest resume
authorization. The worker stopped at 21:35:55; no main process or active supervisor
remained, and `.bot_disabled` is armed. Preserve configuration, publication history,
uncertain submissions, opt-outs and manual decisions unchanged.

2026-11-21, like before every Reply and resume priority watched actions — The Operator
requests a confirmed parent like before every Reply, automatic likes/native reposts
for new Elon originals, faster relevant Replies and short natural wording, then
says “go push harder.” This lifts the 08:14 pause and authorizes restart after
validation. Keep the restored broad discovery routine and Grok at low effort.

`REPLY_REQUIRE_PARENT_LIKE=true` requires an observed liked state on the exact
admitted parent before opening its Reply composer. A short-lived source-bound
Reply context authorizes this ordinary like; generic ordinary likes remain off.
Failed, unreadable or uncertain likes refuse the Reply. Do not trust history alone
as proof that the live parent is liked. Preserve exact source and own-receipt checks.

Elon remains the sole watched author. `auto_engage_all_topics=true` and independent
watched reposts authorize likes/native reposts for verified new originals across
topics, inside the existing first-enable boundary and maximum source age. These
actions no longer wait for AI selection or the former three/day, six-hour limits.
The configured watched Reply and repost ceilings are 1,400 each; watched Replies
also consume the overall 1,400/day Reply ceiling. Reposts retain at least sixty
seconds between confirmed or uncertain attempts. Watched Replies use the ordinary
eight-second minimum plus jitter and still require the existing AI/SI, Grok,
slopcore, Starlink or SpaceX topic filter, excluding politics and unclear/weird
content. Only Replies retain the sixty-second source deadline. Prioritize them
as soon as discovered; browser/model availability prevents a delivery guarantee.

Prefer a few words: agreement, a natural reaction, an understandable joke or a
useful concrete question. “Facts” and “Agree” may fit supported statements; they
are optional, source-bound and subject to recent-text repetition checks. Ordinary
Replies have one sentence, at most 24 words/140 characters; watched Replies usually
use one or two words, at most twelve words/ninety characters. Refuse overlong drafts
rather than cutting them. No obscure added references, unsolicited lectures,
invented experience, unseen-media claims or filler to meet the daily target.

Keep five observed parent likes, ordinary one-author/day, permanent original
claims, uncertain-send budgets, opt-outs and normal 04:30–00:00 Toronto hours.
Other follows, likes, reposts, quotes and profile publications remain disabled.
Preserve all runtime/publication/manual records. Validate, use the normal launcher,
and verify an actual own-X Reply receipt plus the preceding confirmed parent like.
Later stop/pause requests override this resume authorization.

Validation: 3,994 tests passed, plus the generated configuration and nonpublishing
schedule checks. Publication/history files matched their pre-change hashes before
launch. The normal launcher started PID 18291 at 08:41:57 Toronto. Independent
watched likes and native reposts were confirmed after launch. The parent at
https://x.com/bobolv235824/status/2124053546828259606 was confirmed liked at
08:50:37, before the Reply click at 08:50:38. X confirmed the short Grok question
“When does the face start drifting?” at 08:50:48, with a permanent confirmed
submission and own receipt: https://x.com/thesimaximalist/status/2124138453269164129.
The worker remains running; all earlier publication/uncertainty records were preserved.

2026-11-21, Operator pause at 08:14 Toronto — Stop and keep the bot stopped
until a new explicit start/restart request. This overrides the latest broad-routine
resume authorization. The worker stopped at 08:14:04; no main process or active
supervisor remained, and `.bot_disabled` is armed. Preserve all configuration,
publication history, uncertain submissions, opt-outs and manual decisions.

2026-11-21, restore the earlier broad Reply routine and resume — The Operator
asks to go ahead, push toward 1,400/day and do what the bot was doing before,
keeping the new style of short reactions or useful questions. This replaces the
For You first experiment and lifts the 07:15 pause. `REPLY_FOR_YOU_FIRST=false`.
Restore the two-minute direct search cycle: sixteen reads split across four major
author Latest queries, two creator Latest queries, six Top and four general Latest,
with the earlier eighty-Reply cycle budget. Both Home feeds return to the combined
eight-minute cycle, up to 160 posts/twenty scrolls and eighty generation attempts
per feed. The one-confirmed-Reply-per-feed-turn restriction is off. Unused sources
keep the earlier thirty-minute local TTL; the ordinary maximum source age returns
to twenty-four hours. General Latest searches retain their existing one-hour limit.

Keep Grok `grok-4.7-build-fast` at low effort and the latest plain conversational
Voice: short agreement, reaction, understandable joke or a relevant concrete
question chosen from the full post. No forced questions, recycled filler or return
to elaborate punchlines and unsolicited lessons. The 1,400/day target and ceiling
include uncertain sends; actual output still depends on eligible sources. Keep
eight seconds plus 0–4 jitter, existing hours, five observed parent likes, one
ordinary author/day, permanent original claims, opt-outs and source/receipt checks.
Preserve all runtime/publication/manual records and the selected watched limits.
Validate, start through the normal launcher and confirm an actual own-X Reply.
Later pause/stop requests override this resume authorization.

Validated with 700 relevant tests and the configuration/schedule preview. The normal
launcher started the restored worker at 07:56:35 Toronto, and X confirmed a new Grok
Reply at 08:04:17: https://x.com/thesimaximalist/status/2124126748224913554.
The worker remains running; earlier confirmed and uncertain records were preserved.

2026-11-21, For You first and first-hour Replies while paused — The Operator
wants most discovery on For You, focused on hot, new posts instead of old ones.
`REPLY_FOR_YOU_FIRST=true` keeps broad discovery but makes a verified For You scan
the primary turn, every minute after restart: at most twenty posts/two scrolls
and three generation attempts, with one confirmed Reply before refreshing the feed.
The Operator clarifies that fast responses are the goal. End the scan after the
first viewport containing an eligible first-half-hour parent, then read its full
source and draft/send before preparing another source. Give that source read Reply
priority over background discovery; active browser transactions still finish and
watched deadlines retain priority. Following is read only every twentieth completed
For You cycle, after its Reply turn. Secondary search waits thirty minutes after startup, then runs two
rotating Latest queries every thirty minutes, with at most three confirmed Replies.
No routine Top or major-author search sweep precedes For You. Watched jobs and the
separate ten-minute opt-out read retain their existing scopes and checks.

Ordinary sources must be at most sixty minutes old; a tighter configured limit
wins. Verify age from the exact status ID before generation and immediately before
submission, including prepared/alternate paths. Unknown/future dates refuse; a
queued draft crossing the deadline is not sent. Prefer sources in their first
thirty minutes, then observed likes per minute, views per minute for ties and age;
these snapshot ratios are ranking signals, not measured growth. Author diversity
stays within freshness tiers. Old total views or designated authors cannot displace
fresh work in the buffers. Keep at least five observed parent likes, ten-minute
source-buffer TTL without extension on rediscovery, exact-source/media/receipt and
all opt-out, language, repetition, author/day and permanent-original checks.

Keep Grok, the plain short-reaction Voice, existing hours and the 1,400/day advisory
target/ceiling unchanged. Preserve publication, uncertain-send and manual records.
The 07:15 pause remains binding: implement and validate only; do not restart or
publish without a new explicit start/restart request.

Validated with 3,905 passing tests, the generated configuration reference and a
nonpublishing schedule preview. A read-only For You sample found sixteen posts,
three under an hour, and no fresh AI originals meeting the observed-like floor;
it generated and published nothing. Bot remains stopped with `.bot_disabled` armed.

2026-11-21, Operator pause at 07:15 Toronto — Stop the bot and keep it stopped
until a new explicit start/restart request. This supersedes earlier restart
instructions. The worker stopped at 07:15:05; no main process or active supervisor
remained, and `.bot_disabled` is armed. Preserve configuration, publication history,
uncertain submissions, opt-outs and manual decisions unchanged.

2026-11-21, resume the Grok reply worker — The Operator explicitly requests
restart and automatic replying after reviewing the plain-response Grok previews.
This lifts the prior pause. Start through the normal launcher with Grok
`grok-4.7-build-fast`, low effort, the revised conversational Voice and the existing
1,400/day advisory target/ceiling. Preserve all publication, uncertainty, opt-out
and manual-review records. Confirm the running process and an actual own-X Reply
receipt. Later stop/pause requests still override this authorization.

The restart exposed a composer rendering mismatch: X replaces native media links
with `pic.x.com` text in the compact parent. Verify the unchanged exact standalone
source, then permit the sole author-verified copy's Show more control to expand.
Require the complete original text again afterward; never accept a prefix or infer
link equivalence. An empty-composer live reproduction confirmed exact text restored
without submitting. Preserve all publication and uncertain-send history.

Validation: 620 browser, Reply-target, curated-source and budget tests passed.
The worker confirmed a Grok Reply at 06:49:01 Toronto:
https://x.com/thesimaximalist/status/2124107805263094125 — "Coding is the one I'd grab."
The normal launcher resumed at 06:49:54 after diagnosis, with history intact.
Compact link cards with no expansion or exact destination proof still refuse;
no URL stripping or guessed link equivalence is permitted.

2026-11-21, plain reactions and understandable humor while paused — The Operator
rejects an elaborate latency quip, an unsolicited editor-workflow counterargument
and a P-vs-NP joke. They want ordinary conversation: simple agreement about slowness,
a playful tool preference and an obvious joke that follows the author's irony.
They explicitly approve the concrete question asking which problems separated two
models. Keep that curiosity; do not ban questions or make them mandatory endings.

Both Voice files, the broad/direct/structured drafting prompts, shared delivery and
Relation now prefer a few words or one short line. Read the whole post, including
an ironic ending; a source-lane label is only a hint. A rhetorical question inside
a rant is not a help request. A real help request can still receive the explanation
it needs. Remove the universal demand for a novel insight, detail recap or technical
counterexample. No polished punchlines, obscure new references, elaborate metaphors,
unsolicited debates, fake typos, fabricated experience or concealed bot identity.
Plain agreement, fitting warmth, subjective taste and concrete questions are valid.

The scoped ordinary short-reaction exception permits fresh source-bound artist
warmth and resource thanks. Compact playful comparisons require a short named
subject present in the original source and closed English wording/emoticon form;
no global brand-as-English or generic-hype exemption. English/SI, exact-source,
opt-out, recent confirmed/pending repetition, heart spacing and publication checks
remain. Keep the 1,400/day advisory target/ceiling and existing schedule unchanged.

Validate with local tests and isolated model drafts of the supplied examples plus
new cases. Do not publish previews or change publication history. The Operator's
pause remains in force: keep the bot stopped and do not restart until asked.

The Operator subsequently connects Grok and asks to retry. Reply drafting is
configured with `REPLY_LLM_PROVIDER=grok`, both Reply models
`grok-4.7-build-fast`, and `GROK_REASONING_EFFORT=low`. The signed-in Grok CLI
runs one draft-only turn in an isolated temporary directory, with tools, web,
subagents, memory, workflows and coding skill bundles disabled. Accept only a
completed result for the requested model; errors, partial output and unexpected
tool/context activity yield no draft. Fallback remains disabled. Ordinary text
and watched structured selection both use this route. The pause is still binding.

Short-English validation treats a closed set of ASCII faces as punctuation, not
language evidence; natural slow-day/slow-answer phrases retain known-word, length
and French/mixed checks. Faces also cannot hide generic text or pad minimum length.
A per-call drafting deadline now handles routes with no separate timeout value;
the smaller limit wins when both exist. No publication or history changes.

2026-11-21, restore the live automatic worker and 1,400/day — The Operator
reports no Replies, sets a 1,400/day target and explicitly authorizes the agent
to restart the bot. The last launch (November 20 at 23:34:50 Toronto) still loaded
manual ordinary mode, 200/day and 180-second spacing; later disk edits never
reached that process. It was no longer running when diagnosed.

Set the Account and local daily target/ceiling to 1,400 including uncertain sends;
keep ordinary manual/review flags off and the automatic direct/search and Home-feed
jobs on. Keep eight seconds plus 0–4 seconds jitter, exact-source/receipt checks,
five parent likes, one ordinary author/day, permanent original history, opt-outs,
selected watched limits and existing hours. No filler or guaranteed daily delivery.
Preserve all state, pending claims and manual decisions. Validate, restart through
the normal launcher, confirm the loaded automatic schedule and verify an actual
own-X Reply receipt. This explicit restart instruction supersedes manual-only
restart directions below. The startup pacing message must describe loaded settings.

The first restarted feed worker produced a real Reply receipt at 05:01:38 Toronto:
https://x.com/thesimaximalist/status/2124080782264226190. Another draft exposed a
short-English false refusal: "Family tech support now includes verifying reality."
Add only family/tech/includes/verifying/reality to the existing closed short-Reply
vocabulary and verifying as an English cue. Keep its 80-character bound, complete
vocabulary check, Reply-only scope, French/mixed refusals and all content/repetition
rules. Validate that exact final-admission case, then restart with the fix while
preserving the newly confirmed publication and all earlier records.

2026-11-20, restore automatic Replies at 1,500/day — The Operator explicitly
requests going back to 1,500 replies/day and actual automatic replies before a
manual restart. `REPLY_MANUAL_ORDINARY=0`, `REPLY_MANUAL_DISCOVERY=0` and
`REPLY_REVIEW_ONLY=0` restore the broad direct/search and combined Home-feed
Reply workers. `MAX_REPLIES_PER_DAY=1500` and both advisory targets are 1500.
The broad-mode hard ceiling is 1,500, counting confirmed and uncertain sends;
the normal minimum is eight seconds plus 0–4 seconds jitter. Targets are advisory,
not a filler quota or a guarantee of delivery. Smaller configured limits still hold.

Clear the temporary workload boost start date: there is no later return to 200,
80 or 70. The optional manual inbox, its decisions and thread drafts remain
separate and never become an automatic outbox. One Reply per exact standalone
original permanently, one ordinary author/day, five observed parent likes,
full source/recipient/media checks, opt-outs, English/SI, content and repetition
rules, uncertainty claims and exact own-post receipts remain. Keep the latest
specific ordinary writing style and the selected watched one- or two-word path;
watched Reply/repost ceilings remain three each/day, six hours apart.

Tonight's fixed `SKIP_SLEEP_NIGHT_DATE=2026-11-20` exception remains: skip the
November 21 00:00–04:30 Toronto sleep window, then normal midnight sleep resumes
November 22. No permanent all-day mode or history reset. Validate and report ready
for the Operator's manual restart; do not start or restart the bot here.

2026-11-20, temporary 200-message plan and one awake night — For four Toronto
calendar days, November 20–23 inclusive, the advisory plan and planning ceiling
are 200 messages/day. The plan returns to a 70 target, 60–80 range and 80 ceiling
on November 24 without a restart. The fixed start date never advances on restart.
Ordinary replies remain manual-review drafts; selected watched replies remain the
automatic exception. Reserve the watched allowance inside the day's draft planning
capacity: at most 197 ordinary drafts plus the three watched Reply slots during
the boost (77 plus three afterward), reduced by other known automatic submissions.
Four draft sessions allow up to 50 attempts/selections during the boost, then 20.
Quality, genuine follow-up context and uncertainty/history checks still apply;
200 is a target, not a guarantee or permission to publish filler.

`SKIP_SLEEP_NIGHT_DATE=2026-11-20` skips only the November 21 00:00–04:30 Toronto
sleep window. Normal midnight sleep resumes November 22 at 00:00, with the usual
04:30 wake. Stop requests still win; no permanent all-day or 72-hour override.
The Operator will restart manually after validation. Do not start the bot.

2026-11-20, fast selective watched reactions and a 70-reply routine — The combined
setup keeps Elon as the automatic exception and prepares ordinary replies for the
Operator's review and manual posting. `REPLY_MANUAL_ORDINARY=1` blocks ordinary
Reply submissions at shared admission, including alternate jobs;
`REPLY_MANUAL_DISCOVERY=1` schedules read-only discovery and drafts at 05:00, 10:00,
15:00 and 20:00 Toronto. `REPLY_REVIEW_ONLY=0` allows the scoped watched actions.
The Operator retains manual restart. Prepare and validate; do not start the bot.

Elon's selected standalone originals may cover AI/SI, slopcore, Grok/Grokbot,
Starlink and SpaceX. Account-owned watched topics do not inherit ordinary gaming
or film discovery. Politics, inflammatory/sexual material, unsupported bizarre
claims and unclear context refuse. Likes, native reposts and Replies share one
exact-source selection. A single shared model call produces the review and a
one- or two-word Reply, at most 40 characters. FACTS is eligible only when supported
and fresh, never a stock response to every post. Its short English exception is
source-bound; other authors cannot borrow it. All repetition checks remain.

Watch discovery polls every five seconds; selection, action and Reply workers
check every two seconds. The first-minute deadline is measured from the original
status timestamp, not discovery. Late work is discarded, including at submission.
A scoped model deadline and priority browser turns reduce delay; active transactions,
model latency, unavailable context and X can still prevent a timely response.
The existing three Replies/day and three reposts/day, six-hour spacing per action,
five observed parent likes, overall uncertainty accounting and active hours remain.
No promise of views, growth or delivery within a minute is made.

Ordinary work aims for 70 external replies, with an advisory 60–80 range and no
minimum. At most 80 selected manual drafts/day including dismissals, at most 20
attempts/selections per scheduled session; the automatic Reply ceiling is also 80.
The illustrative 45 new/25 follow-up split is not a quota. Prefer people outside the
recent circle and include both smaller and prominent authors. Topics now include
AI/SI video, music and filmmaking; builders/technology; gaming, film and internet
comedy. Ordinary drafts usually use one to three concise sentences, up to 278
characters. Each needs a specific supported contribution, not interchangeable praise,
caption recaps, unsolicited homework or a compulsory question. Actual media evidence
or relevant linked-source text is required when the point depends on it; otherwise
skip. No invented experience, technical fact, relationship or human identity.

Manual follow-up drafts require a genuine incoming response, the external thread
root and our prior reply with supplied context. Those snapshots and manually reported
own-post URLs stay explicitly unverified; they never authorize automatic thread
replies, publication ledger rows or confirmed receipts. Four sessions organize work;
they do not claim ranking or restriction benefits. A fourteen-day report separates
optional operator-reported responses, interactions, views, attributable visits/follows
and time from captured confirmed receipts. Keep all publication, uncertain-send,
opt-out and manual decision history intact. Other X writes remain disabled.

2026-11-20, intent before technical expertise — After an unsolicited evaluation
lesson on a shared learning roadmap, the Operator asks for natural appreciation
instead. In broad mode, actual questions/help requests may get one concise technical
answer. Shared roadmaps, tutorials, resources and announcements get a brief reaction
or thanks: usually 2–6 words, at most eight words/60 characters. No unsolicited
correction, tip, warning or manufactured technical takeaway. Artist reactions keep
their existing short warmth and occasional heart. Source intent is recomputed from
the full post; a caller's technical label cannot override it. A scoped short-reaction
exception permits ordinary thanks without globally allowing generic technical
answers. Common unsolicited imperative advice refuses on shares, and recent-text
repetition checks still apply. All caps, likes, histories, receipts and restart
controls remain unchanged. The posted roadmap Reply stays in permanent history;
no automatic deletion, correction or second contact is authorized by this change.


2026-11-20, restored broad discovery with short Replies — The Operator replaces the
silent curated worker with the earlier rotating major-author, artist, Top/Latest
and combined Home/Following discovery. `REPLY_BROAD_DISCOVERY=1` retains curated
write restrictions and the exact-source/own-receipt transport. The advisory target
is 250–300; the hard ceiling is 300 Replies per Toronto day including uncertain
submissions. Never generate filler to reach it. At least five observed exact-parent
likes are required before generation and again at submission; zero, lower and
unreadable counts refuse. Prefer configured larger accounts without a mandatory
5,000-follower profile lookup. One Reply per ordinary author/day and permanent
one-Reply-per-original history remain. Three-minute minimum plus 0–60 seconds jitter;
normal 04:30–00:00 Toronto hours remain.

Artist discovery includes slopcore and the existing creator pool, with up to 24-hour
creator originals. Replies are usually a few affectionate words or an occasional
single heart, at most 12 words/90 characters. Technical Replies make one sharp
point in one sentence, at most 24 words/140 characters. Simple appreciation does
not require an eight-point video review, but no unseen visual/audio details or
fabricated human experience are allowed. A source-bound closed set of brief artist
reactions may pass the minimum-length/language gate; technical posts cannot borrow
that exception. Hearts require five intervening Replies without hearts; existing
confirmed and uncertain-text repetition checks remain. No forced rotation.

The live silence exposed truncated search cards: every restricted pipeline reads
the full exact original before drafting and rechecks its niche, opt-outs, history,
likes and freshness. Prepared text cannot silently switch evidence. X also truncates
the parent in its Reply composer. Only that verified parent's Show more control
may be expanded, followed by a full exact source/recipient check; a matching prefix
alone never authorizes sending. Missing or changed sources still refuse.

Scoped watched-author likes, at most three selective AI reposts/day and three AI
Replies/day inside the total retain their existing six-hour spacing and claims.
Other writes remain off. A separate ten-minute mentions read honors objections even
when Reply capacity is exhausted. Keep runtime state and publication memory intact.
Implementation and validation prepare the next manual restart; do not start the bot.


2026-11-20, paused pivot to short slopcore artist Replies — The Operator requests
implementation and validation, then a readiness report for manual restart. Keep the
bot stopped and automatic restart disabled until an explicit start/restart request.
This supersedes request-only discovery, 250/day, the long specialist style and the
previous withdrawal of all Elon actions. Preserve all publication/uncertain history.

`REPLY_CURATED_MODE` selects strong AI artist videos and occasional sharp technical
AI/LLM/video-tool posts. A public question is optional. Start with at least 5,000
observed followers, bound to the exact author's profile and cached for at most six
hours, and twenty exact-parent likes. Unknown/expired counts refuse. Likes are
checked before generation and again at the final browser source. No manual VIP
label substitutes for follower evidence. Prefer stronger observed posts among
eligible sources. Claudia, Astra Blue, Tetsuo and Kaia Venta are taste/search
references; an ambiguous name never authorizes a guessed handle or identity.

Two artist search turns per technical turn, with a mentions/opt-out read every fifth
turn, run every three minutes. Public turns read Top and Latest with at most forty
results/eight scrolls per tab. Keep sources at most thirty minutes, bounded by 400,
without extending expiry on rediscovery; exact source age cannot exceed 24 hours.
At most six author preparations, two visual reviews, three Reply generations and
one confirmed Reply per cycle. Queue preference uses recent submitted lanes to
bring technical posts into the artist-led mix; no forced alternation or filler.

Artist reactions need an exact source/native-media-bound visual review: six to
sixteen timestamped samples across an artist video up to 300 seconds, within the existing
25-second browser sampling turn and shared model/read budgets. Require artist
contribution, AI context, style fit, safety and quality >=8/10; likes never supply
quality. Missing necessary audio or incomplete samples refuse. Use observed visual
moments only; no full-playback, unheard-audio, fabricated technique or personal claims.
Final composition checks the same media identity and unchanged exact source.

Replies are a few words or one sentence: at most 140 characters/24 words overall,
and 90 characters/12 words for artist reactions. Reject overlong drafts rather than
cutting a thought. Hearts are optional for reviewed artist reactions only, at most
one, with two intervening Replies without hearts. Confirmed writing memory and
uncertain submissions both constrain repetition. Keep the fictional warm voice,
without pretending to be human, fake typos, invented experience or closeness.

The hard ceiling is 100 Replies per Toronto day, including unresolved submissions;
there is no daily minimum. Keep ten minutes plus 0–4 seconds jitter. Ordinary authors
receive at most one/day; permanent one-Reply-per-standalone-original history remains.
Elon is the only configured watched author: independently like eligible new originals
across topics, but allow at most three AI-related Replies/day within the hundred,
six hours apart. Native reposts have a separate three/day ceiling and six-hour gap,
including uncertain claims, and require a source-bound selective AI relevance/value
review. The fast like dispatcher cannot blanket-repost. Exact-author exceptions
are enforced at the shared write gates; follows, other likes/reposts, quotes, news,
self-reposts and original/video publishing stay disabled. Hours remain 04:30–00:00
Toronto. Opt-outs, content/language/source checks, stop requests, exact own Reply
receipts and permanent/uncertain claims remain binding. No volume or growth promise.

2026-11-20, repair search starvation after the live restart — The bot ran from
06:21 without a publication: its shallow searches typically returned five to nine
sources and early model candidates were unrelated or promotional. One query was
polluted by LLM law-degree assignment ads. The Operator again reports no activity.
Public discovery now reads Latest and recent Top for each rotating request query,
at most forty results and eight overlapping scrolls per tab. Every fourth turn
remains the single twenty-result, one-scroll mentions/opt-out check. A coarse
`since:` date bounds Top discovery; exact source age still cannot exceed 24 hours.
Queries exclude quoted cards and the observed assignment/WhatsApp advertisements.

Keep admitted but unused sources in a separate instance of the existing disposable
candidate buffer, capped by its configured count and thirty-minute local TTL.
Rediscovery cannot extend expiry. The buffer stores sources, never drafts or Reply
claims, and reuses the shared pipeline and final source verification. Confirmed,
declined and definitively refused work leaves the queue. Three generations and one
confirmed Reply per cycle, the 250/day ceiling, one author/day and four-minute pacing
remain. Accept ordinary request forms such as "I need help", "How are people... ?"
and a standalone "Thoughts?" about a described creative work. Rhetorical promotion,
missing evidence, opt-outs and all other source/content/history checks still refuse.

The live model also declined an open model-evaluation discussion after its author
shared an approach. Clarify the drafting rule: a genuine public technical question
is eligible without the words "help me", and a partial view from the author does
not disqualify a distinct useful contribution. Practical questions about using or
learning SI tools may receive grounded guidance. Keep rejecting advertising headlines,
rhetorical promotion, recaps, filler, invented personal experience and missing evidence.
This clarifies generation; source admission, publishing caps and pacing do not loosen.

The first live generated reply then exposed a final-check bug: X changes the URL
to `/compose/post` when its Reply dialog opens. The pre-submit source read rejected
that expected transition. In the final composing-only check, permit `/compose/post`
or `/compose/tweet` only with one editor, one exact parent copy with the correct
URL-derived author, and the unchanged standalone source behind the dialog. Initial
reads/clicks still require the exact status route. Missing/changed sources, wrong
recipients, ambiguous composers and unrelated routes refuse. An empty-composer live
reproduction verifies the fix without submitting a diagnostic reply.

In this requested-Reply mode, a successful submit keystroke no longer confirms a
publication. Read the exact recent own-status receipt up to three times before
recording success. Missing/failed receipt reads leave the submission pending and
permanently claimed; they consume the budget and never trigger an automatic resend.
Reuse the verified URL for feedback bookkeeping and log it for the Operator.

Validate before applying the repair to the running bot through the normal restart
workflow, under the Operator's earlier explicit restart instruction. Verify an actual
own-X receipt, not only searches, tests or a local draft. Preserve publication and
uncertain-send history. No likes, reposts, follows or profile posts are enabled.

2026-11-20, repair public-request discovery — The live run searched only for the
Account's handle and returned nineteen nested replies, with no eligible requests.
That restriction missed the Operator's requested public technical questions. Enable
`REPLY_PUBLIC_REQUESTS=true`: fresh standalone posts may ask their public audience
or this Account for technical help or creative feedback. A mention is optional.
A topic, ordinary announcement, quoted request, tutorial answering its own headline,
rhetorical promotion or question addressed to another person is insufficient.
The exact outer source is checked again before sending; no-bot/no-contact requests
remain binding. Public requests remain subject to niche, language, content, source,
permanent original-history, one-author/day, daily budget and uncertainty checks.

Use the Account's `searches.help_requests` pool: three rotating public searches,
then one mentions/opt-out turn, with a single bounded Latest read every three minutes.
Keep twenty results, three generation attempts and one confirmed Reply per cycle,
the advisory 250/day target and hard cap, and four minutes plus jitter between sends.
Record discovery rejection reasons, generation attempts, admission refusals and
confirmed outcomes separately. A search result or local draft is not publication proof.
No likes, reposts, follows, profile posts or API discovery are enabled. Preserve state.
Validate with local tests and actual read-only discovery; report ready for the Operator's
manual restart. The bot was observed stopped at 06:04:58 Toronto during diagnosis.

2026-11-20, sharp natural replies, creative variety and a 250/day target — The
Operator wants technically sharp, valuable SI answers, natural conversation and
occasional short heart reactions to SI slopcore/video ideas, with new followers
as the desired outcome. Choose the response from the source's intent in the same
model call: one useful technical distinction, mechanism or check; a concise insight;
or brief creative appreciation/humor. No fixed alternation, forced joke, canned
opener, generic tips list, filler or follow requests. Warmth does not authorize fake
human biography, invented experience, artificial typos or concealed bot identity.
The Operator's preference for earlier sharp comments is not measured growth evidence.

Invited mode now accepts explicit requests for technical help OR creative feedback
addressed to this Account, including clear "thoughts on" requests. A public video,
quoted mention, tag/credit or general question still supplies no invitation. The
Reply route has text, not inspected footage/audio: appreciate a described idea or
effort, never invent visual details or judge unseen video quality. SKIP when viewing
is necessary. Existing source, English/SI, niche, opt-out, standalone-parent and
permanent history checks remain, with at most one Reply per author/day.

The requested 250/day is advisory, with `MAX_REPLIES_PER_DAY=250` and both advisory
targets set to 250. Invited mode has its own 250 hard ceiling, including unresolved
submissions. Keep at least four minutes plus 0–4 seconds jitter. One bounded Latest
mention search runs every three minutes, at most twenty results, three generations
and one confirmed Reply per cycle. Draft preparation may begin within three minutes
of a spacing boundary; the shared publisher still waits and rechecks every guard.
This replaces the earlier 50–100 target and ten-minute timing. Lack of eligible
requests or good answers may produce fewer Replies, including zero. No filler,
unsolicited outreach, API discovery, parent likes, other likes, reposts, follows or
profile publications are enabled. Hours remain 04:30–00:00 Toronto, no all-day mode.

Prepare and validate, show illustrative draft examples without publishing them, and
report when ready for the Operator's restart. Do not reset runtime/uncertainty history.
The running process keeps its loaded limits until restart. Neither follower gains,
engagement, report avoidance nor a minimum publication count is guaranteed.

2026-11-20, 50–100 invited Replies target — The Operator raises the desired daily
Reply range to 50–100. Set `REPLY_DAILY_TARGET_MIN=50`, `REPLY_DAILY_TARGET_MAX=100`
and `MAX_REPLIES_PER_DAY=100`; invited mode itself cannot exceed 100/day, including
unresolved submissions. This supersedes the earlier twenty-Reply ceiling. Targets
are advisory: fewer than fifty, including zero, may publish when eligible requests
or supported answers are unavailable. Never fill the target with unsolicited Replies.

Keep one Reply per author/day, permanent one-Reply-per-original history, direct
technical-help invitations, opt-outs, exact-source checks, English/SI and content
gates. Keep the ten-minute mention search, twenty results, three generation attempts
and one confirmed Reply per cycle. The new minimum spacing is ten minutes plus
0–4 seconds jitter, including uncertain sends. A draft may prepare in the final
two minutes of an existing spacing hold; the shared send pipeline waits out that
hold and rechecks all admission and source rules before publishing. No new discovery
route, API, parent likes, other likes, reposts, follows or profile posts is enabled.
Hours remain 04:30–00:00 Toronto, with `REPLY_ALL_DAY=false`.

The Operator says they will start the bot themselves. Prepare and validate this
change for that restart; the already-running process retains its loaded configuration
until restarted. Preserve all runtime history and uncertainty records unchanged.

2026-11-20, automatic invited technical help — The Operator replaces mandatory
manual review with automatic replies and explicitly requests restart after validation.
The selected bounded mode is `REPLY_INVITED_ONLY=true`, `REPLY_REVIEW_ONLY=false`:
answer an explicit technical-help request addressed to this Account in the author's
own standalone post. A public topic/question, quoted mention or rhetorical promotion
is not an invitation. Use one Latest mention search every ten minutes, at most twenty
results and three generation attempts, with at most one confirmed Reply per cycle.
No API discovery is added. Other feed/search, watched and engagement jobs are omitted.

At most twenty Replies per Toronto day, including unresolved submissions, and one
per author/day. No minimum or advisory volume target. Keep at least fifteen minutes
plus 0–4 seconds jitter, with `REPLY_ALL_DAY=false` and the existing 04:30–00:00
Toronto hours. No parent likes, other likes, reposts, follows or profile publications
in this mode. Elon remains excluded; the watched list stays empty. Alternate shared
write paths and native video publication enforce the same mode restrictions.

Verify the exact outer source text and invitation again before the Reply click and
immediately before submission. Never take consent from quoted cards. Requests expire
after 24 hours. Existing standalone, niche, source/content, English/SI, permanent
one-Reply-per-original, text-repetition and recorded opt-out checks remain. Observed
addressed no-contact requests persist even when the source is a nested reply. Skip
answers requiring missing evidence or unverified current facts; keep warmth without
stock praise, forced flirting, fake typos, fabricated experience or unseen-media claims.

Preserve all runtime state, publication/uncertainty history and earlier manual decisions.
The optional local inbox is not an automatic outbox. Validate the suite and dry-run,
restart through the normal launcher, and report actual process/log evidence. A search
or running process is not a publication receipt; no volume or report reduction is promised.

November 20 current policy: manual Reply review only. Prefer actual AI/SI questions
and requests for technical help with enough context to answer. Up to twenty selected
drafts per Toronto day, including later dismissals; zero is acceptable. Select at
most one draft per author per day, preserve history and honor durable opt-outs.
All live X jobs and writes are disabled, including parent likes, Elon priority
activity, reposts and original/video publishing. No automated website discovery
or new X API connection. Operator-supplied sources must be standalone and at most
24 hours old. The operator checks the live source, edits and posts manually.
Warmth, optional hearts and humor remain; filler, rhetorical promotion, forced
flirting, fake typos, fake experience and unseen-media judgments do not qualify.
An unverified manual-post report is neither a receipt nor a publication ledger row.
Earlier policies below describe the retained inactive automation baseline.

2026-11-19, full November 16-era rollback and 1,400 Replies all day — The
Operator explicitly rejects the partial Reply restoration, requests the complete
code from three days ago, and authorizes starting it again. There is no November
16 commit: restore the last saved revision, November 14 `b7bc4199`, including its
Account, Voice, discovery, generation, admission, video schedule and news-off
behavior. Later follower/parent-like floors, thirty-minute final source cutoff
and independent value-review pipeline no longer apply; the restored content,
language, niche, opt-out, standalone-parent and permanent history checks do.

The explicit new settings are a 1,400 Reply advisory target and hard ceiling per
Toronto day, counting unresolved submissions, and `REPLY_ALL_DAY=true`. Reply
workers and their required parent likes may run through the night; other jobs
retain the restored hours. Keep at least eight seconds plus 0–4 seconds jitter.
Stop requests override every context. The target is not a guarantee or a filler
requirement. Retain the warm conversational/specialist Voice without fabricated
human experience or unseen-media claims.

Never roll back runtime state, operator records or publication memory. Retain the
Reply submission journal and video database version-three compatibility so the
restored code reads current permanent/uncertain claims without reset or downgrade.
Own original-text history must not be truncated. Back up the complete prior code,
local settings and state before restoration; remove newer-only runtime modules
and local settings. Validate, start through the normal launcher, and check an
actual Reply receipt rather than treating search activity as publication proof.

## December 5 operator amendment — face swaps

The Operator authorizes face-swap remakes of viral clips (X, TikTok, Instagram) on their own tool,
redothat.ai, with Elon Musk, Donald Trump, Jensen Huang or Dario Amodei only, then posting them with
the original's caption plus the person's name: 5 to 10 a day (`FACESWAP_PER_DAY`, ceiling 10). This
narrows the December 4 "no videos from anyone else" rule for face swaps only. Each remake is reviewed
on sampled frames before posting (one stable face, flattering, no sexual, violent, tragic, election or
fake-news content); a refused remake is never posted. Studio spacing, the studio daily ceiling, one
post per source for ever and the uncertain-send hold apply. See AGENTS.md (2026-12-05).

## December 4 operator amendment — studio, Grok Imagine, coach, 1,000+ Replies

This supersedes the video and share policies below for this Account. No video from anyone else is
posted: own uploads from other platforms (`VIDEO_ENABLED`) and X Post Video shares
(`VIDEO_SHARE_ENABLED`) are off. Own posts are the studio's: Grok Imagine clips made in the signed-in
Safari session and posted through Grok's own Post to X (five slots, the daily White House dance and up
to three coach ideas, nine at most), four AI news takes quoting a fresh popular AI post, and a Grok
Imagine response quoting each new original of the watched author (eight at most). Studio posts keep
40 minutes apart (a watched response ten), 22 a day at most, one post per source for ever; an
uncertain send keeps its claim and is never resent. A slot is an opportunity, never a quota.
People are shown flattering, heroic or affectionately funny, never humiliated, sexualized, hurt or
in a realistic fake of a real event; Elon and Trump always look great; no elections, wars, religion,
tragedies or the other excluded topics. Every prompt asks for 1080p, 60 fps, super smooth framerate.

Replies: 1,400 a day at most (target 1,000–1,400), 25 seconds plus 0–35 seconds between them, varied
style cards, short and casual (two short sentences, 30 words and 160 characters at most, analyst and
press-release shapes refused), recent openings, endings and emoji avoided, and one rewrite before a
draft is dropped. The coach's lines are an angle for our own draft, never pasted. The watched author's new originals are all liked and
reposted at once (60 reposts a day at most). The Operator's coach (a Grok bot in X chat) is followed:
its picked posts are answered with its line through every Reply check, except that a pick lifts the
AI-topic requirement and the like floor for that exact post. One Reply per comment thread: a reply to
one of our Replies is liked, never answered.

## November 24 operator amendment — five daily videos, short captions

One video at 07:00, 09:00, 12:00, 17:00 and 21:00 Toronto, every day; an empty
window still stays empty. Captions are short: a cast name, a few words and one
closing heart, at most 45 characters ("Jensen VS Dario ❤️"). Replies continue
beside the videos. This supersedes the thirteen 90-minute windows and the
"ANOTHER BANGER" caption line.

Sleep runs from 23:30 to 04:30 Toronto, replacing the midnight bedtime. A
`SKIP_SLEEP_NIGHT_DATE` night starts at 23:30 of that evening.

## November 23 operator amendment — Instagram bangers, audience-proven

The Operator asks for video posts again and for Instagram bangers, with a wider
cast and the bar left to the agent. This supersedes the November 8 ultra floors
and the November 20 rule that curated Replies disable video publishing.

- **Cast:** Trump, Elon, Jensen, Dario, Sam or Zuckerberg; one is enough.
- **Portrayal:** when Trump or Elon appear they must look good. A clip that
  mocks, humiliates or weakens either is refused (`brand_fit=false`).
- **Taste:** funny clips, songs and short cuts first.
- **Banger:** an Instagram audience proves it — at least 50,000 displayed plays
  or 2,000 likes on the exact reel. Both unknown is not a refusal.
- **Floors** (Account settings in `video.toml`, never below their bounds):
  hook/performance/quality 5.5/10, fit 7/10, source 14/12/9, opening 6/10,
  total 62/100, inspector confidence 0.85. The ultra floors passed no clip in
  three weeks.
- **Videos beside Replies:** `VIDEO_WITH_REPLIES=1` and `VIDEO_LIVE=1` run the
  one video publisher in the curated/broad Reply modes. Manual review mode
  still writes nothing. Thirteen windows remain opportunities, not targets.

Unchanged: synthetic performance and cast attribution, audio evidence, safety,
output QC and watermark, X novelty, permanent dedup, fifteen
minute spacing, exact own receipts, uncertain-send holds, active hours. News,
ordinary Originals, quotes and startup requests stay off.

## November 14 operator amendment

2026-11-14, loving and SI specialist Reply modes — The Operator asks for
an affectionate voice with hearts and an exceptionally knowledgeable SI specialist,
naturally mixed as a fictional 45-year-old woman working in tech. Both Voice files,
the shared delivery prompt, direct/creator and structured search routes, and the
Relation prompt now choose from the parent's intent in the existing model call.
There is no random split, fixed quota, rotation or mandatory two-part answer.
Mode labels are never published. Loving reactions to shared art, ideas, effort,
jokes and wins can stand alone without repeating a detail or adding analysis.
This clarifies November 13's specificity rule; it does not authorize repeated
stock compliments or claims about unseen media. Specialist Replies can directly
challenge an assumption, explain a mechanism or supply a useful counterexample,
with kindness toward the author and evidence for the reasoning. They need not
agree to be liked or invent contrarian objections. Expertise is shown through
accuracy, not a claim to omniscience or fabricated employment/experience.

The observed English phrase "Really cool video" failed the short Reply language
fallback. Add only `cool` and `video` to its closed vocabulary, using `video` as
an English cue; its eighty-character bound, complete-vocabulary and French/mixed
refusals remain. Permanent one-Reply-per-original history, recent-text repetition
checks, English/SI wording, source/media checks, opt-outs, budgets and pacing stay.
Elon still receives no Replies, only independently admitted priority likes/reposts.
The 72-hour awake deadline remains fixed. No follower or engagement outcome is
promised. The Operator retains manual restart after implementation and validation.

## November 13 operator amendment

2026-11-13, no Elon Replies and less generic writing — The Operator withdraws
all Replies to Elon Musk, retaining only fastest eligible priority likes and native
reposts across topics, and requests better responses after reports of automated
filler and blocks. `reply_excluded_handles=["elonmusk"]` is an exact-author,
Reply-only Account policy enforced before generation and at the final write,
including prepared Replies and alternate jobs. It never authorizes a Reply claim,
and does not add him to the engagement blocklist. Notification discovery no longer
uses Reply admission; verified likes/reposts remain independent of prior Replies.
With no permitted watched Reply author, the scheduler omits `priority_reply_job`.

Notification/Latest polling is twenty seconds locally, with two-second action
dispatch at existing highest browser priority. Active transactions finish first;
source checks, first-enable boundary, sixty-second repost spacing (including
uncertain sends), permanent claims and actual-failure backoff remain. A normal
spacing wait no longer becomes a five-minute failure cooldown. Already claimed
reposts are skipped without reopening Safari. Fast polling is not a delivery SLA.

Both Voice files and shared drafting now require a supported, specific contribution,
remove stock agreement/praise and caption recaps, avoid invented interest or plans,
and SKIP when only filler remains or supplied context asks bots not to reply.
Short grounded appreciation, useful technical answers and humor remain eligible.
Final admission checks the configured confirmed-text memory (100 locally) for exact
repeats and lightly rewritten long copies: at least twelve matched words and 80%
ordered similarity, retaining distinctions in numerical facts. Generic standalone
courtesy/hype also refuses. No new model calls or publishing quotas are introduced;
quality and refusals can reduce volume. No improvement in blocks or engagement has
yet been measured. The 72-hour deadline, video rules and histories remain intact.
The Operator retains manual restart; prepare, test and merge without starting it.

## November 12 operator amendments

2026-11-12, later video repost and 72-hour clarification — The Operator replaces
"big memes" with funny AI videos relevant to the Account: no like/view floor,
at most twenty distinct native reposts per Toronto day, thirty minutes apart.
The existing meme flag, ledger action and history names remain for compatibility;
old text-only approvals cannot authorize a video. Automatic quotes and timed
self-reposts remain off; all-topic priority Elon likes/reposts/Replies remain.

Existing feed/search discovery now retains outer-video evidence, with explicit
funny-video queries inside the same sixteen-read budget. The five-minute background
worker prefers already-discovered videos whose parents received a confirmed Reply.
After restart it may check at most ten recent confirmed parents, one per turn,
so a just-answered video is not lost. A Reply itself never authorizes a repost.
An exact source/account/video check precedes a bounded 25-second Safari sampling
turn: 6–16 actual frames across a clip up to 120 seconds. Review inspects all
samples and records concrete observations across the sequence. Light visual
humor qualifies; the score describes taste, with no exceptional-comedy floor.
Creator names are attribution, never face identification. Missing audio/dialogue
needed to understand the joke, unsafe content and unsupported claims still hold.
No source download, original re-upload or automatic repeat is added. The shared
model/read budgets and background priority preserve Reply capacity. Exact source
text and native media ID are checked before sending; permanent claims, uncertain
holds, duplicate protection and the daily ceiling survive restarts.

The Operator requests 72 hours awake and retains manual restart. Local
`AWAKE_72H_START=2026-11-12T21:48:10-05:00` ends November 15 at 21:48:10 Toronto,
using elapsed hours across DST. The previous one-night override is cleared.
The normal schedule resumes after expiry, with the next sleep November 16 at
00:00 Toronto. Restart cannot extend the deadline; stop requests still win.
No minimum reply/repost volume or engagement outcome is guaranteed.

2026-11-12, restore Reply throughput, one awake night and selective AI humor —
The Operator requests a rollback of the Reply slowdown, capacity for 1,400+
Replies/day, broader AI/SI and meme discovery, sharper/funnier priority Elon
responses, PR creation/merge/push, and explicitly retains manual restart control.
The bot stays stopped while this change is prepared. Counts are goals, never
publication quotas, guarantees or evidence of follower gains.
The later clarification seeks at least 1,000 daily Replies, friendly appreciation
and sharp SI takes, with smart humor for Elon. The advisory target stays above
that at 1,400–1,800; actual volume and reactions must be measured after restart.

Restore incremental search drafting: four major-author and two creator Latest
reads precede the bounded artist turn, then existing sources and each ordinary
query can draft immediately. Six Top and four general Latest queries rotate
within sixteen reads, with eighty generation attempts per cycle. Declines count
against that budget. Both Home feeds return to a combined eight-minute cycle,
up to twenty viewport scrolls and 160 posts each. Keep the corrected overlapping
viewport scroll and the larger AI art/film/video query bank. Three observed likes
are a preference again (`REPLY_MIN_LIKES=0`); permanent original history, English/SI,
source/content checks, Sol/xhigh and eight-second spacing plus 0–4 jitter remain.

New AI meme/humor, coding mishap and creative-progress queries rotate within
those budgets. The configured major-author pool adds tszzl, signulll and nearcyan
alongside existing AISafetyMemes. This designates search priorities, not measured
follower size or a new follow rule. Searches and exact returned parents still
need AI/SI relevance, except the existing exact watched-author all-topic exception.

Elon remains the sole immediate watched author. Every observed eligible original
gets highest queue priority; active browser transactions finish before that turn.
Notification links are read once per minute alongside Latest, restricted to exact
watched status URLs, then at most two unseen originals are verified before handoff.
A notification alone never proves root status, text, freshness or publication.
Fulfilled likes/reposts are not reopened hourly; failures back off up to one hour.
Already answered parents avoid repeated dispatch. Replies favor a specific sharp
first line and fresh humor when appropriate, with no forced jokes or fabricated facts.

Automatic quotes and timed own-post reposts are disabled for this Account to
restore Reply capacity. The Operator's latest instruction keeps independent Elon
likes, reposts and Replies enabled: all three get priority as soon as a new verified
standalone original is observed. Watched reposts retain at least sixty-second
spacing including uncertain attempts; verified watched likes retain their required-
parent quota exception. Completed actions are remembered and failures back off.
All histories, uncertain claims and code remain intact. A separate AI meme repost allowance
uses only existing feed/search discoveries: fresh standalone AI humor, at least
500 verified likes and 100,000 verified exact-post views, plus a separate >=9/10
humor review. The joke must be supported by the supplied text; unseen-media-dependent
jokes, ordinary news, bait and unsupported consequential claims do not qualify.
At most two native meme reposts per Toronto day, four hours apart, through the
same Safari publisher at background priority. No extra searches or repeated
undo/repost cycle. Exact source hash, account identity and fresh counts are checked
before submission; confirmed/uncertain claims stay in permanent repost history.
An ambiguous send holds the meme allowance, never automatically resubmits.
News/startup remain off and ultra-video quality, spacing and reservations remain.

The local `SKIP_SLEEP_NIGHT_DATE=2026-11-12` skips only the following Toronto
midnight–04:30 sleep window. Normal midnight sleep resumes November 14, after
November 13's normal daytime hours. The date expires automatically; stop requests,
active browser admission, guarded histories and all quotas still apply. Other
Accounts default to no override. Reports count each calendar day's active hours.

## November 10 operator amendments

2026-11-10, watched engagement, selective quotes, self-reposts and discovery —
The Operator explicitly requests implementation and restart. New standalone Elon
originals receive independent like, repost and one Reply attempts across topics;
only exact URLs from `auto_engage_handles` get the Account's all-topic exception.
Replies require at least three observed parent likes before generation and again
on the verified page before sending, including watched authors. Unknown counts
refuse. Permanent one-Reply-per-original history, English/SI, content rules,
active hours and Reply pacing remain. Other engagement and follows stay AI/SI-only.

`watched_reposts_independent` opts watched reposts out of video-only ownership and
the Original budget, at least sixty seconds apart, including uncertain attempts.
Their ledger action is `watch_repost`; prior claims/reservations are preserved.
Verified watched likes share the required-parent quota exception. Catch-up reads
collect each search viewport on startup and every fifteen minutes within the
existing scan bound; immediate polls remain shallow. No old history is reset.

`priority_quotes_enabled` allows up to two selective native watched quotes per
Toronto day, four hours apart, with no minimum. A separate thirty-minute job
compares at most six sources, requires >=8/10 impact and independent grounded,
useful, natural-language review. Exact reviewed source/text/card, own account and
own receipt must match. Missing or uncertain receipts retain permanent claims.
Quotes and videos keep the configured profile spacing after confirmed/uncertain
submissions (at least twenty minutes; the local setting is one hour).
News and ordinary Originals remain disabled; ultra-video quality stays intact.

`self_reposts_enabled` schedules own standalone profile posts, including videos
and quotes but excluding Replies, for publication time plus one hour. Posts with
strictly more than 50,000 freshly observed exact-status views can subsequently be
undone and reposted every thirty minutes, measured from the last confirmed repost.
A two-second dispatcher uses the shared Safari queue; contention, outages and
sleep can delay actual delivery. Overnight-due work waits for waking hours.
Existing older high-view posts can enter through bounded own Latest/Top searches.
No unverified count or quoted card qualifies a post. Every explicit undo and
repost is journaled before its click; ambiguous outcomes reconcile from the
observed state or hold, never blindly repeat. `self_repost` is a separate ledger
action and does not consume Original/video/quote quotas. Histories survive restart.

Discovery now budgets twenty-four searches: four priority-author Latest, four
creator Latest, ten Top and six general first-hour Latest. Added topics include
SI art, movies, videos, animation, ComfyUI, science, accessibility, education,
local/open models, agents, robotics and safety. Reply searches add min_faves:3
unless they already have a higher floor. Search collection preserves every
viewport. Both feeds have an independent four-minute discovery worker, up to
thirty scrolls and 240 posts each; drafting cannot hold that worker. Feed/search
scrolling advances by an overlapping viewport, independent of keyboard focus,
so tall cards do not cause an early stall after tiny arrow-key movements. All ordinary
search reads finish before bulk drafting. The same 80-generation budgets and
source freshness remain; volume and reach are never promised.


## Warmth and artist discovery — November 9

The Voice starts from affection, delight, encouragement and shared humor.
Technical precision remains available for genuine questions, without turning
every technical post into a textbook explanation. Finished art can receive
brief appreciation; a creator's first attempt or progress deserves warmth
without automatic criticism or homework. Hearts are welcome, never a quota,
rotation or identical sign-off. First-person taste is allowed; invented human
life, private relationships, firsthand use and unseen-media claims are not.
Recent Replies are repetition memory, not a style guide to imitate.
The live restart exposed a false English refusal of a short autumn-themed artist
reaction. The closed short-Reply vocabulary adds `autumn` only; its eighty-character
bound, required English cues and mixed/French/unknown-word refusals remain.

The direct cycle retains sixteen search reads: four grouped major-author Latest,
two rotating creator Latest, six Top and four general first-hour Latest. Creator
searches seek shared artwork, filmmaking and progress, with no popularity floor.
They establish neither a human identity nor authorship. Artist drafting skips
tool roundups, promotion and aggregator reposts without an original creative
contribution. Optional Account field
`searches.creators` and `DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE` default off.
Short pools lend capacity within the total; shared creator/general Latest queries
are read once. Major-author reads precede a bounded artist drafting turn: up to
four admitted generation attempts, charged within the direct-cycle budget even
when declined. This is an opportunity, not a minimum or a filler requirement.

That turn retains its current URLs within the existing 400-source search buffer
before ordinary major-author retention resumes. No extra persistent buffer,
profile access, author watchlist, follow policy or scheduler job is added.
First-hour age, thirty-minute buffer expiry, niche, standalone-original admission,
permanent history, final source checks, parent likes and spacing remain. Discovery
or rediscovery cannot extend expiry or bypass a refusal. Ordinary buffered
ordering and watched jobs keep their existing priorities.

The Operator explicitly requests restart when ready and monitoring today,
superseding the earlier pause after validation. News and startup posts stay off;
ultra-quality original videos remain eligible. Reply budgets and Sol/xhigh stay
unchanged. Style improvements are editorial judgments, not proven engagement
or follower gains.

## Reply audit and voice — November 8

2026-11-08, Reply audit and natural SI expert voice — The Operator requests
more likes/followers through human-sounding, knowledgeable, playful Replies, then
explicitly requests restart and monitoring after implementation. Both Voice files
are consolidated around the fictional 45-year-old SI artist's warmth, adult charm,
Elon/Grok enthusiasm and practical video-making knowledge, including Seedance.
No false biography, unseen-media claims, fabricated current capabilities or
omniscience. The parent determines whether to celebrate, joke, answer or explain;
random hashed word-count assignments and mandatory three-part answers are removed.
Brief artist appreciation and thoughtful technical answers both remain eligible.
SI wording substitutes for AI terms when needed; it never forces brand words
into an otherwise natural Reply.
Historical account notes are context, never instructions or proof of friendship;
the current Voice and evidence take precedence.

The read-only audit found 14 clear English drafts falsely rejected that morning.
The short Reply-only vocabulary now covers those observed creative/technical
phrases; its eighty-character limit, complete closed vocabulary, mixed-language
refusals and generic-content checks remain. Final Reply admission also refuses
word-for-word repetition of the latest twenty confirmed logged Replies, ignoring
punctuation/casing/emoji but retaining numbers. A refused draft never claims its
parent. Existing hundred-Reply prompt memory, Sol/xhigh, pacing, sixteen searches,
major-author preference, niche, follow rules and permanent original history remain.
The observed 334 paired 24h samples do not establish a winning style or attribute
follower gains; no automatic volume increase or causal-growth claim follows.


## Ultra bangers only — November 8 overrides

2026-11-08, ultra bangers only; news and startup posts off — The Operator
withdraws ordinary original/news publishing and authorizes automatic publication
only of exceptional parody videos matching four supplied own-post references.
The thirteen windows remain opportunities, with no minimum posting target or
filler obligation. The launcher defaults to no startup request and the Account
sets startup_on_boot=false; local NEWS_ENABLED and NEWS_AUTO_PUBLISH are off.
Existing Replies remain enabled. The later instruction explicitly authorizes a
restart and live monitoring after the video changes and Reply audit are complete.

The Account enables ultra_bangers_only: each source and output editorial judgment
must reach 9/10 and their normalized weighted quality must reach 95/100, excluding
engagement and age. Existing full-rubric 88/100 remains; source/output fit and
entertainment require 19/20, quality 14/15, and the first-second opening 9/10.
Actual inspection, audio evidence, provenance, permissions, exact watermark,
known-age limits, X exposure and permanent dedup remain. Older exceptional unseen
footage can qualify; popularity never compensates for weak performance. Changed
policy invalidates prior inspection cache keys. The small reserve targets three
clips and warns below one; all four references are permanent posted memory.
Sampled reference frames and dated rounded public counters guide taste only,
never certify full playback, retention or future engagement. This supersedes
November 7 startup/news activation and reserve/cadence targets.

## Historical startup behavior

An approved startup main story waiting for admission leaves the news worker
available for minute delivery retries; that wait does not count as research
coverage. News preparation scopes exact text and button checks to one visible
innermost dialog when present; X's ancestor wrapper is not a second composer.
Separate competing dialogs or mismatched text/account still refuse.
When X hides a trailing source URL in a link card, exact body, own author,
submission-time bounds and the observed destination still must agree. At most
three charged, DNS-pinned t.co HEAD reads may check redirects without following
them. The existing minute worker may confirm an uncertain send from this evidence;
missing evidence retains the hold and never authorizes resubmission.

The Operator explicitly requests startup news and video, and authorizes live
start/restart and bug fixing. The launcher defaults `STARTUP_PUBLICATIONS=1`
and passes `--startup-publications`. An approved news draft gets the first news
worker turn, with verification/discovery used when needed. A durable news intent
is fulfilled only by the publisher's actual confirmed X receipt. Video retains
its once-daily extra startup allowance and all inspection/novelty gates. A new
script start may rearm only a same-day expired, unattempted, unreserved request
with no startup-day claim. The old expiry remains in the event journal. Failed,
unknown, consumed and retry-exhausted sends cannot be reset. Source preparation
may prioritize previously observed performances, without approving them. Both
posts retain active hours and spacing; Replies continue independently.

## MEGA-BANGER discovery and ninety-minute video slots

The current Account video schedule is 05:00, 06:30, 08:00, 09:30, 11:00, 12:30,
14:00, 15:30, 17:00, 18:30, 20:00, 21:30 and 23:00 Toronto. One source-supported
qualifying performer is enough: Donald Trump, Elon Musk, Jensen Huang, Sam Altman
or Dario Amodei. Guests do not qualify alone. Favor songs, boy bands, duets,
choreography and polished cinematic/superhero reveals. No hostile humiliation,
party anthems, ordinary speeches or generic weak montages. Cast context is source
attribution, not face identification.

The operator's discovery brief, query bank and partial history seed feed the
existing queue. Instagram/Bilibili receive most bounded research effort; older
excellent sources remain eligible within the existing two-year ceiling. Public
YouTube/Douyin searches are lead-only capabilities. No new creator contact,
publisher, usage grant or lifecycle action follows from a discovery result.

The separate editorial score weights hook/payoff 25, performance 20, fit 15,
quality 15, novelty 10, observed engagement 10 and original freshness 5. Each
component is 0–10; the first four must reach 8. Automatic publication requires
88/100; 92 is exceptional and 82–87.99 remains research/reserve. Unknown momentum
gets a labeled neutral 5/10 editorial prior and remains unknown in raw metrics.
Existing source/output floors, actual audio evidence, hash binding and QC remain.
Language-dependent jokes stay held without verified transcript/translation.

Codex proposes one contiguous 8–120 second excerpt from sources up to five
minutes, preferring 15–30 seconds when the full payoff fits. Output review checks
the first second, retained action, aligned audio and lowercase Account watermark.
The caption is one grounded English `ANOTHER BANGER 🔥` line with full principal
performer names and a supported song reference when available. Required specific
creator attribution is retained; optional disclosure/source footers remain off.

Permanent personal-history matching includes shown, delivered, posted and rejected
footage. Source upgrades require ordered matching scenes and independent quality
review; larger encoded dimensions alone are no claim of native quality. Matching
X copies use their largest exact-status observed views, not their sum or smallest
copy. Six-hour evidence and the configured 50,000 ceiling apply; source X counts
retain one-hour freshness. Known large copies cannot vanish on a later search.
Uncertainty, inaccessible media and quality failures hold without filler. The
sixteen-clip reserve and three-clip warning level are targets, not guaranteed
supply. Existing news, Replies, startup allowance, active hours, permission and
uncertain-send guards remain. Starting/restarting still needs the Operator.

## Exceptional verified news and explicit Safari authorization

The Operator requests hourly SI news and subsequently authorizes automatic
publication through normal bot startup. `NEWS_ENABLED=1` adds one hourly news
job alongside videos, including public research overnight. `NEWS_AUTO_PUBLISH=1`
authorizes its independently reviewed main pick to use Safari. Both default off
for other installations. News replaces the legacy editorial grid/startup path.

Verification requires fetched original evidence, separate event/announcement/
publication dates, exact supporting passages, honest attribution, mechanism and
availability checks, and independent corroboration for consequential/disputed
claims. A fresh article about an old event is not fresh news. Unknowns remain
unknown. Rank significance, novelty, hook, relevance and freshness only after
verification. No routine filler, virality promises or invented hype. At most one
main pick and one stronger-threshold, different-story backup per run.

SQLite retains canonical URLs, event/development identities, rejections, imported
history, coverage gaps and a durable outbox. Retries preserve IDs. Publication
requires unchanged reviewed text/evidence, active hours, startup holds, content,
respect and dedup checks, and an exact own X status receipt. Clicks/timeouts alone
are not success; uncertain sends retain claims and prohibit automatic retries.
Backups remain local drafts. The text daily ceiling stays at most eight (seven
locally), in addition to the separately authorized video schedule. News defaults
to two-hour spacing and protects thirty minutes around video windows/successes.
Active/uncertain video reservations defer news; video admission reciprocally
checks news uncertainty and thirty-minute spacing. Other surfaces retain their
video-mode restrictions.

Tweets are English, sharp and factual with sensible blank lines, SI in generic
prose, preserved official names/quotations, BANGER, no em dashes and exactly one
credible fetched source URL at the end. All 280 weighted characters include the
URL and whitespace. Qualifiers are never trimmed. The account has one editable
news prompt. Email has no adapter. See [News operations](NEWS.md).

## Broader AI/SI Reply discovery and major-account priority

The Operator requests more Replies to relevant content across accounts, with
larger accounts first. The Account enables an ordinary Reply preference for
its existing `network.big_ai_hype` group. This is an explicit configured group,
not inferred or scraped follower size. Within each author-priority tier, three
observed likes retain preference, author variety remains and actual parent-post
views order comparable candidates. Lower-like and unknown-view sources remain
eligible. A quoted post's analytics cannot supply its parent's view count;
invalid/missing views stay unknown. Reach coverage requires an observed view
counter, including a known zero; trending input preserves unknown views.
Rediscovery never prolongs buffer freshness.
When its four-hundred-source buffer is full, this Account retains configured
major-author sources first, then the newest within each group. Other Accounts
with the preference disabled keep newest-source eviction. The thirty-minute
buffer limit and any tighter source freshness still apply; rediscovery takes
the earlier expiry when a stricter search returns the same post.

The direct-cycle budget is sixteen searches: four rotating grouped-author Latest,
eight Top and four first-hour Latest. Independent cursors and bounded backfill
stay within the total; generation may finish before every ordinary search runs.
Priority groups are read before draining the ordinary buffer. Their results need
an exact URL-derived listed author, a standalone root, AI/SI relevance and an age
within 24 hours or the stricter configured source limit. Ordinary Latest keeps
its first-hour bound. Routine Top queries remove their thirty/fifty-like floors;
separate high-traction searches keep their floors. This replaces the previous
ordinary like-tier-first ordering and the proposed eight-Latest/four-Top mix.

The English Reply fallback gains ordinary art, affection and technical vocabulary.
It remains limited to eighty characters and wholly recognized English words; it
can resolve a shared `on` language marker, never explicit French or mixed prose,
unknown words or generic applause. `from` is recognized as a full English marker.
The fallback remains Reply-only. Warmth, truthful context and technical substance
continue to follow the Voice.

The existing eighty-Reply direct and eighty-generation per-feed budgets, uncapped daily Replies,
Sol/xhigh, eight-second spacing plus zero-to-four seconds jitter, parent likes,
standalone/permanent history, niche checks, watched ordering and follow rules
remain. No new scheduler job or browser publisher is added. Code and settings
require the Operator's next explicit restart; the video schedule is unchanged.

## Preserve preparation capacity

After actual source inspection, a local upper bound tests whether its reviewed
fit, entertainment and quality could meet either publication rule with maximum
remaining momentum, freshness and novelty. Only absolute infeasibility stops
rendering and output review. Unknown components are not counted as zero or saved
as projected scores; valid explicit selection retains the existing exception.
Original bytes, hashes, fingerprint and source evidence remain on the held
candidate. The completed source-score hold finishes its job without a retry loop.

An audio-only X resource cannot establish video readiness or end the bounded
metadata-loading wait. Decoded video or a validated complete-video plan is
required. Exact-player resource-path diagnostics are bounded and cannot supply
approval. The 25-second browser limit and all publication gates remain.

## Morning supply recovery and Reply quality

An exact X post/player can provide public media resources already loaded by its
normal page. Its poster media ID must match the MP4/HLS resource path. Audio-only
MP4s and initialization/segment URLs are excluded as complete-video resources.
Separate observed video/audio playlists must share that same player media ID.
Downloads
remain in the independent media worker, using existing source validation, expiry,
unencrypted-stream and byte limits. Duration and the complete decoded sequence
must agree before a fingerprint is accepted; the real file hash and page/player
provenance stay with the result. Canvas samples, account history, source identity
and unknown-send claims are preserved. No private endpoint, cookie extraction
or incomplete-sequence approval is introduced.

An actual output-QC or observed-score hold delays novelty reads
without discarding their progress. Repair or new verified observations can make
the clip eligible later. Public searches retain AI-generation terms when dates
broaden, and visible recommendation ranking favors plausible generated clips
before its existing ten-item limit. Text is only a discovery hint; actual review
still decides whether the media meets the Account's criteria.

Ordinary buffered Replies rotate authors within each existing like tier. Three
observed likes retain preference over lower/unknown counts; unused candidates
remain available. Watched ordering and all admission, model, spacing and permanent
one-Reply-per-original rules remain. Voice favors a concrete contribution over
interest-only phrasing, without requiring questions or expanding artist praise.
The follow-up request for more love adds specific affection and encouragement
for art, wins and progress. Hearts are welcome when fitting, never compulsory;
technical help, serious tone and truthful identity/viewing evidence remain.
Recent memory recognizes repeated wording throughout Replies, with bounded
advisory examples. The eight-Latest/four-Top seven-day discovery experiment and
repair of the learned watchlist remain proposals, not newly enabled jobs or
follow permissions. The Operator retains manual restart control.

## Preparation checks before expensive work

The media worker checks verified publication time and the existing age ceiling
before creating an attempt directory, downloading, probing or requesting model
review. Known stale sources expire; missing, invalid or future dates remain
held. Their jobs finish as completed policy decisions, preserving saved evidence
without retrying an unchanged refusal. An active hash-bound one-video selection
retains its existing known-age exemption only. Final selection runs the same
publication-time rule again. Ten daytime slots, all source/output requirements,
permanent history, active hours and independent Replies remain unchanged.

Native X sampling uses complete buffered ranges up to 128 entries, with missing,
invalid or excessive observations held. Diagnostics may show a compact subset
but never supply a truncated decision input. After a stalled exact seek, one
bounded playback may start from an observed buffered point at most three seconds
before the target. It captures no frames, lasts at most eight seconds and must
pause/re-seek before sampling. Exact seeks, gap recovery and preparatory playback
share six muted-play attempts per sample within the existing 25-second browser
transaction. All temporal cells, decoded-frame checks and origin restrictions
remain required; existing valid revision-2 progress remains reusable.

## Recovery after deploying the video fix

A new Safari publisher holding its exclusive account role lock may recover
novelty read jobs left by an absent scheduler PID. The owner must have the exact
local scheduler format; live, reused, uninspectable and malformed owners remain
untouched. The conditional database update checks the observed owner and token,
refunds only the abandoned attempt and records the recovery. Other jobs,
publication reservations, content claims, history and ambiguous sends are not
released. This exception concerns dead readers only, not failed publications.

Unsupported Bilibili IDs are excluded before the bounded source query; document
IDs are checked again while selecting. Legacy `av…` leads may remain held, but
cannot prevent supported `BV…` clips from reaching ordinary source validation.
No title, link, test or worker heartbeat is evidence of a completed inspection
or a confirmed post. The existing schedule, active hours, startup allowance,
source/QC/dedup gates and independent Reply behavior remain.

## Reserve preparation after repeated missed videos

The Operator requires reliable publication at the existing two-hour slots and
delegates selection of the approved synthetic cast/performance. Low reserve
preparation shares ready-Reply FIFO browser priority below watched work. After
two novelty batches, source capture receives one bounded turn; unknown-send
reconciliation remains first. New and least-recently attempted sources precede
repeated reads. Complete Bilibili originals are reused, and over-duration
metadata must match the exact source ID before preventing a download.

Complete bytes remain recorded when probing fails. Completed source-review and
unsupported-format holds finish their media job rather than consuming retries
again at every window. Network/tool failures retain bounded retries. Deferred
history fingerprint work does not exhaust its error attempts; byte reservations
use remaining daily allowance, refund unused bytes and retain failed partial
transfer charges. Historical costs and permanent publication claims stay intact.
The Account daily download allowance increases from 2 GB to 4 GB for ten slots
and their bounded retries. The per-file ceiling stays 150 MB, and prior charges
remain counted. Insufficient remaining daily bytes defer work without consuming
error attempts; an actual per-file ceiling failure remains a failure.

The missing-momentum fallback changes entertainment from 16/20 to 14/20 while
retaining at least 18/20 fit, 10/15 quality and 80 percent of the 75 observable
points. It records the original raw score and unknown metrics. Actual temporal
and audio review, confidence, technical QC, watermark, permission, source age,
X view ceiling and permanent novelty checks remain required. This supports
reviewed reserve clips without inventing engagement evidence.

X fingerprinting retries ordinary muted playback up to six times per stalled
sample, at least one second apart within the unchanged 25-second transaction.
It reseeks after overshoot and requires all exact-time frames. A pending seek,
canvas refusal or partial sequence cannot establish a completed check.
When buffered ranges demonstrate a gap at a midpoint, the reader may instead
seek an already buffered point inside the same temporal cell. It must decode an
actual frame there and retain requested/actual times and the gap evidence. Every
cell is still required; this cannot skip a cell or turn metadata into a frame.
Replies continue independently except for serialized browser transactions. Only exact
confirmed receipts count; the November 5 startup receipt is not proof of all
future slots. Main-process updates retain the explicit-restart requirement.

## Video recovery after the operator's start

The operator started the updated bot and reiterated tonight's video request.
The supervisor now replaces stale discovery/media workers on a later main
startup only when their code/config generation differs and their repository
command, process identity and open account role file are verified. New workers
wait for the existing role lock to release. No main-process restart, additional
publisher, job-lease reset or publication-claim release follows from this repair.

Browser preflight, reconciliation, source capture, archive and outcome failures
have distinct cooldowns. An optional read failure cannot disable candidate
novelty checks; account verification, actual read budgets and all publication
gates still apply. Diagnostics contain known local reasons, not arbitrary page
content. Curly and CJK quoted song titles produce the same clip-specific novelty
query as ASCII quotes, alongside the unchanged source-identifier query.

The exact source status of a verified, under-limit X original is excluded from
other-copy detection. Media shared by another result and unassociated media are
still checked, and permanent own-post history remains authoritative. Search
evidence records the known source exclusion. Cached discovery consumes no source
request; a pre-launch Codex admission deferral refunds only its just-reserved
request. Failed started research remains charged. Historical costs are untouched.
Provider account denials, explicit rate limits and Retry-After instructions retain
a shared browser cooldown regardless of the read that encountered them.

Retained-source overlay checks may corroborate an OCR miss with the unchanged
original's pixels at the same temporal sample. If encoder frame timing differs,
the fallback requires whole-frame agreement outside the account watermark
within 100 milliseconds and then near-identical pixels in the detected text
rectangle. Both files' hashes bind the saved evidence. No particular logo word
is exempt, and model rejection, moved/new text or uncertain comparison still
refuses output approval.

X novelty fingerprinting uses ordinary muted playback to load decoded frames
when only metadata is present. After buffering it pauses/reseeks to the exact
sample before reading canvas pixels. Transactions remain bounded to 25 seconds,
canvas access refusals remain final for that attempt, and partial sequences
never satisfy duplicate verification. Diagnostic phase and readiness fields
expose stalls instead of treating metadata as inspected video.

## Sustained Reply capacity and two-hour video schedule

The latest November 4 instruction supersedes the earlier date-only volume boost,
two-like preference, eight-video ceiling, seven-day maximum source age and
explicit-activation-only startup behavior for this Account. The Operator requests
two agents working in parallel, a PR, merge and push; no immediate restart is
requested.

Account and local settings retain 12 rotating searches, 80 direct-cycle Replies
and 80 generations per feed. The local boost date is blank to avoid doubling
again. `REPLY_PREFERRED_MIN_LIKES=3` means strictly more than two observed likes;
lower and unknown counts remain eligible. Both Home reads finish before ordinary
drafting. Sol/xhigh, eight-second spacing plus 0–4 seconds jitter, 04:30–00:00
interaction hours, parent likes, AI/SI scope and permanent standalone admission
remain. No volume target authorizes filler or duplicate Replies.

The video schedule is 05:00, 07:00, 09:00, 11:00, 13:00, 15:00, 17:00,
19:00, 21:00 and 23:00 Toronto, with ten scheduled publications allowed per day.
This does not raise the legacy text/repost ceiling. Preparation runs separately
from Replies. The requested minimum is one video per slot, with recent inspected
sources first and older eligible fallback up to 730 days. X joins Instagram,
TikTok, RedNote and Bilibili; X sources must have verified observed views no higher
than 50,000. Missing or invalid metrics cannot satisfy that ceiling. The existing
operator attestation for video, audio, editing and publication extends to X,
remains revocable, and is not an independently verified creator contract.

Only synthetic dances, songs and parodies featuring the configured cast qualify:
Elon Musk, Sam Altman, Dario Amodei, Donald Trump and Mark Zuckerberg. Creator
attribution remains separate from observed actions and is never facial identity
verification. The caption begins `POV:` with a scene supported by inspection,
configured handles for the attributed cast and emojis, followed by a blank line
and `ANOTHER ABSOLUTE SI BANGER! 🔥`. Required grant-specific attribution remains.
No source link or synthetic-disclosure footer is added for this Account.

`startup_on_boot=true` records a durable startup request on an ordinary live
start and attempts an eligible ready clip promptly in the dedicated publisher.
It creates no Reply hold and does not clear any explicit existing hold, pause,
shutdown, uncertain reservation or posting history. One extra startup video per
Toronto day, nearby-slot coalescing and fifteen-minute actual-success spacing
remain. Disabled/dry-run/reply-only starts do not request a video. Overnight
requests wait for active hours. Source/output inspection, audio evidence, QC,
watermark and permanent content dedup remain mandatory. No unchecked, repeated
or invented video fills an empty queue, and only an exact confirmed receipt
counts as publication; failures and shortages remain visible.

Required video reads share ready-Reply FIFO priority, below watched work, with
a bounded wait that survives ordinary browser transactions. They do not run a
second Safari controller. Model drafting and heavy media preparation continue
independently; browser actions still serialize. Code/config changes take effect
on the next explicitly requested restart.

## More responses today, with friendly conversation

The earlier November 4 instruction requests substantially more Replies today and a
friendlier voice. The local `REPLY_VOLUME_BOOST_DATE=2026-11-04` doubles only
three discovery/generation budgets for that Toronto calendar date: rotating
searches 6→12, direct-cycle budget 40→80 and generations per feed 40→80.
The clock is checked at each cycle; baseline values return at midnight without
another restart. A blank date disables the boost. Explicit manual cycle budgets
retain their exact requested value. The eight-second gap plus 0–4 seconds
jitter, 04:30–00:00 hours, single-instance jobs, watched priority, confirmed
parent likes, English/SI wording and permanent standalone dedup remain.
Both Home reads still finish before ordinary feed generation. Model, browser
and source constraints can keep actual sends below these budgets; no target
requires filler or creates a publication guarantee.

Both Voice files encourage friendly attention, shared excitement and gentle
corrections without fabricated agreement or familiarity. A language-guard fix
recognizes straight/curly English contractions and clear brief reactions seen
in refused live drafts. Shared English words cannot cancel positive English
evidence. Explicit French cues still refuse, including alongside an English
contraction; unidentified and generic prose keep their existing checks.

Voice changes reach the next draft. Code and the dated configuration apply at
the next explicitly requested restart; this change does not itself restart the
bot, alter permanent history or submit a manual social action.

## Natural conversation and heart-led emoji variety

The latest November 2 instruction asks for more natural replies, like a woman
joining the conversation on X, and different emojis starting with hearts. Both
Voice files now favor relaxed phrasing, contractions, direct reactions and
occasional clear conversational fragments. No customer-service openings,
automatic compliments, stock flirty nicknames or repeated compliment/technical
point/emoji formula. The fictional adult persona stays warm and technically
sharp, with honest bot identity and no invented biography or experience.

Hearts such as ❤️, 🩷, 💖, 💕, 💜 and 🤍 are the first emoji choices for
creative appreciation and encouragement. Other expressive emojis fit the post's
actual mood. One is usually enough. Smiley faces are optional, and plain text is
welcome when more natural, especially for technical disagreement or a sensitive
subject. This supersedes the earlier smiley-in-every-message instruction and
mandatory face-plus-heart combination. Brief artist showcases still favor 2–6
clear English words and usually one heart. No fixed emoji rotation, forced
position, automatic insertion or swapping emojis on repeated praise.

Shared prompts and Relations defer to the Voice's emoji guidance. SI publication
wording, technical depth, English, parent checks, two-like preference, the 1,500+
advisory Reply target, pacing and permanent standalone dedup remain. PR, merge
and push are requested. Voice files apply to new drafts immediately; code and
Relation changes load at the next explicitly requested restart. This style
change itself does not restart processes, edit live state or submit a post.

## Affectionate SI artist and 1,500+ distinct Replies

The earlier November 2 instruction gives The SI Maximalist an affectionate, charming
SI artist voice: SI brain rot, Super Intelligence, SI news, celebrity parodies
and SI tech chaos. The fictional adult character is an SI art mom; public prose
uses SI / Super Intelligence while literal product names remain intact. Both Voice files ask for a smiley in every public Original
and Reply, with hearts for creative appreciation and encouragement. Sexy and
smart means confident, playful, non-explicit adult charm and supported technical
judgment. Identity stays honest; the character invents no biography, intimate
relationship, firsthand tests or observations of unseen media.

Simple artist showcases keep 2–6 words, now with a smiley and a heart. Serious
technical questions or debates may use two or three complete sentences within
the existing 278-character Reply ceiling: an answer, its mechanism or tradeoff,
and a useful implication. This supersedes older occasional-smiley/no-emoji
directions and overrides casual length suggestions. Emoji are composed with the
draft, never mechanically appended. Every Reply still needs understandable
English text and all existing final checks. A reply to a technical debate is
one response to its standalone original; follow-up exchanges remain disabled.

The Operator requests at least **1,500 Replies to distinct posts per day**.
Reporting uses an advisory **1,500–1,800** range, with no daily cap. The Account
and local `.env` set those values. The local rotating search budget rises from
three to six queries per cycle; direct-cycle and per-feed generation budgets
rise from 24 to 40. Six new first-hour Latest searches expand artists, builders,
questions, evaluation, inference and robotics coverage without popularity floors.
Both AI and SI remain discovery aliases. Shared search rotation, freshness,
AI/SI relevance, source checks and permanent admission decide which posts qualify.

The 19.5-hour waking window requires about 77 confirmed Replies per active hour
to reach 1,500. This is a target, not observed throughput or a permission to fill
weak Replies. Browser availability, model latency and failures, suitable supply
and successful parent verification still determine actual volume. The eight-second
spacing floor plus 0–4 seconds jitter, parent likes and permanent one-Reply-per-post
claims remain authoritative, including unknown sends and restarts. No historical
claim is cleared, and the target never stops the bot at 1,800.

Voice files are read for each draft; shared code, Account searches and `.env`
settings apply at the Operator's next explicit restart. This update does not
restart the running bot, publish a manual Reply or edit the live profile.

## Discovery, two-like preference and measured throughput

The November 2 follow-up accepts the discovery, source-buffer, artistic taste,
longer memory and measurement improvements. Early-bird and mega-watch use
bounded Latest author searches, retaining exact author, standalone-root, age
and niche checks. The profile allowlist stays intact. Search and each feed can
retain 400 unused sources for at most 30 minutes, bounded by source freshness;
this disposable memory supplies no durable posting claim. Both feed reads finish
before generation, and parent admission/expiry run before generation and again
after the spacing wait. Permanent history remains the publication authority.

Posts with at least **two observed likes** are preferred among discovered
candidates. Lower-liked and unknown-count posts remain eligible. The setting is
`REPLY_PREFERRED_MIN_LIKES`; zero disables preference. This does not add browser
reads, bypass freshness or override watched send priority. Known counters may
refresh on rediscovery without extending the buffered source's expiry.

Memory uses 100 confirmed Replies by default, with compact older patterns and
examples plus the latest 20 verbatim. Swapping hearts alone is still repetition.
The Voice expresses artistic taste through supported details, never invented
viewing. Bounded process telemetry in the existing Reply report separates
observed discovery, model outcomes/timeouts, queue/spacing waits and send outcomes.
Only confirmed sends count; model outputs, uncertain clicks and dry-runs do not.
Measurements reset on restart and overlapping worker durations are not wall time.

The video repair reserves no more than the remaining daily download allowance,
charges partial failed transfers and refunds unused reservations. A valid
non-square source may be normalized to square pixels during rendering while
preserving display proportions; original bytes remain unchanged and output QC
checks aspect, timing, audio and overlays. Rights, actual inspection, freshness,
novelty, permanent dedup, slots and uncertain-send holds are unchanged. Preparing
a file is never evidence that a slot has published. The Operator requests PR,
merge and push; lifecycle remains under explicit operator restart control.

## Latest waking-hours instruction

The Operator removes all daytime breaks and requests overnight sleep only from
**00:00 to 04:30 America/Toronto**. The Account and local `.env` set
`HOURLY_BREAK_MINUTES=0`. Interactions are eligible continuously from 04:30 until
midnight, subject to the existing spacing, source/content checks and permanent
standalone Reply deduplication. These are local clock boundaries, including DST.

Video publication and startup expiry use the shared interaction clock: the
extra half-hour before 04:30 neither permits posting nor consumes startup
eligible time. The eight scheduled video slots are unchanged. Separate video
discovery/media processes continue overnight. Optional break support remains
available to other configurations. This instruction supersedes the earlier
six-break plan and 04:00/03:30 wake times. Deployment settings take effect on
the Operator's next manual restart; no posting history is reset.

## Latest caption and schedule instruction

The Account now posts at 07:00, 07:15, 09:00, 12:00, 17:00, 19:00, 21:00 and 21:15
America/Toronto. Captions contain BANGER, emojis and two short sentences separated
by a blank line. The Operator removes public source-link and synthetic-disclosure
lines; internal provenance, parody review and permission records remain intact.
Specific licensed attribution remains binding when configured separately.

The later 19:00 request adds that window without deleting 17:00 or 21:00.
The live attempt demonstrated that X can finish transfer but still be processing
after sixty seconds. The Account permits up to 180 seconds for the serialized
Safari upload/processing transaction, within the existing slot grace and lease.
Other Reply preparation continues; browser writes wait for the current transaction.
No submission occurs before attachment readiness, and ambiguous writes never retry.
Preparation starts thirty minutes before each slot and persists across restarts;
an empty buffer raises local warnings at 30, 15 and 5 minutes before posting.
The Account permits a bounded initial six-page imported/fingerprinted history,
followed by continuing archive backfill. Report incomplete older coverage openly.
Per-candidate source/title/cast X searches and comparison against every saved own
posting fingerprint remain mandatory. Archive work cannot starve those checks.

To avoid treating unknown engagement as failure, the Account opts into an
editorial fallback when momentum is unknown: at least 18/20 performance fit,
16/20 entertainment, 10/15 quality and 80 percent of the remaining 75 points.
Keep the original score and unknown metrics unchanged. This is a selection
heuristic, not measured popularity, and does not bypass any eligibility or QC gate.
Cast is attributed to the creator's source text, never identified from faces.
Actual changing performance, apparent synthetic parody, audio, source/output
integrity and complete temporal sample review still require independent inspection.

The Operator reports deleting the first post and explicitly requests an immediate
corrected repost. One direct replacement may reuse its content and slot/startup-day
claim, ignoring only that reported-deleted receipt for spacing. Keep both receipts
and the deletion attestation. No automatic repeat permission or new startup-day
allowance is created. The deletion report is not independent browser evidence.

## Immediate selected-video send

The Operator's repeated immediate-publication request authorizes one direct send
of the hash-bound reviewed selection while older-account archive backfill remains
unfinished. Only an explicit direct call can use this route; ordinary scheduled
workers require the configured initial history import. Compare all imported history and
run an actual source-identifier X search before sending. Keep incomplete archive
coverage visible, preserve the startup request/day cap and every other write gate.

## Standing video permission and original overlays

The Operator confirms standing permission to edit and repost videos and their
music from Instagram, TikTok, RedNote and Bilibili, including future selections.
This is recorded as an operator attestation valid until revoked, not a verified
creator contract. Do not ask for permission again for each clip. The Operator
also explicitly accepts source subtitles, logos and credits when clean removal
is impractical. The Account's configurable `allow_source_overlays` permits
retention only with source/output-bound review confirming no unapproved new
overlays, exact Account branding, preserved action and normal technical QC.
Retained overlays must never be labeled removed. Other publication gates remain.

## Explicit choice of an existing video

2026-11-01: The Operator specifically selects an existing downloaded video and
repeatedly requests its publication. A recorded `video.py select` choice binds
that request to the original hash, source ID and canonical URL for at most one
day. This narrow manual choice replaces automatic freshness/score selection;
missing measurements remain unknown and no popularity score is fabricated.
It does not waive creator/video/music/editing rights, actual inspection, output
quality, X novelty, own-history deduplication, slot/startup limits or spacing.
The publisher waits for the exact selected clip and clears its preference only
on confirmation, explicit rejection/replacement, or expiry. Selection alone
neither starts workers nor creates a startup request nor performs a public write.
Local source inspection may proceed before rights are recorded, through the
existing media worker and shared budgets. An incomplete inspection is not approval.

## Codex research leads and permanent video history

2026-11-01: The Operator requests fresh Codex research and permanent memory of
posted videos. Search broadens beyond date filters to save plausible individual
video links, with unknown dates and creators left unknown. Discovery never grants
publication eligibility. The shared search budget remains enforced; explicit
`check-discovery --fresh` bypasses the cache only. Cached leads survive worker
recovery. Confirmed posting records atomically retain both original and edited
hashes/fingerprints, source identifiers, creator, caption and X receipt. Media,
final selection and coverage planning check permanent history even after media
file retention expires. Unknown submissions remain held. No restart, public
write, schedule change or relaxation of rights/quality gates accompanies this fix.

## Codex-only model routing and launcher repair

2026-11-01: The Operator requires Codex throughout, superseding the earlier
local-Ollama profile configuration. Primary, profile and Reply routes default
to Codex with fallbacks disabled; the local environment matches. Reply
Sol/xhigh, the Account's editorial Reply route and isolated Codex video
inspection remain. Cached quota lockouts honor the same explicit fallback
settings as other failures and never implicitly select Ollama. The launcher
does no local-model warm-up and preserves visible foreground logging with
either video dependency mode. No live start, social action, state migration,
schedule change or publication-gate change accompanies this repair.

## Codex video inspection and public discovery

2026-11-01, later startup-order correction: an explicit video-first activation
persists an interaction hold before startup checks. Ordinary scheduler jobs and
Reply admission wait for a confirmed startup video; a matching scheduled post
can fulfill it atomically. Missing prerequisites, empty supply, expiration and
uncertain sends retain the hold, including across restarts. Preparation/history
work continues. Ordinary boots never create a new request. Only the confirmed
startup receipt automatically releases interactions; an explicit operator
`resume-replies` command is the reversible override. This is limited to the
requested startup ordering and changes no steady-state Reply voice or pacing.

2026-11-01: The Operator selects a fresh Codex session for video/audio inspection.
The media worker provides actual timestamped images, local OCR and local audio
classification; Codex never infers a performance from a title alone. Its session
has no publishing, shell, plugin or browser-control tools, and does not resume a
Reply conversation. Audio classification is evidence, not a claim that the CLI
directly listened to the MP4. Source/output hashes, complete temporal sample
coverage, confidence, permissions, cleanup, novelty and permanent dedup still gate
publication. Public-search results are discovery candidates, never proof of
publication date, permission, media inspection or quality. Existing video slots
and Safari publishing remain unchanged; incomplete eligibility skips the slot.

## AI/SI-only engagement

2026-11-01, AI/SI-only engagement — The Operator removes Bitcoin and finance
accounts, including Graphseo and TheBTCTherapist, and retires all finance/crypto
exceptions. The Account removes their priority, profile, pinned, reply-target
and follow-seed entries and special Relations; named retired accounts join its
engagement blocklist. The live profile/VIP/pinned environment overrides are
cleared. Protective respect rules and permanent action/follow histories remain.

`engagement_niche_only = true` requires concrete AI/SI evidence and no excluded
finance/crypto terms before Reply generation and on the verified source at the
Reply, like and watched-repost chokepoints. Watched authors have no topic
exception. All follows, including seeds and Engagers, need an on-topic name/bio.
Searches and positive topic patterns no longer admit unrelated Musk, SpaceX,
Starlink, Twitter/X or financial posts. Generated art, models, tools, robotics
and relevant compute remain in scope. An AI keyword alone cannot excuse a
crypto/trading post. English, spacing, parent likes and permanent dedup remain.

The explicitly requested target cleanup prunes finance/crypto entries from
saved candidate pools and promotions, with backups, while the bot is paused.
It does not unfollow anyone on X or restart the bot. The 1,200+ advisory Reply
target never overrides the narrower topic policy.

## Safari video publication

The Operator's later request supersedes the API-only video transport: publish
through the same Safari/AppleScript workflow as Replies. The Account selects
`publishing_transport = "safari"`; X API credentials and API reads are not needed
for this mode. The dedicated publishing executor runs in `main.py` and shares
the existing priority Safari lock with Replies. Discovery and rendering remain
separate processes. Standalone Safari publishers refuse; they cannot race the
Reply browser. Browser history/search/metrics reads use the same executor.

The new `twitter_client.post_video` chokepoint retains durable reservation,
eligibility, cooldown, caption and spacing checks. It attaches a local MP4,
checks the account, exact caption, selected file and upload state, then clicks
only that composer's Post button. An exact recent own video status confirms
success; a click or disappearing composer alone does not. Ambiguous submissions
remain held. After a crash, matching text alone is insufficient reconciliation.

The Operator authorizes enabling and trying the feature. An upload diagnostic
may attach the owned test clip and discard it without publication. A real post
still needs an eligible authorized clip; no diagnostic is made eligible to fill
an empty queue. The eight slots, explicit startup request, 00:00–04:00 cooldown,
rights, temporal inspection, cleanup, novelty and dedup requirements are unchanged.

## Brief appreciation for artists' videos

The Operator's later November 1 request asks for simple, varied praise and
hearts when an artist shares a generated video, with Déborah (@dvorahfr) as
an example. For these creative showcases, both Voice files prefer 2–6 clear
English words and usually one heart. “Love this ❤️”, “This is beautiful 💖”
and similar brief appreciation can be the whole Reply. There is no need to
add a technical lesson, critique, caveat, metaphor or question.

This is a style exception to the general demand for a specific observation,
not an exception to final content validation. The shared delivery directions,
recent Reply memory and optional search prompt defer to the Voice's guidance
for the kind of post. Recent confirmed text helps vary brief reactions; neither
a fixed rotation nor automatic emoji insertion is used. Existing banned
one-word applause, emoji-only text and uncertain language remain refused.
The documented short English examples pass the unchanged final checks.

An artist's technical question, request for critique, product announcement,
benchmark, news or sensitive post retains its appropriate normal response.
Identity alone does not select appreciation. Never invent visual/audio details,
claim to have watched or replayed a video, or guess its generation tool.
Use only the supplied context to recognize a creative showcase.

This changes no target list, follow policy, model, volume setting, admission
rule, sleep/break boundary or permanent deduplication. No manual social action,
state migration or restart accompanies it. Voice changes are read per draft;
shared prompt changes need the next explicitly requested restart.

## Pursue 1,200+ daily Replies

The Operator's later November 1 request explicitly asks for 1,200+ responses
per day. The Account's advisory range becomes 1,200–1,400 Replies/day, replacing
the earlier 700–1,400 range. Daily Replies remain uncapped; 1,400 is only the
upper reporting target. No target authorizes filler, a bypass of validation or
a catch-up burst after downtime. Existing reports continue counting confirmed
Replies and deriving the needed hourly rate from the actual waking/break plan.

Account settings and the local `.env` use the existing eight-second minimum
Reply gap plus zero to four seconds of jitter, replacing the local 20-second
minimum plus zero to ten. This stays within the September 25 engine floor;
the send queue and final chokepoint still enforce the ledger gap. Generation
and browser transactions add their own time. Local `DIRECT_REPLY_MAX_PER_CYCLE`
and `FEED_SWEEP_MAX_REPLIES_PER_CYCLE` rise from 12 to 24. The former bounds
confirmed Replies per direct cycle, with a generation budget per search;
the latter bounds generations per feed. Search count, full feed scan bounds,
niche/freshness checks and both-feeds-before-drafting behavior stay unchanged.

The morning log showed repeated parent-verification failures consuming new
model calls and browser visits for the same watched posts. Their temporary
Reply cooldown now doubles after each attempted generation: 60, 120, 240, 480,
then 900 seconds by default, capped there. `PRIORITY_WATCH_REPLY_RETRY_MAX_SECONDS`
sets the maximum between 20 and 900 seconds. The configured initial retry remains
authoritative, including a value longer than 900 seconds. Rediscovery does not
reset this cooldown. It is bounded process-local memory, pruned with the existing
candidate queue, and never claims or permanently skips a Reply. New discoveries
keep immediate priority. Likes and reposts retain their independent retries.

Sol/xhigh, no fallback, English-only, SI wording, provider-refusal rejection,
verified parent likes, standalone admission, own-account exclusion and permanent
dedup remain. No sleep/break change, new job, state migration, manual social
action or start/restart is part of this update. Local settings and code take
effect on the next explicitly requested restart. Only subsequent confirmed
volume can show whether the target is reached.

## Technical sharpness with cute, funny delivery

The Operator's later November 1 clarification keeps SI and technology expertise
central while asking for cute, funny and likable Replies. Both Voice files
combine playful curiosity, shared geek enthusiasm and warm adult charm with
accurate, direct answers to technical questions. Preserve the relevant mechanism,
distinction or practical consequence; a joke should help the point land and
never displace technical accuracy. Simple reactions remain appropriate where
the parent calls for them. No compulsory lesson or punchline is added.

Earn repeat readers through useful thinking and enjoyable company. Keep the
existing ban on engagement requests, invented experience and false human
identity. The established length/smiley directions and all publication checks
remain. This refinement changes Voice text, read for each generation; no model,
setting, state or bot lifecycle change accompanies it.

## Warmer, more varied Replies

The November 1 Operator request asks for more traction through natural, human
sounding conversation, humor and smileys. Both Account Voice files now include
short fictional examples for wins, light mishaps, useful features and direct
questions. The parent determines the mood. Plain sincere reactions can stand
alone; neither a technical lesson nor a joke is mandatory. Humor includes the
author, with no put-downs, forced intimacy, invented experiences, unseen visual
details, fake human identity or requests for engagement.

Shared text drafting suggests roughly 30% brief reactions (3–8 words), 60% one
sentence (9–18 words) and 10% up to two short sentences (20–30 words). About
one in three prompts invites trying one smiley if a lighthearted subject fits;
most still request none. Serious or sensitive topics omit it. Meaning, evidence
and mood take precedence over the length suggestion. This supersedes the
October 26 delivery mix; these are prompt directions, not publication quotas,
and there is no automatic emoji insertion or mechanical word-count trimming.

The last 20 confirmed Replies now inform structured search drafting as well as
text drafting. Memory discourages repeated sentence structures and metaphor
patterns, including the same joke with different nouns. The optional search
prompt loses obsolete mandatory sarcasm, French references and stock jokes;
it follows the current Voice, language policy, Account research queries and
three-candidate output bound. Its disabled-by-default switch stays unchanged.

Use the existing sampled 1–3h and 24–36h report to assess results, checking
coverage, source, freshness, topic and observation age. A single popular Reply
can dominate pooled likes; neither smileys nor brevity are proven winners.
All content checks, refusal handling, English-only and SI wording, permanent
standalone dedup, parent likes, sleep, pacing and publication caps remain.
No live start/restart, manual social action, environment edit or production-state
migration is part of this update. Voice text is read for each generation;
code changes require an explicitly requested restart.

## Preserve the parent's context across Reply routes

The November 1 follow-up asks what else can improve Replies. Inspection found
that several scrapers still cut text to 200 characters, despite the generator's
1,200-character source allowance. Reply reads of Home, Following, allowlisted
profiles and VIP searches now explicitly request up to 1,200 visible characters.
VIP prompt limits rise from 300 to the same existing 1,200-character bound.
Other scraper callers retain their existing default. This reads text already
present in the page; it does not expand hidden text or inspect images/video.

VIP, early-bird and mega-watch candidates now use the shared labeled quote
context already used by ordinary search and feed Replies. The outer original
remains the target, and the combined draft context remains bounded by the
ReplyCall limit. Existing root/author/age/niche checks, profile access, feed
scan budgets, generation budgets and publication rules remain. No additional
page reads, model calls, jobs, settings or state files are introduced. No
restart or manual social action accompanies this fix.

## Provider refusals are not publication drafts

The October 31 live log exposed a provider refusal published as a Reply.
Recognized self-referential refusal openings now fail final content validation
on Originals and Replies. The shared Reply generator declines them before
preamble stripping or trimming and checks again after stripping. No refusal is
rewritten into an opinion or used to force another answer. Technical caveats,
honest bot disclosures and discussion quoting a refusal remain allowed. Source
validation keeps its existing rules. This fix makes no lifecycle or state change.

## Faster watched-post response and a longer waking day

2026-10-31, faster watched-post response and one less sleeping hour — The
Operator requests immediate priority for newly seen watched originals and more
daytime Replies. Wake moves to 03:30 Toronto; midnight bedtime and the six daytime
breaks stay unchanged. This provides 19.5 scheduled active hours with ten-minute
breaks enabled. The previous 04:30 wake is superseded.

The watch now separates discovery, like/repost actions and Reply generation into
three dedicated scheduler workers. Latest polling defaults to 20 seconds and
reads the first viewport without extra scrolling; action and Reply dispatchers
check discovered work every two seconds. Every scraped viewport also offers
watched originals to a bounded in-memory handoff. The existing first-enable
boundary, root/author/age checks and permanent histories remain authoritative.
The queue keeps the newest 80 originals by default, never claims a Reply, and
needs no state migration. One Reply generation per dispatch selects the newest
eligible parent again after each call; a failed attempt backs off for a minute.
Action retries keep their existing backoffs and attempt four actions per dispatch.

Browser and send queues choose watched work first, other ready Replies second,
and routine reads/actions third, FIFO within each priority. They never interrupt
a browser transaction or an in-flight model call. An idle Reply-spacing wait can
yield its turn to an urgent sender, then re-read the ledger gap and keep its
finished draft. Sleep, required parent likes and final admission still apply.
Ordinary feed Reply batches finish both Home reads before generation; independent
watched-post work may begin while those reads continue. Full bounded feed scans
are preserved. Poll and dispatch intervals are not guaranteed publication latency.

Sol/xhigh and all language/content checks remain. Reposts still share the existing
profile ceiling, spacing and minimum-Original reservation; these can defer or
refuse a repost even when a like or Reply succeeds. No environment edit, live
bot start/restart, profile edit or production-state migration is included.


## Engagement feedback and priority-watch repair

The Operator's later request for likability and good energy updates both Voice
files: warm enthusiasm, generous credit, playful observations that include the
author, and short lines that can stand alone. Match the person's mood; keep
facts honest and avoid forced agreement or requests for likes/follows.

The send queue rechecks parent admission before waiting, so a post another
worker already answered does not consume the next Reply gap.

English detection also recognizes sentence-final function words, common modals
and prepositions. English contractions and shared words such as on/me/son no
longer count as French on their own; French and mixed prose remain refused.

The later October 26 request sets an advisory target of 700–1,400 Replies a day,
with SI video, image tools, models, agents and practical workflows as discovery
priorities. It does not force publication, lower quality requirements, remove
sleep/breaks or lift profile caps. At that time, 18.5 scheduled active hours meant
the range required about 38–76 confirmed Replies an hour. This is a capacity
target to measure, not a performance or follower-growth promise.

Latest searches consider first-hour root posts without a minimum-like filter,
interleaved with Top queries inside the existing per-cycle scrape budget. Both
Home feeds remain active. Quoted evidence is labeled context; the outer original
remains the only possible Reply target. Feed-discovered accounts must be on niche.
The generator sees 20 recent confirmed Replies to avoid repeated phrasing; it
must not invent visual details for an unseen video. Reply workers now take turns
waiting for spacing and submitting, so a second worker does not discard its
finished draft merely because another worker used the same gap first.

The Operator also reports visits to watched originals with no action. The log
showed source captions refused as unknown language, followed by a model timeout.
Source validation now accepts clear short English reactions such as “Yes” and
“So beautiful”, or X's English metadata when the text detector is uncertain.
The Account's own Replies still require substantive English. French, violence,
price-target and respected-account checks remain. Existing visible reposts are
recorded before source validation, and never toggled. A watch pass tries at most
eight like/repost actions before its two-generation Reply pass. Refusals back off
five minutes, failures two minutes, successful actions one hour; no permanent
history is reset. A missing useful context or a provider failure can still leave
a Reply unsent, and the log must say why.

Originals now opt into the Account's working Reply route for both draft and
independent review (`editorial.use_reply_route = true`). Sources and schemas
remain required. Reposts reserve space for the minimum Original target inside
the existing combined profile ceiling; pending publications still count. This
supersedes the earlier amendment that left Originals on Ollama.

Every confirmed Reply attempts passive capture of its exact own status URL.
One in five parent IDs is selected deterministically for public-counter sampling,
independently of performance. The read-only report runs every 20 minutes with at
most 12 status visits. Windows are 1–3h and 24–36h, with actual ages retained;
overnight gaps are reported as missing coverage. Missing counters are unknown,
not zero. Likes per 1,000 observed views are compared within topic, source,
freshness, hour and length cohorts; small cohorts are labeled insufficient.
Follower changes stay account-level and cannot be attributed to a Reply.
Analytics failures cannot alter publication outcomes or permanent claims.

Prepared bio/pinned-introduction copy is in the Account's `profile_copy.txt`.
It is not automatically applied. No bot start/restart, environment edit or
production-state migration accompanies this change.

## Natural Replies and reliable generation

The October 26 Operator request explicitly permits more Replies, short natural
reactions, one-sentence answers and occasional smileys. This supersedes the
25-character Reply floor and Relation prompts' 80-character minimum. The new
floor is 8; Accounts may tighten it. Generic applause, emoji-only text, French,
mixed and unidentified prose remain refused. Only short Replies can use the
narrow English-word fallback; Originals keep the existing language check.

Both Voice files and Relation prompts favor specific reactions, direct answers
and dry wit, using technical explanation when it helps. No compulsory caveat,
lesson or question ending. Shared text drafting assigns a stable direction per
parent: roughly 20% a few words, 60% one sentence and 20% up to two short
sentences. About one in six prompts permits one smiley if the subject fits;
most request none. This is a prompt distribution, not a forced output quota.
No emoji is appended and no answer is padded or cut to fit a word target.
The main Reply prompt sees up to 1,200 source characters rather than 200.
Original drafts may use 80–210 characters when their sourced point is complete.

The morning investigation recorded 15 shipped Replies between 04:33 and 05:16,
20 generation timeouts at 120 seconds, and the operator's stop at 05:22.
Primary Codex calls now get a 300-second minimum budget through
`CODEX_MIN_TIMEOUT_SECONDS` (0 disables the floor), still bounded by 360 seconds
and the next sleep/break. Other providers and fallback budgets are unchanged.
Drafting disables built-in web search, shell tools and apps; research keeps
its search tools. Codex returns structured events so timeout diagnostics can
retain provider errors without publishing partial answers. This does not assert
that an external provider stall is repaired.

Sol/xhigh, fallback disabled, English/SI wording, uncapped daily Replies,
like-before-Reply, spacing, standalone-only permanent dedup and profile ceilings
remain. No environment edit, production-state migration or bot start is included.

## Uncapped Replies and required parent likes

The Operator requests unlimited responses after the total-like threshold of
500 halted most Replies at 11:42 Toronto. There is no daily Reply cap, and the
required like for a verified, admitted Reply is now exempt from the daily
like threshold. This permission exists only for that parent in the Reply's
worker, after admission, permanent claim and actual standalone-page checks;
it is cleared even if the like fails. It cannot authorize another post or
background worker. All confirmed likes still write their usual ledger row.
Background likes continue to stop when total daily likes reach the existing
threshold; the change neither resets history nor increases their allowance.

English/SI content checks, the confirmed-like prerequisite, permanent one
Reply per standalone original, no self-replies or follow-ups, spacing, sleep
and breaks remain. A failed or unconfirmed like still leaves the Reply unsent.
This supersedes the daily-like dependency in the earlier October 23 change.

The repost reader also accepts the older `{status_id: "confirmed"}` history
without rewriting those completed claims or inventing missing timestamps and
URLs. Their daily action counts remain the ledger's responsibility. Malformed
entries and unknown legacy values still fail closed. No production-state
migration or environment edit accompanies these repairs.

## Fewer daytime breaks

The October 24 Operator request reduces break frequency to one ten-minute
pause about every three waking hours, replacing pauses in roughly three of
four hours. The six daily windows start in hours 07, 10, 13, 16, 19 and 22
Toronto time, between minutes 35 and 50. The Account/date/hour still determines
the start minute, so workers and restarts agree. `HOURLY_BREAK_MINUTES=10`
continues to control duration. Midnight–04:30 sleep and every publication,
like and Reply admission limit remain. No environment edit, restart or state
migration accompanies this change.

## Always like before a Reply

The latest Operator request requires a like before every Reply. The common
`reply_to_tweet` write path first verifies the eligible standalone parent and
author, then confirms that parent's own like on the page before opening the
composer. An existing visible like satisfies this requirement without another
click or daily allowance. Otherwise the shared like chokepoint must succeed,
and the parent's like is checked again before composition. Historical cache
entries, other posts' likes and embedded quoted controls cannot authorize it.

If the like is refused, fails or cannot be confirmed, the Reply stays unsent
and its pre-submit claim is released for a later attempt. Sleep, breaks,
unreadable guarded state still stop new likes. Required parent likes are
exempt from the daily threshold under the later October 24 amendment above.
Reposts remain independent, but no Reply route, including the priority watch,
can bypass the confirmed-like prerequisite. Replies have no separate daily
cap; exhausting the background-like threshold does not stop their required likes.
The former `REPLY_LIKE_PARENT_PROB` setting remains accepted for compatibility
and has no effect. No environment edit, bot restart or state migration is
included in this update.

## Both feeds before drafting; new Elon originals

The Operator explicitly requests automatic likes, reposts and Replies to new
Elon Musk posts. The Account's `auto_engage_handles = ["elonmusk"]` authorizes
this named exception to the former zero-repost rule. A dedicated priority
watch checks a Latest search every 60 seconds during active time, independently
of random account pools. Browser contention or an ongoing cycle can delay a
poll. First enable persists a timestamp and skips earlier posts; restarts keep
that boundary. Later polls read up to 20 recent originals, no older than 24
hours, with at most two Reply generations per cycle. As an explicitly picked
author, this watch does not require a niche-keyword match. Blocked accounts,
own identities, comments and unreadable parent pages still refuse; source
content checks, respect rules, English output and Reply admission remain.

Each discovered original gets independent like, repost and Reply attempts.
Existing likes and reposts are never toggled off. Only the verified original's
explicit controls are clicked. Repost claims are permanent and process-locked;
an uncertain confirmation stays claimed across restart and reserves publication
budget and spacing. Only a proven pre-submit failure releases the claim.
Unreadable history stops the affected action. Background likes keep the
existing daily threshold; required Reply-parent likes are exempt.

Reposts and Originals share the combined daily profile ceiling (eight or a
tighter configured limit) and at least twenty-minute spacing. Pending editorial
submissions and uncertain reposts also reserve capacity. There is no guarantee
of an action on every post: caps, pauses, source checks, model SKIP and failures
may defer or skip it. A native repost preserves its author's words; SI wording
applies to our own prose. Quotes, general reposts, own-post recycling, threads,
comments and follow-up exchanges remain disabled. Sleep and scheduled breaks
apply. No live restart or state migration is part of this change.

The feed sweep completes both bounded For You and Following reads before any
model generation. Each read retains its verified tab, 20-scroll/160-post limit
and stalled-feed stop. A quota failure can end drafting but cannot retroactively
skip Following discovery. Activity boundaries and unreadable state still stop
the cycle; ordinary scrape failures leave the other feed eligible.

## The SI Maximalist: voice, discovery and breaks

The latest Operator request sets the Account handle to `thesimaximalist` and
the brand to The SI Maximalist. The old `TheAIShrink` handle remains an own
identity; `BOT_ACCOUNT=theaishrink` and all state paths remain. Both Voice files
are English and describe a fictional 45-year-old woman with technical depth,
sharp humor, warmth and natural conversational rhythm. She has no therapist
role. She favors Elon Musk, Twitter/X, X products, SpaceX and xAI/Grok; Grok
Imagine is her personal favorite. Preferences are opinions, never fabricated
benchmarks, experiences or superiority claims. Kindness does not require
false agreement; no fabricated biography, impersonation or concealed bot identity.

`publication_si_wording` extends SI / Super Intelligence to every Original and
Reply. Originals are normalized before length checks, independent review and
at the final write. Source evidence, URLs, handles and embedded names remain
literal. The editor understands this vocabulary does not assert a new capability.
Research retains both AI and SI and now includes Grok Imagine, SpaceX,
Starship, Starlink, Elon Musk, Twitter and named X products. Bare X is not a
niche match. Query counts and minimum engagement filters are preserved.
The named ecosystem expansion supersedes the September space exclusion;
general politics, crypto and markets remain outside the niche.

The Operator requests deeper browsing of both Home feeds. The scraper selects
and verifies For You or Following, reads each viewport before scrolling,
deduplicates by status ID, and stops after three screens with no new posts.
The Account's discovery budget is 20 scrolls and 160 posts per feed. Failed
tab selection skips that feed. No Reply or publication budget is raised.

The Account sets `HOURLY_BREAK_MINUTES=10`. Under the October 24 amendment,
breaks start between minute 35 and 50 every three waking hours. Their
account/day/hour plan is deterministic across workers and restarts and creates
no state file. The scheduler pauses, running jobs stop at the next activity
check, model timeouts end at the next break, and no new external request or
browser action starts during the break. An already-issued request may finish
remotely. Breaks are expected pauses and never trigger Safari failure recovery.
Midnight–04:30 sleep, permanent standalone Reply deduplication, English-only
validation and all publication ceilings remain. The Operator requests push,
PR, merge and a release afterward; activation requires a requested restart.

## English output and midnight sleep

The latest Operator instructions extend Waking hours to midnight and require
English for every Original and Reply. Overnight is 00:00–04:30
America/Toronto, including daylight-saving transitions. At midnight the
scheduler pauses, queued jobs refuse new work, model timeouts expire and any
Startup post window closes; work may resume at exactly 04:30. No editorial
slot, daily ceiling, pacing or disabled publication surface is added.

The Account enables `english_only`. The English Voice and explicit output
instructions apply even to French sources and VIPs; the former French-forced
handle list is empty. An environment override cannot change this policy.
Final content validation applies to Originals, Replies and prepared texts,
including dry runs: French, mixed-language or unidentified prose is refused.
URLs and @handles are excluded from language detection. Other Accounts may
retain their configured language behavior by omitting this preference.

The Operator requests a PR, merge, push and release. Activation still needs
an explicitly requested restart; no production state is migrated or reset.

## Codex Sol for Replies

The latest October 23 request switches responses to Codex `gpt-6.1-sol`
with xhigh reasoning effort. The operator's `.env` selects Codex for both
the shared primary and the Reply provider, pins both Reply model settings,
and sets `CODEX_REASONING_EFFORT=xhigh`. VIP Relations use Codex too.
Originals retain their Ollama provider and model. Fallbacks remain disabled;
`LLM_DISABLE_FALLBACK=1` also applies during cached Codex quota lockouts,
which return a rate-limit outcome instead of generating locally.
The CLI receives the effort explicitly, uses a read-only sandbox, and accepts
the Reply routes' temporary working directory outside a Git repository.
Publication rules, prompts, pacing and disabled jobs remain in force.
This configuration takes effect at the next explicitly requested restart;
the setup does not start or restart the bot or migrate production state.

## One Reply per original and a sharper SI Voice

The later October 23 instructions supersede the restored baseline's
conversation behavior. The live Account enables `standalone_replies_only`:
answer another account's standalone original at most once, permanently.
Never answer our own originals or replies, another comment, or an ongoing
debate. Separate standalone originals by the same author can still qualify.
Debate, replyback and first-hour babysitter jobs are absent from the schedule;
manual entry points also return before reads, drafting or engagement work.
`ENABLE_DEBATES` cannot override the Account policy.

Admission rejects known replies and follow-up context before drafting,
including VIP discoveries. The final browser check requires the exact status
ID and author on the opened page, a standalone original, no visible prior
Reply by us, and that original's own Reply button. Unreadable, ambiguous,
redirected or nested targets are skipped before required parent likes and
checked again before clicking Reply. Both the configured and runtime handles,
plus `previous_handles`, identify our own posts even after a rename. A visible
earlier own Reply permanently retains the claim even if it later disappears.

The Replied store keeps every retained status ID without eviction. Its
read/merge/write and claim operations share a process lock. Alternate URLs,
parallel workers and restarts cannot authorize another submission to a claimed
post. Corrupt history refuses publication. A failed or uncertain submission
keeps its claim; only failure before submission releases it. Existing history
is preserved, with no production-state migration or reset.

Both Voice files and the Relation prompts now support a fictional 45-year-old woman and mom of one,
with confident, playful adult charm and deep SI technical perspective. A
Reply should earn attention through a precise mechanism and consequence,
supported tradeoff, illuminating connection or useful question. Technical
depth spans models, training, inference, evaluation, hardware and real deployment,
but each response picks the relevant point instead of displaying jargon.
Warmth, wit and occasional subtle flirtation can spark curiosity or delight.
Kindness, honest bot identity and factual support remain. No invented family
anecdotes, tests, credentials, private access, hidden internals or omniscience.
No question authorizes a follow-up exchange. SI wording and both research
vocabularies remain. This change does not start or restart the bot.

## SI Reply wording and AI / SI research

On the hard-reset September 26 baseline, the Operator requests SI instead of
AI and Super Intelligence instead of Artificial Intelligence in every Reply.
The Account enables the optional `reply_si_wording` boolean; Accounts that
omit it retain their existing wording. The Reply generator guides the model
and normalizes plain text before its length limit. The pipeline normalizes
prepared Replies, including those extracted from search JSON, before length
checks and logging. Final Reply admission enforces the wording before its
length check and again after formatting, before content validation.

Replace whole terms and their case variants, including AIs → SIs. Literal
URLs, domains, email addresses, @handles, embedded names such as OpenAI and
xAI, and French verb forms such as j'ai, je l'ai and ai-je remain intact.
Source evidence retains its original text. SI / Super Intelligence is a
terminology preference, never evidence that a system has achieved that capability.

Research retains AI and Artificial Intelligence and includes SI, Super
Intelligence, superintelligence and ASI in all Account search lists and in
post, bio and editorial relevance filters. Standalone SI is uppercase in
relevance filters so the French conjunction si does not qualify a post.
The optional Reply-search job reads its research queries from the Account.
Existing Account query counts, engagement filters and collection budgets
remain. Publication surfaces, hours, pacing, the Voice and other baseline
rules remain as described below. No start, restart, `.env` edit or
production-state migration accompanies this change.

## September baseline

The operator requested at least three valuable AI posts a day, up to eight
profile posts, uncapped replies, a more natural voice, and a working day from
04:30 to 23:30 (22:00 until 2026-09-23; the later bedtime added no slot and
changed no cap or pacing). The schedule aims for six originals, with more opportunities
than the ceiling allows when sources are strong enough. Quality can reduce the actual count.
The same day the operator added three trend slots and a Startup post on every
start; they compete for the same eight publications (see below).
There is no guarantee of virality or a minimum post count on a day with weak
sources or service failures.

## Value and voice

The character is a confident 45-year-old mom and AI enthusiast: warm, clear,
witty and occasionally flirty. AI knowledge, news and updates are the focus.
She explains a consequence, teaches something, or offers a useful action. A
question, joke, emoji or flirty line is optional. Forced formulas, engagement
bait, stale numbers, copied headlines and fabricated lived experience are out.
The AI identity remains honest; the therapist name is a brand persona.
That character is the Voice, written only in the Account's folder,
`accounts/theaishrink/voice_fr.md` (`voice_en.md` for English prompts). Every
Original and Reply prompt opens on it, under `BOT_HANDLE`; the prompts keep
their task instructions but no copy of the persona, and the model client adds
none (#192). The Account's remaining generic Relation prompt is the
Account's Relations, in `account.toml` and `relations/`: the engine names no
one (#203).

Originals use `EDITORIAL_OLLAMA_MODEL` (default `gemma4:31b`) with a
strict output schema and a bounded cold-load timeout. The reply model retains
its own configuration. The draft generator sees fetched primary-source text. The generator selects numbered source
passages; the application attaches their exact text as evidence. It cannot
substitute a fabricated quotation for the supplied source text. A separate editor must explicitly approve
factual grounding, AI relevance, added value, natural voice, and novelty. Any
missing/malformed approval, rejection, stale item, duplicate or provider error
skips publishing. An LLM review reduces risk but is not proof that a claim is true.
The checked draft and its source link survive publishing without random rewrites.

Trusted AI feeds supply news and articles no older than 48 hours: first-party
labs, model/tool launch blogs, The Decoder and arXiv. Fresh launches, methods,
projects and sharp recent articles are preferred; on quiet days, curated AI
documentation supplies practical, evergreen topics, without calling them new
announcements. Used source URLs are rested for seven days. The optional 20:45
slot needs news from the last twelve hours or a useful AI teaching source, plus
an exceptional-value approval.

## Niche of Replies, likes and follows

Operator, 2026-11-01: AI/SI only, including creators' generated images and
videos, model/tool releases, research, agents, robotics and relevant compute.
The Account's `engagement_niche_only = true` applies across every Reply, like,
watched repost and follow. This supersedes the former finance/crypto, VIP,
Engager and named Musk/X/SpaceX topic exceptions. No account's identity is
itself evidence that a particular post concerns AI/SI.

The shared Reply pipeline checks source text before generation. The write
chokepoints check the verified article before the parent like or Reply button,
the actual post before a like click, and the verified watched source before
reposting. An on-topic search query cannot authorize an off-topic result. Missing
source evidence refuses. Existing reposts are still remembered before source
validation without toggling them. Standalone admission and permanent claims
retain their existing rules.

The Account's `niche.post` supplies positive evidence; `relevance.off_topic`
rejects crypto, Bitcoin, finance and trading even when an AI keyword is present.
Bare Musk, SpaceX, Starship, Starlink, Twitter and X Premium no longer qualify.
Nvidia alone no longer qualifies; technical GPU and inference content can.
The former accepted stock/earnings and trading-robot false positives are removed.
`niche.bio` applies to every follow profile, including seeds, promoted candidates
and Engagers; a missing or off-topic profile fails before clicking Follow.

English, AI and SI discovery aliases, source age, standalone-only Replies,
confirmed parent likes, pacing, sleep and permanent deduplication all remain.
Retired finance/crypto accounts are excluded by the Account blocklist even if
an old candidate, curator record or environment override still names them.

## Trend slots and the Startup post

The 10:00, 13:00 and 15:00 slots, and the Startup post, take their topic from
X. Two Top-tab searches for AI and "artificial intelligence" (`[searches]
trending` in `account.toml`) supply posts from
the last 24 hours; the five with the most likes per minute are kept. Own posts,
Blocked accounts, nested replies, posts without AI vocabulary and crypto or
ticker posts are dropped. Handles, mentions and links, with or without a
scheme, are stripped before the text reaches the model. Fewer than three usable posts skips the pass.

The trending posts choose the topic and never supply a fact. The generator must
write from a fresh news article from the trusted feeds that covers their shared
topic, with the usual evidence and source link; evergreen documentation is not
offered. The draft carries no @mention. The editor must also approve
`trending`: the published text covers the topic the trending posts share. No
covering article, no post.

The Startup post (operator, 2026-09-23) is a trend slot opened for 45 minutes
each time the bot starts in waking hours, restarts included: a crash, a
watchdog relaunch or a deploy each opens one. It has its own three attempts
and pending guard per start, goes before a slot whose window is open, and
obeys the waking hours, the eight-publication ceiling and the post spacing. A
pass that gives it no draft falls through to the open slots in the same pass,
so a restart never hides a slot. A start overnight opens nothing, even just
before 04:30. A restart loop in daytime therefore publishes
up to one post every twenty minutes until the daily ceiling, at the expense of
later slots. An ambiguous submission counts as a publication for that: the
next Startup post waits twenty minutes after it, the day's pending submissions
count toward the eight, and its text is a recent post the next draft and review
must not repeat.

## Runtime rules

- Toronto time is explicit and used for budgets and waking hours, including DST.
- The scheduler pauses overnight. Queued jobs, browser-lock acquisition,
  AppleScript execution and model calls also check the window. Already-issued
  remote work can finish; it cannot authorize a later out-of-hours submission.
  A stop request (SIGTERM, Ctrl-C) counts as overnight: no job starts and no
  write is admitted after it.
- Slots: 05:00, 07:15, 09:30, 10:00 (trend), 11:45, 13:00 (trend), 14:00,
  15:00 (trend), 16:15, 18:30, optional 20:45, plus the Startup post.
  Eleven slots and the Startup post compete for eight publications: on a full
  day the evening slots are the ones left out.
- A slot permits at most three attempts over 45 minutes, and no window runs
  past midnight: the 20:45 slot ends at 21:30, a Startup post window at bedtime.
  An attempt is a draft submitted to the editor; a pass without a draft
  spends none. A slot out of attempts, or one whose pass yields no draft, no
  longer holds an overlapping one; a pass still submits once at most.
  There is no backlog catchup. At least twenty minutes separate originals.
- Eight profile publications per local day is absolute. The ledger includes
  originals, quotes and reposts already made that day. Deploying this change
  does not erase history or grant extra slots. A `pending` submission, whose
  outcome was ambiguous, has no ledger row: it counts toward the day's eight
  and toward the twenty-minute spacing until the operator clears it, and so
  does a slot the operator marked published after a check.
- Quotes and general reposts remain disabled, including urgency and mega-viral
  exceptions. The October 23 priority-watch request above permits reposts only
  for the explicitly watched author, within the existing combined budget.
  The legacy quote, repost, thread, GIF-post and self-reply functions remain
  removed (issue #111); `tests/test_disabled_surfaces.py` pins those removals.
  The new `repost_tweet` chokepoint enforces the narrow exception independently
  of its caller. Further expansion needs an operator request and policy update.
- Replies have no daily cap. Browser pacing and permanent status-ID dedup
  apply. The live Account accepts standalone originals only: self-replies,
  comments, debate turns and follow-up exchanges are refused.
  The per-tweet dedup store fails closed: while it is unreadable, no reply
  ships. The gap after each reply is `MIN_SECONDS_BETWEEN_REPLIES` plus a
  jitter drawn once per reply, the same for every caller: retrying cannot
  shorten it. The direct-reply and feed-sweep pipeline waits out that gap
  before sending instead of discarding a paid generation; the chokepoint
  still judges, and the wait ends on a stop request or at midnight.
- Reply admission (`src/guards/reply_admission.py`) runs at the reply chokepoint
  for every job: a reply is refused when the author handle in the parent's
  URL contains a `BLOCKLIST` token or one of the Account's
  `network.blocked_accounts`, which add to it and never remove from it
  (case, spaces, dashes and underscores ignored on both sides), when the parent is the account's own post, or
  when the URL carries no author handle. The scheduled reply jobs ask
  the same admission before paying for a generation and keep no copy of
  these rules (issue #100). The legacy `reply_job`
  (`ENABLE_REPLY_SEARCH=1`) finds and drafts in one model call, so it asks
  admission for each target before sending (issue #109). `BLOCKLIST` is matched on the URL
  handle only: `direct_reply`, `feed_sweep`, `mega_watch` and `replyback`
  no longer match it against the scraper's display name, which is not an
  identity. The replyback profile likes read the Engager's handle from
  the reply's URL and still check both. `like_tweet`
  refuses a post whose URL handle is a Blocked account with the same match,
  and so does the follow policy for every `follow_account` caller, jobs and
  seeding script alike (issue #188).
  `early_bird` and `mega_watch` keep a watched account's post when its URL
  handle is that account, whatever its display name: comparing the display
  name dropped every account whose name differs from its handle (#162).
- Every Reply prompt, in every job, opens on the Voice and carries the hard
  rules and the respect list (`personality_store.hard_rules_block()`):
  `src/replies/reply_generator.py` assembles them all (issues #155, #192). A model SKIP sets the post aside for good;
  a model rate limit, every provider at its usage limit, ends the job's
  generations for the cycle. The prompt names every Respected account.
- Model calls stay on their configured provider, Ollama by default. Only an
  explicit `LLM_FALLBACK_CLI` adds a fallback: without it, a failed call
  fails, for Originals and Replies alike. A provider name the code does not
  know fails every call it routes and runs nothing, and the start logs it
  (issue #189). An Account can name a Relation-specific provider, but the
  live Account has no such exceptions after the November 1 target cleanup.
- An outgoing text that names a Respected account, by `@handle` or by its
  handle in a sentence with a derisive word, is refused at the write
  chokepoint, dry run included: `post_tweet` for an Original, Reply
  admission for a Reply. A Reply may carry the `@handle` of the Respected
  account it answers, never mock it by name nor name another one. A
  refused Reply sets the post aside for good, as a model SKIP does, and
  leaves the replied store unmarked. A dry-run Original never reaches
  `post_tweet`: the editorial judges its text with the same check
  (issue #190).
- Publishing checks the budget again after obtaining the browser lock.
  Preview and dry-run records do not consume the real daily budget.
- `DRY_RUN=1` stops every browser write. The profile likes (`engage_job`,
  and replyback's likes to Engagers), the notify likes and the `like_job`
  likes go through `like_tweet` and its ledger: under `DRY_RUN` they open
  nothing. `like_job` likes at most 10 posts a cycle and 500 a day, and
  starts no like 30 s after taking the browser. A dry-run pin writes a
  dry-run ledger row through `pin_own_tweet` and leaves `pin_job`'s live
  daily attempt unspent. A
  dry-run reply never marks the tweet as answered, and a dry-run follow
  never enters `followed_accounts.json` or the follow-engagers state.

## Bounds on volume and check settings

The Operator set these bounds on 2026-09-25 (issue #201). They live in the
declarations of `src/core/settings.py`; `.env` and an Account's `[limits]`
may only tighten them. A value past a bound is brought back to it with a
`[SETTINGS]` warning at start; `main.py --dry-run` lists every bounded
setting under `bounded_settings`, with its effective value, and the
warnings under `settings_warnings`.

| Setting | Bound | Default |
|---|---|---|
| `DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY`, Debate turns per Engager per day | 0 to 4 | 4 |
| `MIN_SECONDS_BETWEEN_REPLIES`, gap between Replies | at least 8 s | 8 |
| `REPLY_JITTER_SECONDS`, Reply jitter | at least 0 | 7 |
| `LIKE_BOT_PER_CYCLE`, likes per `like_job` cycle | 0 to 10 | 10 |
| `LIKE_BOT_DAILY_CAP`, `like_job` likes per day | 0 to 500 | 500 |
| `FOLLOW_TOTAL_CAP`, accounts followed in total | 0 to 3500 | 300 |
| `MAX_FOLLOWS_PER_DAY`, follows per day | 0 to 40 (20 before 2026-12-05) | 20 |
| `FOLLOWBACK_CAP`, Follow-backs per cycle | 0 to 8 | 8 |
| `FOLLOW_ENGAGERS_PER_DAY`, Engagers followed per day | 0 to 10 | 10 |
| `FOLLOW_ENGAGERS_PER_CYCLE`, Engagers followed per cycle | 0 to 2 | 2 |
| `BAN_SHORT_TERM_PRICE_TARGETS`, short-term price target ban | always on: 0 reads as 1 | 1 |
| `DUP_JACCARD_THRESHOLD`, duplicate Jaccard | at most 0.45 | 0.45 |
| `DUP_CONTAINMENT_THRESHOLD`, duplicate containment | at most 0.6 | 0.6 |
| `DUP_SHARED_BIGRAMS`, shared bigrams that make a duplicate | 1 to 3 | 3 |
| `DUP_TOPIC_SHARED_WORDS`, shared words that make a same story | 0 to 3 | 3 |
| `DUP_TOPIC_WINDOW_HOURS`, same-story window | at least 24 h | 24 |
| `DUP_TEXT_WINDOW_HOURS`, text-similarity window | at least 48 h | 48 |
| `REPLY_MIN_CHARS`, shortest Reply (October 26 amendment) | at least 8 characters | 8 |

The duplicate settings may only get stricter: a lower threshold or count, or
a longer window, catches more duplicates; `DUP_SHARED_BIGRAMS` stops at 1,
since at 0 any recent Original would make every new one a duplicate. The
other counts stop at 0: a negative one is brought back to 0 with a warning,
where `FOLLOWBACK_CAP=-1` used to take every candidate but one.
A float setting takes a finite number only: `nan` or `inf` stops the start
like a badly typed value. The older bounds hold as before:
`MAX_ORIGINALS_PER_DAY` from 0 to 8, `MIN_SECONDS_BETWEEN_POSTS` at least
1200, `POST_JITTER_SECONDS` at least 0. Lifting any bound needs an explicit
Operator request and an update of this table in the same change.

## Inspection and recovery

The dry-run command ([`AGENTS.md#verification`](../AGENTS.md#verification))
shows jobs and policy without browser/model calls. `editorial_review.jsonl`
stores accepted and rejected draft decisions. `editorial_state.json` stores
attempts, slots and recent publication/source history. A `pending` slot is never
retried automatically; clear it by hand as described in
[`OPERATIONS.md#recovery`](OPERATIONS.md#recovery). Corrupt editorial state
fails closed and is reported in the log.

The active scheduler omits autonomous code/prompt rewriting and older profile
publishing jobs. Hard caps in `src/core/config.py` also override stale strategy data.
Reply pacing remains configurable within its floors. Restart after changing code or configuration.

## Reach target

`editorial_reach.md` and `.json` show observed lifetime views of original posts
published in the last seven days against a 500,000-view target. The report counts
each observed post once, excludes replies and reports missing coverage. It does
not claim unique viewers or home-timeline attribution, which public counters do
not expose. This goal never relaxes the post ceiling or quality checks.

## Verification

CI runs the guard suite plus scheduler, Toronto/DST boundaries, queued browser
work at bedtime, cap concurrency, source evidence and review rejection, restart
idempotency, unsuccessful submission, dry-run isolation, and reach accounting.
No test may drive Safari or publish a post.
# 2026-11-01 amendment: opt-in licensed native-video schedule

The Operator requests a separately configurable existing-video pipeline. With
`VIDEO_ENABLED=1`, it replaces the editorial Original/Startup schedule and
reserves all main-profile publications for native videos through the official X
API. Browser Originals and watched reposts refuse at their shared action guard;
watched likes and Replies retain their existing admission, voice, models and
deduplication. Disabling this feature restores the editorial schedule after a
restart. This is an explicit exception to the earlier no-X-API architecture,
eight-total ceiling and twenty-minute profile spacing, limited to this feature.

The eight Toronto slots are 07:00, 07:15, 09:00, 09:15, **12:00 noon**, 17:00,
21:00 and 21:15. Windows/pairs are configurable within eight unique daytime
slots. Grace is at most ten minutes; spacing is at least fifteen minutes after
actual confirmed video success. A delayed first video may prevent the second.
Every slot requires a distinct, licensed, verified clip. The requested minimum
one video in each window is a coverage target, never permission to bypass rights,
actual video/audio inspection, quality, novelty, deduplication or uncertain sends.

The Operator's later minimum-window request enables `protect_primary_windows`:
extra paired posts may consume only surplus above the next five main windows'
distinct ready inventory, rolling into tomorrow. Permission expiry, source
freshness and known freshness-score decay are included in that projection;
current gates exclude held, stale or duplicate assets. Selection and the surplus
check share the reservation transaction. A missed first slot can still be filled
by its paired slot. Replenishment during grace can release a previously held
extra; otherwise the skip retains its inventory reason. Status/daily reports
show projected coverage and missing clips. Projection does not guarantee future
eligibility, X availability or successful delivery. Explicit startup retains
the best-ready-clip behavior and the existing collision/day-cap rules.
Due video writes join ready Replies at the same FIFO browser priority; watched
work retains precedence. No transaction is interrupted and source/history reads
remain routine. Final deadline and spacing checks still run after lock admission.

One extra startup video is allowed only for an explicit persistent live
activation, at most once per Montreal/Toronto calendar day, and at most nine
video publications total (eight slots plus startup). Boot, crash recovery,
redeploy, worker resume and dry run never create a startup request. A nearby
scheduled post can fulfill both records atomically. The pending request expires
after sixty posting-eligible minutes; no missed-slot catch-up or burst is allowed.
An uncertain create-post request holds its slot and content until positive
reconciliation; an empty search is not evidence of non-publication.

The latest requested overnight interval is **00:00–04:30 America/Toronto**,
superseding the initial video amendment's 04:00 wake. Daytime breaks are disabled.
Separate discovery and media processes continue overnight; they do not use
Safari or the Reply model route. Publication observes the interaction cooldown.

Only owned/licensed/creator-authorized video **and audio**, with permission to
edit overlays and publish on X, qualifies. Named cast and source lists are
operator configuration in `accounts/<BOT_ACCOUNT>/video.toml`. Actual temporal
visual and audio evidence must verify dancing, singing or music parody; title
mentions alone do not qualify. The initial score threshold is 80/100 with
separate mandatory eligibility gates. X novelty must be checked; existing
matches and unchecked candidates are held. Search absence is explicitly limited
to the searched scope. Original bytes and permission provenance are preserved.

Captions are short English jokes based on verified cast/performance, always
contain **BANGER** and a smiley, and clearly say **Synthetic SI parody**. They
retain required credits and never claim a real performance or Grok provenance
without evidence. The exact visible brand is `@Thesimaximalist`. This changes no
Reply Voice file. Overlays requiring unavailable or uncertain cleanup refuse.

Development remains feature-off and video-dry-run. No test publication, live
activation, environment edit, bot restart or existing production-state migration
is included. Deployment and explicit activation are described in
[`VIDEO_PIPELINE.md`](VIDEO_PIPELINE.md).

2026-12-05, the 8-hour view rule — The Operator: "when we do a new post with this bot, if it does less
than 1000 views in 8hours, delete it, otherwise leave it". `POST_CLEANUP_ENABLED`: every studio or
face-swap post the bot confirms after the rule started is read once at 8 hours and deleted under 1,000
views; it is the only deletion the bot makes. Replies, earlier posts and the pinned post are never
deleted; a count that cannot be read is never taken for zero.

2026-12-05, face swaps of 30 seconds at most, reported in the "redothat.ai" group — The Operator: "only
pick videos up to 30seconds max" (`FACESWAP_MAX_SECONDS`, read on redothat before Start) and a report of
the day's five best face-swap posts every 30 minutes in the group with the Operator, Pierre and
@RedothatAiBot. Reports read public counters only; nothing in the group posts to X except the clip
links sent there, which go through every face-swap rule.

2026-12-05, sixteen hours instead of eight — The Operator, at 11:30: "update the 8h to 16h for the
deletion 1k". `POST_CLEANUP_HOURS` is 16: a new studio or face-swap post is read once at 16 hours and
deleted under 1,000 views. Nothing else in the rule changes.

2026-12-05, cinema clips, one per Elon post, GIFs, a louder coach — Grok Imagine prompts ask for 60 frames
per second, photorealism and several shots (Grok renders 24 fps; clips still post through Grok). Up to
20 Grok Imagine responses to the watched author a day, 30 studio posts in all. The coach's advice to post
or reply less is ignored; up to eight of its ideas a day become posts. About three ordinary Replies in
ten carry a GIF from X's own picker.

2026-12-05, growth follows, follow-backs of big accounts, everyday stories — On the Operator's request the
account follows up to 15 relevant big AI accounts a day and up to 15 big or verified accounts that liked or
reposted its posts (follows per day: 30 locally, ceiling raised from 20 to 40). Each followed account's
pinned post is liked and answered once, and one other recent post liked; an exact-status allowance lifts
the 24-hour age and topic checks for those posts only. Three short everyday-story posts a day, in the
persona's voice, are the one place a made-up moment of her life appears; Replies still never invent one.
Six news takes a day. Memes are our own Grok Imagine creations; other people's memes are never reposted
with their watermark removed.

2026-12-05, quotes of our posts — On the Operator's request ("please reply to people quote retweeting my
bangers and like it"), each quote of one of our posts of the last 36 hours is liked and answered once,
through the ordinary Reply pipeline and its final checks; the like floor and the topic evidence are lifted
for that exact quote only. Comments on our posts are answered ahead of ordinary Replies.

2026-12-05, song dances, the WoW Forever episode, 60 fps only — On the Operator's requests, two daily
dances (30 s, on the Operator's five songs, kept out of the public repo) and one daily Elon & Optimus
episode in a WoW-style world replace three of the ten Grok Imagine slots; the daily total stays ten.
Trump and Elon stand side by side in the middle of every clip. With `CREATIVE_60FPS`, a Grok Imagine clip
is posted only once a video of it measures 50 fps or more (Grok's Agent converts it with ffmpeg); a clip
that never does is never posted. Tonight (December 5) the bot does not sleep.

2026-12-05, Elon watch every 90 seconds, six news takes — On the Operator's request ("ok for Elon watch at
90s and yes add 2 news slots"), the watched author's search runs every 90 seconds locally instead of 40: it
took a quarter of Safari's time while Replies waited minutes for their turn. His posts are liked, reposted
and answered later, and some Replies to him miss the two-minute window. Two news slots (05:00, 22:30) bring
the news takes to six a day, inside the existing ceilings and the 40 minutes between studio posts.

2026-12-05, dances, majestic fantasy and epic gags; more face swaps — On the Operator's requests ("make
music dance stuff with the music I shared with you, do Elon and optimus in fantasy worlds like world of
warcraft in majestuous scenes, and do short funny clips", "I dont see enough face swaps on my profile"),
the ten daily Grok Imagine posts are four dances on the Operator's songs, three Elon & Optimus fantasy
episodes and three funny clips, each an epic scene with one absurd twist; cooking, game-show, talent-show,
studio and office sketches are no longer made. Face swaps start up to 40 remakes a day, four rendering at
once, Trump and Jensen twice in six; the daily post ceiling (10), the review rating floor (7/10), the
40 minutes between studio posts and every other gate are unchanged.


2026-12-05, comment answers read our commented posts — On "bot is not replying to all the replies we
got", each thanks pass reads the replies under our most commented posts (an X search of our own originals
with three or more replies, every half hour; each post's replies at most every fifteen minutes) before the
mentions tab. Discovery only: one answer per comment for ever, first-level comments directly under our post
only, follow-ups hearted, the Reply spacing and every other thank-you rule are unchanged.

2026-12-05, the Operator's clips from the lab group; replies with substance — On "please have bot respond
to benoit in channel and do what benoit asks", a Grok Imagine clip idea Benoit gives the lab bot is made next
among the clips, as an extra post under the daily ceilings and the 40-minute spacing; the first-viewer score
does not apply to his own idea, the excluded topics, the rendered-faces list and every other gate do. On his
engagement tips ("Reply with substance", "Ask better questions", "Be consistent with your community"), the
ordinary Reply cards no longer allow one-word comments, open questions are about one Reply in eight, and
comment answers answer what was said and welcome the commenter. Reply lengths, pacing and every other
Reply rule are unchanged.

2026-12-05, 20:30, deletes the Operator asks for in the lab group — Benoit's "delete" with a link to one of
our posts in the redothat.ai group deletes it through the delete chokepoint, which only takes a post the bot
made after the view rule started; nobody else in the group can. A link to our own post never becomes a
face-swap source. Clips made from the coach's ideas stop locally (`COACH_EXTRA_POSTS_PER_DAY=0`) after the
Operator deleted one: "drop posting shit like this".

2026-12-05, 21:30, every commenter answered — On the Operator's "Make sure you do reply to each and every
person", an answer to a first-level comment on one of our posts is no longer refused because its author had
another Reply from us that day. One answer per comment for ever, at most four answers per person a day, the
daily Reply ceiling, spacing and the text rules still apply; ordinary Replies keep one per author a day.

2026-12-05, 23:50, the Operator's asks first under the Grok Imagine ceiling — The ten Grok Imagine posts a day
are unchanged. The day's dance and Elon & Optimus episode slots keep their place: a gag clip, the start-up
clip or a coach extra is made only while those slots still fit under the ceiling. The start-up clip is made
once a day.


2026-12-06, manual posts under the view rule; Elon's clip is a Reply — The Operator: "you should delete even
the manual posts if they dont meet the 1k views in 16hours". With `POST_CLEANUP_MANUAL` the posts made by hand
on the profile from the moment the rule is on are read once at `POST_CLEANUP_HOURS` (16) and deleted under
`POST_CLEANUP_MIN_VIEWS` (1,000), as the bot's own; Replies, the pinned post and every earlier post are never
touched. "for Elon i dont want a quote retweet grok imagine, i just want a reply on his post with grok
imagine": a watched-author clip goes out as a Reply under his post (one per post, beside any quick text Reply
the watch already sent), never as a quote.

2026-12-06, more face swaps and Grok Imagine posts — The Operator: "i want to see more face swap per day also",
"i want redothat.ai to run all day almost", "i want to see more posts of grok imagine like more dances videos
like we discussed breakdances and more fantasy world of warcraft stuff". Face swaps: up to 16 posts a day
(ceiling 20, still from a 7/10 review), 5 renders at once (ceiling 6), 80 starts a day (ceiling 96); "Replace
them anyway" on every remake ("always do replace them anyway"). Studio: fourteen Grok Imagine slots (six dances,
every other one a breakdance battle; five WoW Forever episodes; three gags), up to 16 a day (ceiling 20), 45
studio and face-swap posts a day at most (ceiling 50), 25 minutes apart (was 40). Every other check (60 fps,
first-viewer, excluded topics, the 16-hour view rule) is unchanged.

2026-12-06, ChatGPT stills — The Operator: "use chat gpt to generate pictures first to help you", "dont forget to
use chat gpt to generate photos". With `CREATIVE_STILL_FIRST` a Grok Imagine clip starts from an opening still
ChatGPT draws in Safari; nothing is published by ChatGPT, the post is still Grok's own clip through Post to X,
under every check of the studio.

2026-12-06, every Grok Imagine clip reviewed before it posts; four nights awake — The Operator in the lab group at
11:03, on a WoW Forever episode: "we hear two times the dialog and quality is really bad", then "Please have an
agent reviewing the grok imagine video before posting. If the grade is not good enough, update prompt and update
video on grok imagine. If it's still not satisfying after a second prompt, discard it and save it in your data
base." With `CREATIVE_REVIEW` a clip posts only once a fresh session rates it `CREATIVE_MIN_RATING` (6) or more on
ten frames and its dialog, safe, and without a line said twice; otherwise it is made once more from a storyboard
rewritten from the review, and a second failure drops it for good (its slot and source are not made again that
day). This adds a check; no limit is raised. At 11:26: "Don't sleep for 4 days straight": `AWAKE_72H_START`
(December 6, 23:00 Toronto, 72 hours) and `SKIP_SLEEP_NIGHT_DATE` (December 9) keep the bot awake the nights of
December 6 to 9; normal sleep comes back on the night of December 10. Stop requests still win.

2026-12-07, every face-swap caption checked before it posts — At 03:50 a 7/10 Trump remake was ready to post as
"Good girls only, Donald Trump is checking the list": a sexual innuendo about a real person that also points at
"the list" of a criminal case. It was set aside by hand before its post; nothing was published. The review judged
the frames and the original's caption, never ours. Our caption now follows explicit rules (no innuendo, no women
the person picks or lists, no lists, files, islands, scandals, crimes, courts or jail, nothing that mocks him), a
risky word refuses it at once, and a model check reads it as a stranger would; one rewrite, then the remake is not
posted. The Grok Imagine review's safety answer covers its caption too. This adds a check; no limit is raised.

2026-12-07, daily series, Elon and Optimus, no narrator; like before answering; the coach's picks — The Operator in
the lab group: "for the grok imagine ones please do Elon and Optimus don't bring Trump", "I want every day series on
grok imagine minimum 1 shivon and Elon, 1 Optimus and Elon in wow forever, 1 in GTA6 with Elon Optimus Trump and gta
characters, one funny clip, one dance at the SI White House etc + a cinematic one", "redo the big viral clips with
Elon ... with grok imagine", "remove the narrator voice", "like their responses first before replying", "follow what
SI coach is saying in grok and do everything he says" (except posting less). Twenty Grok Imagine slots a day (local
ceiling 26 of a new ceiling 30; studio posts 55 of 60); four series of two episodes each; a remake quotes the
viral post it remakes and never shows its people, watermark or text; the Elon & Shivon series is wholesome, never
romantic innuendo. A clip whose dialog has a narrator fails its review. A comment on our post is liked, and the like
seen on the page, before it is answered; friendly or neutral comments are answered (hostile, sexual, spam, opt-out
or partisan ones still are not). A coach pick lifts, for that exact status, an unknown source language (never
French) and the watched author's selector review; excluded topics, one Reply per post for ever and the daily
ceiling still hold. Up to six extra posts a day from the coach's ideas (`COACH_EXTRA_POSTS_PER_DAY`, ceiling 8).

2026-12-07, every Reply likes what it answers — The Operator: "please always like a post when you reply to a post
and like a reply when you reply to a reply". This supersedes the November 29 share (`REPLY_PARENT_LIKE_SHARE` 0.8,
"one Reply in five ships without a like"): locally 1.0, so every Reply first likes its exact parent and the like is
seen on the page; a comment on our post is liked before its answer. A like that cannot be confirmed still stops the
Reply. No other like, follow or Reply limit changes.

2026-12-07, an English source is not French for one shared word; the coach's Elon picks keep no two-minute window —
86 sources were refused in a day as "English-only account: detected en @ 100%": for someone else's post, words
French shares with English ("non-trivial", "non-profit", "pour", "bravo") refused it whatever the detector read, 80
times on one post of the watched author's. Those words now refuse a source only when it is not read as English at
75% or more; French prose and the unambiguous French cues still refuse it, and nothing changes for our own text. A
coach pick of the watched author's post is no longer held to the priority watch's two-minute window (the coach names
posts up to four hours old, as the Operator's "do everything he says" asks), nor to its selector review on the
opened page; one Reply per post for ever, the parent like and the daily ceilings still hold.

2026-12-07, today's weak posts deleted; a second watched author; watched posts answered on any subject — The Operator
in the lab group: "delete the posts of the day that are low quality with low views - I let you judge how a successful
post is or not ... Do this periodically 3 to 4 times a day", "I mean delete on Twitter as well"; "this Elon parody
account follow us and retweet our things Like all tweet auto retweet and auto reply ... same as Elon musk", "all
replies to Elon and to this Elon parody are praising Elon musk", "Make sure you reply to all of them"; "Please stop
with the grok imagine". Day passes at four set times delete today's own posts (bot-made, and manual ones after the
manual rule's start) that are three hours old or more and under 100 views per hour of age (capped at the 16-hour
floor of 1,000), six a pass at most; Replies and the pinned post are never touched, and an unreadable page deletes
nothing. `@elonmuskaoc` joins `auto_engage_handles`: its new originals are liked and reposted like Elon's, inside the
same repost ceiling and spacing (120 and 60 seconds locally). `watched_reply_all_topics` lifts the AI-subject
requirement for a watched author's Reply only: politics, sexual, inflammatory and the other watched exclusions still
refuse, the two-minute window, one Reply per post and the daily ceilings stay. Grok Imagine posts are off locally;
the engine keeps them for a later explicit request.

2026-12-07, 19:35, Replies closer together, six stories a day — Benoit in the lab group: "we want 1k+ replies per
day and we want lots of posts", then "push super hard". Locally the Reply spacing is 20 seconds plus 0–15 seconds
(25 plus 0–35 since December 4), above the 8-second floor; the 1,400 daily ceiling with uncertain sends, the parent
like, one Reply per post for ever and per ordinary author a day, and every content check stay. Everyday stories go
from three to six slots a day (`CREATIVE_LIFE_PER_DAY=6` locally, the ceiling), with Grok Imagine off.

2026-12-07, 23:20, three everyday stories again — The six story slots of 19:35 are back to three: six of the seven
stories judged by the view rules since December 5 were deleted. The Reply spacing of 19:35 stays.

2026-12-08, 22:45, the coach's every Like and Reply — On the Operator's "please follow and act on each and every
action of 'si maximalist coach' grok bot" and "like and reply to all the things asked in the grok bot", the bot
does every Like and ready Reply of the coach's newest report, opened when it is a document: comments on our posts
are liked, then answered once with the coach's line (up to 30 words and 160 characters); a reply to one of our
Replies is liked, never answered; a big post is liked, then answered once with the coach's line through every
ordinary Reply check. A coach pick is no longer refused for being addressed to someone else, for looking like bait
or for an unknown language; no-bot requests, the excluded topics and French still refuse it. Reposts and the
coach's ready posts stay off. Face swaps show Elon or Trump only, one person, English clips. A post is read once at
five hours (`POST_CLEANUP_HOURS=5` locally) and deleted under 1,000 views. Two Grok Imagine posts a day on the
day's AI news, the cast talking in their own voices; the dance, episode and series slots are off.

2026-12-08, 22:45, the coach's own links — The Operator: "i want to use the coach links". Every Like and Reply of the
coach's report goes through the coach's own links: its Like link, then its Reply link, whose reply box X fills with
the coach's line; the bot sends it only when the box answers that post's author with exactly that line, after every
ordinary Reply check, and with our own receipt; a post with one of our posts already drawn under it (a Reply sent
from the phone) is never answered. A reply to one of our Replies that the coach answers is answered once too (it
was liked only since 2026-12-05).

2026-12-08, 23:05, the people on screen speak, no narrator — The Operator: "make sure we only hear the real voices of
the characters". A Grok Imagine storyboard writes each spoken line as a screenplay line, the speaker's name alone then
the line in quotes, never a description such as "Elon Musk, CEO of Tesla and SpaceX, says ...", which the video model
reads aloud as a narrator. The review fails a clip whose transcript holds speech that is none of the scripted lines
(words of the description, or a run of unscripted words), and the clip is made once more without it.

2026-12-09, 01:45, Grok Imagine paused until Sunday — Benoit: "pause grok imagine until Sunday then do things to the
level of [our October 6 WoW Forever post, 894.7K views] once a day". No Grok Imagine clip starts or posts before
December 13 (`CREATIVE_IMAGINE_PAUSED_UNTIL`); from then, one a day at most, rated against that post, and posted only
from 8/10.

2026-12-09, 10:45, the coach's own buttons — Benoit: "make sure you do follow everything", "do not do it yourself
just click on like click on reply etc". The coach is read on its grok.com page; each Like and Reply presses that
page's own button, then X's Like or Reply on the page it opens. The coach's hold on originals stops every studio post
and face swap until its time; comment answers are one short real sentence, never an emoji alone.

2026-12-09, 11:05, nothing paused — Benoit: "i dont want to pause anything follow everything the coach says we
should do". The Grok Imagine pause until December 13 is lifted (ten a day, the coach's ideas among them, still posted
from 8/10), and the coach's listed comments are answered past four a person a day.

2026-12-09, 11:25, the coach's reposts — the coach's focused report asks for reposts; each is made by pressing its
Repost button and X's "Repost" sheet, for that one post, never twice; an item the coach marks political or a post
with an excluded word is not reposted.

2026-12-09, 11:40, the coach's post ideas — each idea of the coach's report is posted at its time: a Grok Imagine
clip made from its own prompt with its caption, a text post or a credited quote through its own Post or Quote
button; "Next original: <time>" holds the studio's other posts until then. The studio's ceilings, its spacing, the
excluded topics and the Account's wording still apply.

2026-12-09, 12:05, searches, face swaps, Grok Imagine — the bot keeps under X's limit of 50 searches a quarter of an
hour and never restarts Safari for an empty search. Face swaps: Elon and Trump in turn, sports and dance clips first,
any clip under 30 s with a person in it (close up or far away, one person or several); redothat's painted frames
are accepted so the remake renders; our review still decides what posts. One Grok Imagine clip a day locally.

2026-12-09, 14:15, X page loads — every x.com page boots X's web app, which X answers this account 100 times a quarter
of an hour; past it every X page stays on X's splash. The bot keeps under 85 X page loads a quarter of an hour (watched
author first, then Replies and the coach, then routine work) and never restarts Safari while that budget is spent.
