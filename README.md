# The SI Maximalist · @thesimaximalist

**December 16, 2026:** X asked the account to authenticate again after a night of Replies 8 seconds apart. Likes, hearts, Replies, reposts, quotes and follows now share one clock (`src/guards/action_pace.py`, `ACTION_GAP_SECONDS` plus a random `ACTION_GAP_JITTER_SECONDS`; 30 and 30 locally, about one action a minute, 1,500 Replies a day at most), and when a Safari tab sits on X's login or account-check page nothing more is opened or sent until Benoit has answered it and started the bot again (`src/x/account_hold.py`). After a start the coach's backlog goes first (three hours at most), then the usual loops run beside him. The Daily Banger Factory is paused (`bin/banger.sh resume` brings it back). The bot answers in Benoit's private Telegram channel: "status", and "pause" to stop everything on X. X's reply box is a page of its own since that day; the Reply checks and the receipt follow it (AGENTS.md, 17:50).

**Setup of December 14, 2026:** Replies and the SI coach. Grok Imagine and redothat generation are off locally (`CREATIVE_ENABLED=0`, `FACESWAP_ENABLED=0`) until Benoit turns them back on. The coach's Likes, Replies and Reposts stay.

- **Replies** on Grok `grok-4.7` (posts under 30 minutes first, 3+ likes, authors with 1,000+ followers, big AI authors preferred when several are ready; today's model talk is in the search rotation): 8 seconds apart plus up to 4 locally since 2026-12-14 (the spacing floor) (target 1,200–1,500 a day, 1,500 at most), short,
  cool and specific (160 characters at most; caption slop, performed feelings, analyst tone, generic praise and an emoji alone refused), a different style card for each
  (quick, short, warm, funny, now and then sharp, each naming one concrete thing of the post), anti-repetition checks (a new first word each time), one Reply per post for ever (an author may be answered on each of their posts since 2026-12-11), never a
  post already answered by hand. Replies to our Replies get a heart, never a second Reply. A comment of emoji alone
  under our post is answered with emoji in its mood (2026-12-13); every other answer has words.
  The `grok` CLI is found in `~/.grok/bin` or `~/.local/bin` even when the launcher's PATH lacks them.
- **Studio** (off locally since 2026-12-14, `CREATIVE_ENABLED=0`; `accounts/theaishrink/creative.toml`): twenty Grok Imagine slots a day
  (five 30 s dances on the Operator's songs, every other one a breakdance battle, mostly at the White House;
  four majestic Elon & Optimus episodes in WoW Forever; three funny clips: an epic scene with one cool twist;
  and the Operator's daily series, two episodes each: Elon & Shivon, a cute couple moment; Elon, Optimus and Trump
  in GTA 6; a cinematic showcase; a remake of a viral clip, quoting it), Elon and Optimus in the middle of every
  clip and no Trump outside GTA 6, no narrator, made on grok.com/imagine in Safari and
  posted with Grok's own "Post to X" so X shows "Made with Grok Imagine"; six AI news takes quoting
  the hottest fresh AI post; extra posts from the coach's ideas (`COACH_EXTRA_POSTS_PER_DAY`, 0 while generation is off). With `CREATIVE_60FPS` each
  clip is made in Grok's Agent mode (with `CREATIVE_STILL_FIRST`, from an opening still ChatGPT draws in its
  own Safari tab), converted by the Agent with ffmpeg to 1080p at 60 fps, and posted
  only once its frame rate measures 50 fps or more. With `CREATIVE_REVIEW` an agent first rates the 60 fps
  clip from ten frames and its dialog (transcribed on the Mac with Whisper); under `CREATIVE_MIN_RATING` (6), or
  saying a line twice, it is made once more from a storyboard rewritten from the review, and dropped (kept in
  `creative_renders.json`) when that one fails too. The songs stay in `accounts/<account>/dance_music/`,
  out of git.
- **Face swaps** (off locally since 2026-12-14, `FACESWAP_ENABLED=0`; 2026-12-05): viral clips with one or two big, clear faces
  remade on redothat.ai in Safari with Elon and Trump in turn (sports and dance clips first, any clip under 30 s with a person; redothat's painted frames are accepted so the remake renders), reviewed on sampled
  frames, then posted with the original's caption plus the name; up to `FACESWAP_PER_DAY` (6) a day.
  Two renders run at once and a failed one is replaced by a new clip (`FACESWAP_STARTS_PER_DAY`, 24); a new
  start and a render check take turns, and "Replace them anyway" is picked on every remake. `FACESWAP_RECIPE` names the
  redothat recipe a remake starts on (its newest version; blank: Auto, then Viggle); locally Ref2VA (2026-12-13).
  Clips of 30 s at most. Each remake is rated /10 (posted from 7) and reported with its video to the Telegram group "redothat.ai" (@RedothatAiBot), with a report every 30 minutes of every post of the day, redothat.ai's share of the views and the best three
  (`TELEGRAM_FACESWAP_TOKEN`), where links from the Operator and Pierre jump the queue.
  A remake refused at the post is set aside with its reason (a near-duplicate caption is rewritten
  once first), so it never holds the others; the duplicate check reads a caption without its
  "(Name version)" tag, the name and the credit line. Captions name the person inside the sentence and
  differ from our last twelve. Each reviewed remake gets our 0-10 rating and a comment on its redothat page.
  With the likeness check on (`FACESWAP_LIKENESS_MIN`), a remake whose face stops looking like its person for
  `FACESWAP_LIKENESS_LOST_SECONDS` (1) in a row is not posted, whatever its median (2026-12-13).
  A remake can start on a named redothat recipe with its own seed (`redothat.submit(recipe=, seed=)`), so a
  redo is a new take rather than the version's default seed again (2026-12-13).
  On step 2 the profile is ticked by name or id over every page of the grid; of several of one name, the
  Account's own wins over redothat's Characters and Examples (2026-12-13).
  Every caption is checked before it posts (2026-12-07): no innuendo, no women the person picks or lists, no
  lists, files, islands, scandals, crimes, courts or jail, nothing that mocks him; a refused caption gets one
  rewrite, and a second refusal leaves the remake unposted.
- **Growth** (`GROWTH_FOLLOW_ENABLED`, 2026-12-05; ceilings since 2026-12-14): up to 20 relevant big AI accounts a day, spread from
  07:00 to 21:30, and up to 20 verified accounts that liked or reposted our posts: each is followed, its
  pinned post liked and answered once, and one other recent post liked.
- **Comments on our posts**: each first-level comment gets one answer (a reply to our answer gets a
  heart); answers wait for the next Reply slot ahead of ordinary Replies, up to 10 a pass.
- **Quotes of our posts** (`QUOTE_THANKS_ENABLED`): each quote of one of our posts of the last 36 hours is
  liked and answered once.
- **Everyday stories**: three short funny posts a day in the persona's voice (`CREATIVE_LIFE_PER_DAY`),
  typed in X's composer; up to eight news takes a day (eight news slots, `CREATIVE_NEWS_PER_DAY`).
- New studio and face-swap posts with fewer than 1,000 views after 16 hours are deleted
  (`POST_CLEANUP_ENABLED`); Replies and older posts are never touched. With `POST_CLEANUP_MANUAL`
  (2026-12-06) the posts made by hand from then on are judged the same way; the pinned post never.
  Day passes (2026-12-07, `POST_CLEANUP_DAY_VIEWS_PER_HOUR`) at 11:00, 15:00, 19:00 and 23:00 delete today's posts
  that are 3 hours old or more and under that many views per hour of age, six a pass at most.
- **Elon**: every new original liked and reposted at once, and answered with a Grok Imagine clip
  that quotes it.
- **Coach** (`COACH_CHAT_URL`): the Grok coach's report is read every `COACH_READ_MINUTES` (5 locally),
  read on its grok.com page when `COACH_CHAT_URL` is there (each Like, Reply and Repost presses that page's own button; its post ideas go out at their times, a text post or a quote through its Post or Quote button), in X chat
  otherwise: opened when it comes as a document, scrolled up to its header when it comes as one long chat message; every Like and Reply it prepares is done through the coach's own links
  (`twitter_client.coach_like`, `coach_reply`: X's like sheet and X's reply box already holding the coach's line),
  the Like link before the Reply link. A post with a ready Reply goes first, then a fresh comment that has a line,
  then the likes (2026-12-14), up to 30 Replies and 60 likes a turn, ahead of the ordinary Reply lanes. Its ideas feed the studio.
- No video from anyone else is posted, except the Daily Banger Factory: a morning ZIP from the operator's ChatGPT task, checked and posted natively with the creator credit and an AI disclosure (`bin/banger.sh` pauses that pipeline without stopping Replies).

Start with `./bin/run.sh` (or `bin/watchdog.sh` to keep it alive); stop with `bin/stop_bot.sh`.
Video publishing is separate: `bin/banger.sh status`, `pause`, `resume`, and `dry-run`. Those do not start or stop the reply bot.
The status notes below are history.

Current operator status (November 21): **paused at 21:35:55 Toronto; bot stopped**.
Keep the bot stopped until a new explicit start/restart request. This supersedes
the earlier resume status below; configuration and publication history are preserved.

Current strategy: **earlier broad discovery restored**, with a **1,400/day**
advisory target and ceiling. Direct searches run every two minutes with the
sixteen-query author/creator/Top/Latest mix; both Home feeds share an eight-minute
cycle, up to 160 posts/twenty scrolls and eighty drafting attempts per feed.
The recent one-reply-per-turn and first-hour-only restrictions are disabled.
Source age returns to at most twenty-four hours; general Latest keeps one hour.
Grok and the new short replies, understandable humor and concrete questions remain.
The worker restarted November 21 at 08:41:57 Toronto after 3,994 passing tests. Confirmed parent likes and the shorter Reply limits are loaded.
Live verification: parent like at 08:50:37, then a confirmed [Grok Reply](https://x.com/thesimaximalist/status/2124138453269164129) at 08:50:48.

Reply drafting now uses the signed-in **Grok CLI**, model `grok-4.7`
with low reasoning effort. Both ordinary and watched Reply generation use this
connection. Draft calls have no tools or web access, and fallback is disabled.
The earlier “go push harder” instruction lifted the 08:14 pause; the later 21:35 pause now takes precedence.

Earlier operator status (superseded by the 21:35 pause): **running since 08:41:57 Toronto**. The Reply style uses
plain, brief reactions and understandable humor. Short, relevant questions remain
welcome; technical explanations are for actual help requests. Stop and pause
requests still take precedence over scheduled work.

Current setting: **automatic Replies restored**, targeting up to **1,400/day**,
with a 1,400 hard ceiling including uncertain submissions. Broad search and both Home-feed
jobs are configured but paused; manual discovery/review mode is off. Pacing is eight
seconds plus 0–4 seconds jitter. The temporary 200/day boost and later 70/day return
are cleared. Quality/source checks can produce fewer replies; never fill a quota.
The optional manual inbox stays separate and is never automatically posted.

Every Reply requires a confirmed like on its exact parent first. Ordinary Replies
use one short sentence, at most 24 words/140 characters. Elon Replies prefer one or
two words, with a twelve-word/ninety-character ceiling and the existing topic filter.
New exact Elon originals get priority likes and native reposts across topics;
reposts are at least sixty seconds apart. Watched ceilings are 1,400/day, with
Replies also inside the overall Reply ceiling. The former six-hour gap is removed.
Only watched Replies expire at sixty seconds. Normal Toronto hours remain.
Changes take effect after restart; confirm a new own-X Reply receipt and its parent like.

The following earlier strategies are superseded where they differ.

Temporary workload: **200/day target for November 20–23**, returning automatically
to the 70/day plan (60–80 range) on November 24. Ordinary replies are review drafts;
up to 197 drafts reserve three slots for automatic watched Replies. Four sessions
allow up to 50 attempts each during the boost, then 20. Quality may yield fewer.

Tonight's exception skips November 21, 00:00–04:30 Toronto. Normal midnight sleep
resumes **November 22 at 00:00**. The date is fixed and stop requests still apply.
The following base strategy resumes after the temporary workload window.

Current strategy (November 20): **automatic selected Elon actions; manual ordinary
replies**. The ordinary plan is 70/day, working range 60–80, with up to 80 review drafts
and no filler. Discovery/drafting sessions run at 05:00,10:00,15:00 and 20:00 Toronto.
Review the source and draft, then send manually in X. Gaming, film and internet
comedy join AI/SI creative and builder discussions; concise replies may use up to
three sentences/278 characters. Genuine external-thread follow-ups can be drafted
from complete context, but never automatically sent.

For Elon, selected AI/SI, slopcore, Grok, Starlink and SpaceX originals share a
like/repost/Reply selection; politics and unclear/inflammatory posts are skipped.
Replies are **1–2 words**, at most 40 characters. Discovery polls every 5 seconds,
dispatch every 2 seconds, and work that misses the **first minute from publication**
is skipped. Three Replies and three native reposts/day, six hours apart per action,
remain the ceilings. Browser/model delays can mean a post is missed.

`main.py --reply-review list` shows the review inbox. `--reply-review metrics` shows
the fourteen-day review; reported manual activity is distinct from verified receipts.
[Operating commands](docs/OPERATIONS.md#current-response-strategy) include draft review
and optional metric entry. **Prepared for manual restart; do not auto-start.**
`main.py --dry-run` previews the loaded policy without browser/model calls.

Earlier strategy notes below are historical where they differ from this setup.

Reply tone: match the author's intent. Shares and roadmaps get a brief reaction or
thanks (at most eight words/60 characters); actual questions get one short answer.
Art gets warmth and an occasional heart. No unsolicited technical lessons.

Current Reply configuration (November 20): broad artist and technical discovery,
250–300/day advisory target, hard ceiling 300 including uncertain sends. At least
five observed parent likes, larger-account priority, three-minute minimum plus
0–60s jitter. Artist replies can be a few words or an occasional heart; technical
replies stay within one sentence/140 characters. Search previews are expanded into
the full source before drafting and rechecked before submission. Restart manually
with `./bin/run.sh` after validation.

Configured mode (November 20): **short AI slopcore artist reactions and sharp
technical Replies**, with independent, scoped Elon engagement. The bot is paused
while these settings are prepared; use `./bin/run.sh` only on the operator's next
explicit start/restart instruction.

- At most **100 Replies/day**, including uncertain sends; no minimum. Ten minutes
  plus 0–4 seconds jitter between sends, 04:30–00:00 Toronto.
- Authors need at least **5,000 observed followers** and sources **20 likes**.
  Unknown counts refuse; final source verification checks the parent again.
- Strong AI-generated artist videos get a temporal visual review before a brief
  reaction: usually 3–10 words, at most 12 words/90 characters. Technical comments
  use one sharp sentence, at most 24 words/140 characters. No automatic essay.
- A heart is optional for an artist reaction, with two intervening replies without
  hearts. Natural variety comes from the source and recent history.
- Elon: verified new original likes across topics; at most **three selectively
  reviewed AI reposts/day** and **three AI-related Replies/day**, each action type
  six hours apart. His Replies count within the overall hundred.

Discovery prefers artist-video searches over technical searches, checks mentions
and opt-outs every fifth turn, and buffers unused sources for at most thirty
minutes. Claudia, Astra Blue, Tetsuo and Kaia Venta are discovery/taste references;
ambiguous names are not mapped to unverified handles. No X API is needed. Visual
comments use actual sampled-frame evidence; missing audio is never invented.

The exact-source, opt-out, English/SI, content, permanent duplicate and uncertain
submission guards remain. An own-X receipt is required to count a Reply as sent.
Follows, ordinary likes/reposts, original videos/news, quotes and self-reposts are
disabled. The optional manual inbox never feeds automatic sends.

`uv run --with-requirements requirements.txt python main.py --dry-run` shows the
next-run jobs and policy without browser/model calls. See
[operations](docs/OPERATIONS.md#curated-replies-and-scoped-watched-actions).

## Earlier automation baseline (inactive in curated mode)

Earlier deployment: November 14 `b7bc4199` restored on November 19, with a
1,400/day Reply limit and Replies enabled all day and night. Posting histories
and unresolved sends remain intact; news is off and the earlier video schedule
and conversational/specialist Voice are restored.

**2026-11-29:** a human pace: Replies two to five minutes apart, 200 a day, 80% of parents liked first
(`REPLY_PARENT_LIKE_SHARE`); Elon's Replies keep their 8-second gap. `manual_replies_job` reads our Replies tab
every ten minutes, at Reply priority, waiting up to 150 s for X's page budget (2026-12-13), so a post answered by
hand (phone) is never answered again by the bot.

**2026-11-25:** our own uploads carry no watermark at all (`stamp_watermark = false`); thank-yous go only to the
first reply under a thread we started.

**2026-11-25 (evening):** locally one video share every ninety minutes from 07:00 to 23:20, and only clips whose
text or captions name the video cast (`VIDEO_SHARE_REQUIRE_CAST`).

**2026-11-25 (later):** the Operator stops own uploads (`VIDEO_WITH_REPLIES=0` locally); Replies and video shares
continue, and `bin/run.sh` loads the video requirements whenever shares are on.

**2026-11-25:** `VIDEO_SHARE_ENABLED` posts reviewed viral AI videos found on X through the video's own "Post Video"
menu with a two to four word take, in four daily windows (`video_share_job`, `VIDEO_SHARE_WINDOWS`).

**2026-12-06:** face-swap searches alternate X's Top and Latest tabs, four viewports each.
A render redothat fails is logged and told to the lab group with redothat's own reason.

**2026-12-06:** a redothat Start that leads to no generation page waits 60 s, then logs what the page says.
When redothat asks "Start anyway?" (its heads-up about the start of the video), the bot clicks "Start anyway",
never another button.

**2026-12-06:** the face-swap review also reads the original clip's caption: a remake where an audience laughs
at, boos or mocks the person on screen is never posted (Trump and Elon are never the butt of the joke).

**2026-12-06:** each Grok Imagine Agent clip starts from a ChatGPT photo; a Submit Grok ignores while the photo
uploads is clicked once more, and a clip that still does not start goes from its storyboard alone.

**2026-12-06:** Grok Imagine clips and dances are dynamic and energetic (fast, punchy motion, a smooth
camera riding the action), and every Agent request ends with the Operator's own words asking for a final smooth
1080p 60 fps round through ffmpeg.

**2026-12-06:** redothat.ai runs in its own background Safari tab, so a face swap never holds the tab the
Replies use.

**2026-12-06:** the lab bot also tells the group when something goes wrong, in plain words (Replies not
going through, the keyboard not reaching Safari, macOS's out-of-memory window, Grok clips not starting, the Grok
login, a face swap that cannot be posted), once in 45 minutes per issue. A paste that never reaches X's composer
sends nothing; the out-of-memory window that kept the keyboard from 07:48 to 09:05 is closed by the bot.

**2026-12-05:** in the redothat.ai Telegram group the lab bot answers Benoit with live facts and makes the
Grok Imagine clips he asks for next; the 30-minute report opens on the top 3 posts of the last 48 hours.
Ordinary Replies add something (no one-word comments) and ask more open questions.

**2026-12-07:** a comment answer whose text the final rules refuse gets one rewrite told why, as Replies do; a
refused rewrite leaves the comment for a later pass.

**2026-12-07 (evening):** with `X_BACKGROUND_READS` a Reply's exact-source read and the watched authors' one-screen
search run in a hidden Safari tab of their own, without a turn of the front tab; a read that finds nothing there
falls back to the front tab. A comment on our post is answered with one or two emoji most of the time, words only for a
question. Grok Imagine is off locally (the Operator's "stop with the grok imagine"). A second watched author, the
Operator's Elon parody account, is read in the same Latest search as Elon; with `watched_reply_all_topics` every
watched post a short warm Reply fits is answered, politics and the other exclusions still refused.

**2026-12-07:** daily Grok Imagine series (`[series.*]` in creative.toml: couple, gta, cinematic, remake), Elon and
Optimus the stars without Trump, no narrator (spoken lines are screenplay lines, the name then the quoted line; a review that hears a narrator, or speech that is none of the scripted lines in the transcript, fails the clip); a comment on our post is liked
**2026-12-09:** `CREATIVE_IMAGINE_PAUSED_UNTIL` can pause Grok Imagine until a date (blank locally since 11:05,
"i dont want to pause anything"); clips are rated against the October 6 WoW Forever post (894.7K views) and posted
from 8/10.
before it is answered, and friendly comments are answered even under a political post; a coach pick passes an
unknown-language post and the watched author's post. With `FACESWAP_FRAME_CHECK` a searched face-swap clip's opening frame is read
before redothat, and a poor or unsafe source never takes a render. A comment answer follows its own rules, without the shared Reply delivery
block that leaned toward SKIP.

**2026-12-05:** comment answers first read the replies under our most commented posts (one X search every
half hour, each post's replies at most every 15 minutes), then the mentions tab. Since 2026-12-07 only replies under
24 hours old are kept, and a post with none to answer rests half an hour.

**2026-11-25:** the bot thanks each person who comments on our posts, once (`thank_commenters`,
`commenter_thanks_job`; every comment in a post's first thirty minutes). For the watched author it answers about three
posts in ten within two minutes, with a GIF when one fits, always likes and reposts those, and likes and reposts half
of the others (`watched_action_share`).

**2026-11-25:** one video window an hour, 07:00 to 23:00 Toronto (seventeen; twenty the day before). Sources come from
outside X and a clip with any matching copy found on X is held (`x_exclusive`); the output may show no logo, handle or
credit but `@thesimaximalist` (`clean_watermarks_only`); a reel below the audience floor can pass on a 75/100 rating
(`underdog_*`); `trend_cast` names the cast searched and chosen first.

**2026-11-24:** short captions
(a cast name, a few words, one heart). `POST_ONLY=1` starts without Replies.
The bot sleeps from **23:30 to 04:30 Toronto**; older mentions of a midnight bedtime below are history.
Video read turns reuse the Safari account proof for fifteen minutes and the shared daily source
request budget is 3,000 (an empty 07:00 slot on 2026-11-24 traced to both).
Short video captions pass the English-only check through the video publisher's own `short_title` path.
Videos render at 1080p 60 fps (`upscale`) and lose the source's corner logo (`remove_source_logos`).
Source capture reopens a reel tab that vanished beside Replies.
Opening-shot floor 5/10 for audience-proven clips.

**2026-11-23: Instagram bangers, audience-proven.** Video posts run again beside
curated Replies (`VIDEO_WITH_REPLIES=1`, `VIDEO_LIVE=1`). Leads come from
Instagram's own creator grids and keyword search, read in the signed-in Safari
session; a reel needs 50,000 displayed plays or 2,000 likes. Cast: Trump, Elon,
Jensen, Dario, Sam or Zuckerberg; Trump and Elon must look good; funny, short
and songs first. The inspector's floors are Account settings in `video.toml`.
This supersedes the ultra-only paragraph below.

**Only ultra-high-quality parody videos may publish as originals. No news.**
The four owner-selected references guide discovery and are saved as already posted.
Each new source and edited output must clear exceptional editorial review, with
an immediate opening, usable audio, the exact watermark and permanent dedup.
Qualified finds still publish automatically through the existing video pipeline;
empty windows stay empty. The launcher defaults `STARTUP_PUBLICATIONS=0` and the
Account disables automatic startup videos. Local `NEWS_ENABLED=0` and
`NEWS_AUTO_PUBLISH=0` also block queued news. Replies remain enabled.

November 14: Replies use two modes within the same personality: **loving**, with
brief affection and hearts for art, ideas, progress and wins; and **SI specialist**,
with precise answers, useful insights and respectful challenges to weak claims.
The post determines the mode and any blend, with no fixed ratio or two-part
formula. Warmth can stand alone without a technical takeaway. Expertise comes
from grounded reasoning, never invented facts, employment or claims of knowing
everything. The fictional 45-year-old woman working in tech speaks naturally;
bot identity remains honest. Repetition checks and the Elon Reply exclusion stay.
The narrow English check now accepts the requested short video appreciation.
The complete update takes effect on the Operator's manual restart.

November 12 restores Reply throughput: **1,400+ daily Replies is the target**,
with no daily Reply cap or filler quota. Three likes are a preference again.
Search drafts run between reads within the November 9 sixteen-query budget;
both Home feeds share an eight-minute scan-and-draft cycle, twenty overlapping
viewport scrolls and 160 posts per feed. The bot retains expanded art/film/video
queries and adds AI memes, humor, coding mishaps and creator progress.

November 13: **never reply to Elon Musk**. His new eligible originals receive only
priority likes and native reposts across topics. Notification/Latest polling runs
every twenty seconds, with independent action dispatch every two seconds and
exact-original verification. Active browser work finishes first; reposts keep
at least sixty-second spacing, without a five-minute retry penalty for that wait.
The Reply-only exclusion applies before drafting and at the final write on every
surface. Completed and uncertain actions remain remembered across restarts.
New tszzl/signulll/nearcyan searches join the existing AISafetyMemes sources.
These are search targets, not new follows or verified follower-size claims.

Automatic quotes and timed own-post reposts are disabled to free browser capacity.
Watched Elon reposts have their own paced allowance; existing histories remain intact.
Funny AI video reposts reuse discovered sources, with **no popularity floor**:
up to **20 distinct reposts per Toronto day**, at least thirty minutes apart.
The five-minute worker samples the actual video, checks its humor and relevance,
and prefers videos we just replied to. Each review uses 6–16 timestamped frames
across clips up to two minutes; missing dialogue/audio needed for the joke holds
the source. Exact source text, video identity, account and repost state must match.
Twenty is a ceiling, not a target; ordinary text memes no longer use this allowance.

The locally requested **72-hour awake window** runs November 12 at 21:48:10
through November 15 at 21:48:10 Toronto. Restarts never extend this deadline;
afterward the normal schedule applies, with the next sleep at November 16 midnight.
Start/restart remains under the Operator's control. Reply volume and follower gains are not guaranteed.

The November 9 refinement restores warmth as the default: delight, encouragement,
affection and shared humor can be a whole Reply. Hearts are welcome without an
emoji quota, rotation or repeated sign-off. Technical knowledge stays sharp for
real questions; a technical topic alone does not require a mini explainer.
Artists sharing work, progress and first attempts get a dedicated discovery turn.
The parent's intent determines length. Current product claims and unseen media
stay grounded in supplied evidence. Short English false refusals are fixed, and
final admission now checks the configured confirmed Reply memory (100 locally)
for exact repeats and lightly rewritten long copies, even when the emoji changes.
Drafts must earn their place with a supported reaction, answer or joke. Stock
agreement, empty praise, caption recaps and invented plans to try things are
removed; drafts with only filler left should SKIP. Short, grounded appreciation
remains welcome. This changes selection and wording, not a promise of fewer blocks. Search budgets, follow policy, pacing and
permanent one-Reply-per-original history remain. Engagement reports measure
observed outcomes; they cannot promise likes or attribute follower gains.

A Safari-driven SI account with the voice of a fictional, smart, affectionate
45-year-old mom and SI artist. She loves tech, generated art, SI news,
celebrity parodies and creative chaos, especially Grok Imagine. Public prose uses
SI / Super Intelligence; literal names such as OpenAI and xAI remain intact. Her November 2
Voice favors natural conversation, hearts first and varied emojis that match
the moment, with confident, playful adult charm. Smiley faces are optional;
plain text can fit a serious or sensitive reply. Casual Replies stay brief;
serious technical questions or debates may use two or three complete sentences
within the existing 278-character Reply limit. Facts stay grounded and bot
identity stays honest. The Voice lives in `accounts/theaishrink/voice_en.md`; the old folder
name preserves the existing state and history after the account rename.

Technical questions get direct answers, with a mechanism or tradeoff when helpful.
Ordinary conversation can stay short and affectionate. Personality comes through in the
words and attention to the author, with no invented human life or viewing details.
The shared prompts follow the Voice's emoji instructions on every draft.

## Current publishing policy

Up to **16 searches per cycle** cover four grouped major-author Latest searches,
two artist Latest searches, six Top searches and four general first-hour Latest
searches. Major-author reads come first, then fresh artist sources get up to four
generation attempts before ordinary buffered drafting. Those attempts count
within the cycle budget even when declined; they are not a posting quota.
Artist queries rotate through shared work, first attempts and creative progress,
with the same first-hour source limit and three-like preference. They are discovery
hints, never proof that an author is human or created the work.
Routine Top searches no longer require thirty or fifty likes, so
smaller accounts can enter discovery. Ordinary buffered Replies prefer configured
major authors, then posts with at least three observed likes, with author variety and actual
parent-post views ordering comparable candidates. Missing views stay unknown;
no follower or view threshold excludes otherwise eligible posts.
At the existing buffer limit, the current artist turn temporarily retains its
sources; ordinary retention still prefers major authors, then newer sources.
The same 400-source limit, expiry, source checks and permanent history apply.

Short affectionate and technical English Replies also avoid more false language
refusals, including the live artist turn's ordinary word `autumn`. The narrow
vocabulary check still rejects unclear or mixed-language
text. These code and configuration changes load at the next manual bot restart.

Preparation stops before rendering a source whose reviewed scores cannot qualify
even with the maximum remaining points. The original and its review stay saved;
no guessed scores are recorded. Native X metadata loading also waits for actual
video readiness or a usable video plan when an audio track appears first. This
loading correction needs the next manual main-bot restart.

The November 6 morning repair gives stalled X video checks a second actual-media
path: resources already loaded for the exact native player can be downloaded by
the media worker and fully fingerprinted locally. Missing frames are never
approved. Clips already failing watermark/QC or score do not consume
duplicate-check reads while awaiting a real repair. Discovery now keeps explicit
AI-performance terms when widening to older sources and prioritizes plausible
generated recommendations within the same bounded source read.

Ordinary Reply buffers spread candidates across authors within their priority
and like tiers. Voice guidance asks for the useful thought itself and keeps short artist
praise. The requested warmer voice gives more affection and encouragement to art,
wins and progress, with optional hearts that fit the moment. Recent memory
catches repeated wording throughout each Reply. Watched
priority, pacing, follow rules and the three-like preference remain. November 9's
artist allocation replaces two of the previous eight Top searches.

Source dates and the two-year age ceiling are now checked before expensive media
preparation. A clip already known to be too old cannot consume download or model
capacity ahead of the next slot. Unknown dates stay held for actual source evidence.
X video checks use complete bounded buffered-range observations and can briefly
play from nearby buffered footage before re-seeking a stalled sample. This
loading step supplies no fingerprint frame; all temporal samples remain required.

The November 5 deployment follow-up recovers abandoned novelty reads when a new
Safari publisher owns the exclusive role lock and the former scheduler PID is
provably absent. Publication claims are preserved. Bilibili capture also skips
unsupported legacy IDs before its bounded query, so one old link cannot stop
preparation of valid videos. Verify both current workers and ready inventory
after a restart; a merged PR alone does not update an already running process.

The November 7 configuration keeps the increased Reply capacity permanent:
**16 rotating searches, 80 direct-cycle Replies and 80 generations per feed**.
The Account and local environment agree, and the earlier date boost is cleared
so these budgets are not doubled again. Prefer discovered posts with **three or
more observed likes**, while other eligible posts remain available. These are
attempt budgets; actual sends still require source checks, parent likes, spacing
and permanent deduplication. The dry-run and startup log show effective budgets.

Videos now have **thirteen daily Toronto slots, every 90 minutes from 05:00 through
23:00**, as opportunities rather than targets. The Account disables automatic
startup requests and reports no minimum original-post target. Independent
discovery/media workers prioritize recent synthetic dance, song and parody clips
featuring Elon Musk, Sam Altman, Dario Amodei, Trump or Jensen Huang, with fallback
up to two years old. Sources include X, Instagram, TikTok, RedNote and Bilibili;
X clips require a known view count of at most 50,000. Matching copies use the
highest observed view count, with fresh evidence required. Captions use one
grounded `ANOTHER BANGER 🔥` line with full performer names and a visual joke.
Actual inspection and audio evidence, permanent
posting memory and confirmed receipts remain required. An empty or inaccessible
queue is reported as a missed slot, never a successful post.

The editable [discovery brief](accounts/theaishrink/video_discovery_prompt.md)
drives fresh uploads, unseen back catalog and source-quality recovery, weighted
toward Instagram and Bilibili. The full rubric retains its 88/100 floor. Ultra mode additionally requires
95/100 normalized editorial quality, every editorial component at least 9/10,
and a 9/10 first-second opening in both source selection and output review. Power Rangers-style reveals and complete musical
performances are supported. Codex selects an 8–120 second excerpt; FFmpeg applies
the exact cut and watermark, followed by independent opening/audio/output checks.
The reserve targets three exceptional eligible clips and reports shortages below
one. YouTube/Douyin discovery supplies leads; media access remains limited.

On startup, the supervisor also replaces verified discovery/media workers left
running older code or configuration, waiting for their role locks to release.
The main bot and its single Safari publisher remain in control. Browser errors
identify the failing stage; an inaccessible archive clip cannot put the current
clip's novelty checks into the same cooldown. Claims and posting history persist.
Cached discovery does not consume network-request allowance. An authorized X
original no longer counts as its own duplicate; other copies still do.
Retained source logos missed by OCR need matching original pixels; an uncertain
match or a model rejection still holds the clip.
X duplicate checks load decoded frames through ordinary muted playback before
seeking; a metadata-only player remains unresolved until real frames are read.

The November 5 supply repair gives new sources a browser turn after two novelty
batches and gives low-reserve preparation bounded priority alongside ready
Replies. It stops repeatedly downloading unsupported clips or re-running completed
negative reviews, keeps complete source bytes, and retries ordinary muted playback
when X pauses a fingerprint read. Older reviewed clips remain available through
the existing two-year fallback. The November 7 banger rubric supersedes the older
automatic fallback: unknown engagement stays unknown in raw metrics and gets an
explicit neutral prior only in the separate editorial score. Actual inspection,
QC and permanent dedup still apply.
Daily download capacity is 4 GB, with prior usage retained and a 150 MB per-file
limit. Capacity waits keep their retry allowance across all download routes.
If X has a buffered gap at a sampling midpoint, fingerprinting can decode a
frame elsewhere inside that same small interval, retaining actual timestamps.
Every interval still requires decoded evidence before the check completes.
See [live evidence and regression checks](docs/VIDEO_VALIDATION.md).

Both Voice files now emphasize friendly interest and gentle disagreement.
English contractions such as “you’re” and “I’m” and clear short reactions no
longer fail solely for lacking the old function-word markers. French and mixed
prose still refuse. Voice changes reach new drafts immediately; the language
fix and configuration require the next explicitly requested restart.

The November 1 launcher fix makes the local configuration and provider defaults
Codex-only, with fallbacks disabled. Replies keep Sol/xhigh; this Account's
editorial drafts/reviews and video inspection already use that Reply model.
`bin/run.sh` no longer contacts Ollama, displays the configured handle, loads
the required dependencies with video on or off, and preserves terminal logs.
Codex quota lockouts cannot silently select a local model. These changes take
effect on the next operator start; this fix does not start the live bot.

The November 1 targeting update makes engagement AI/SI-only. Bitcoin, crypto
and finance targets and special prompts are removed, including Graphseo and
TheBTCTherapist. Replies, likes and watched reposts require AI/SI evidence in
the actual source; seeds and Engagers also need an AI/SI profile before a follow.
Fandom, old saved candidates and a search result cannot bypass the topic check.
The profile/VIP/pinned overrides are empty. The bot remains paused until the
Operator explicitly starts it; no X unfollows accompany this target cleanup.

For artists sharing their generated videos or artwork, Replies now favor
**2–6 words of warm appreciation, usually with one heart**: “Oh, I love this ❤️”
or “This is beautiful 🩷”, with varied wording and no extra face required. Déborah (@dvorahfr) is the
Operator's example; the same guidance applies to other creative showcases.
It overrides default length/emoji advice without adding technical commentary
or invented viewing details. Technical questions and serious posts still get
the response they call for. Voice is read for each draft; shared prompt
changes take effect at the next explicitly requested restart.

The November 2 volume request raises the target to **1,500+ Replies/day**
(reported against an advisory 1,500–1,800 range, with no daily cap), each on a
distinct standalone original, permanently. Six new first-hour Latest queries
cover artists, builders and technical discussions without popularity floors. The
Account and local `.env` select an eight-second minimum Reply gap plus zero to
four seconds of jitter. Local rotating searches rise from three to six per
cycle; direct-cycle and per-feed budgets rise from 24 to 40 so existing
discoveries can produce more useful Replies before another scan. Reaching 1,500
requires about 77 confirmed Replies per waking hour. Actual throughput depends on model calls, Safari,
eligible parents and validation; the target is not a promise or a filler quota.
Repeated watched-parent failures back off from one minute to at most 15 minutes
by doubling after each attempt; a longer configured initial wait is preserved.
Fresh discoveries keep immediate priority and all publication checks still
apply. These code/settings changes need an explicitly requested restart; none
is performed here.

The follow-up improvements prioritize already-discovered posts with **at least
three observed likes** within the configured author-priority tiers, then other
eligible posts; missing counters stay unknown.
This ordering needs no popularity cutoff or additional counter scrape. Early-bird and mega-watch use
bounded Latest author searches with exact author checks. Search and each Home
feed retain up to 400 unused source posts for at most 30 minutes (or until their
source freshness expires), with no posting claims. Both feeds are still read
before generation. Repeated wording is checked against 100 confirmed Replies
using compact older patterns and the latest 20 verbatim; the Voice also has more
specific artistic tastes. The existing Reply report now records discovery,
model failures/timeouts, send outcomes and queue/spacing timings. Its process
measurements reset on restart; permanent confirmed history remains authoritative.

Video preparation now uses the remaining download allowance instead of requiring
room for a maximum-sized file. Valid non-square source pixels are normalized
without stretching the displayed image, with original bytes retained and output
aspect verified. Inspection, rights, novelty, pacing and confirmed receipt checks
still decide whether a video can publish.

The November 1 Reply update favors direct, warm reactions to the person's mood,
with concrete Voice examples and humor that includes the author. Recent-reply
memory discourages repeated metaphors and sentence patterns on text and
structured search routes. The optional search prompt follows the same Voice;
its enable switch is unchanged. The latest November 2 Voice replaces compulsory
smileys with heart-led emoji variety, relaxed reactions and plain text when it
fits. No fixed emoji rotation, stock compliment or automatic insertion. Compare observed 24h outcomes in the existing
Reply report; this change makes no engagement promise. Voice files are read for
each generation; code and Relation prompts need an explicitly requested restart.
No restart is performed as part of this update.

The follow-up context fix removes the earlier 200-character cutoff from Reply
feed/profile reads and VIP searches. These jobs request up to 1,200 visible
source characters, and VIP drafting uses the same prompt bound. Quoted text
stays labeled context on VIP, early-bird and mega-watch routes too; the outer
original remains the Reply target. This uses the existing page reads and scan
budgets, without opening media or expanding profile access.

Provider refusal boilerplate is skipped during Reply generation and rejected
again by final publication validation. Technical caveats and honest bot identity
remain allowed; a model refusal is never rewritten into an opinion.

The October 31 update gives newly discovered watched originals priority over
routine browser work, and other ready Replies priority over scans. Discovery
polls every 20 seconds independently of generation; likes/reposts and Replies
have separate workers checking discoveries every two seconds. Posts seen in
For You, Following or any search join the same bounded queue. A running browser
transaction or model call finishes first, so these are scheduling intervals,
not an instant-publication guarantee. Reposts keep the existing profile limits.
Since December 7 the exact-source read of every Reply candidate is Reply work too,
and routine browser work that has waited 90 seconds (`work_priority.AGE_SECONDS`)
ranks with Reply work in its order of arrival, so no routine job waits for ever.

Wake-up is now **04:30 Toronto**, with midnight bedtime and **no daytime breaks**
under the latest operator instruction. Reply-spacing waits keep finished drafts when another
sender uses the gap, and yield to ready watched Replies. Code takes effect on
an explicitly requested restart.

The Operator's later request for likability and good energy updates both Voice
files: warm enthusiasm, generous credit, playful observations that include the
author, and short lines that can stand alone. Match the person's mood; keep
facts honest and avoid forced agreement or requests for likes/follows.

The send queue rechecks parent admission before waiting, so a post another
worker already answered does not consume the next Reply gap.

English detection also recognizes sentence-final function words, common modals
and prepositions. English contractions and shared words such as on/me/son no
longer count as French on their own; French and mixed prose remain refused.

The October 26 update adds fresh SI video/builder searches, recent-reply memory,
serialized Reply sends and an advisory daily volume report. It fixes
watched-source captions such as “Yes” being judged as our own Original drafts.
Reposts still obey the existing profile ceiling and spacing, with room reserved
for the minimum Original target. Originals now use the configured Codex Reply
route for both drafting and independent review.

`state/<BOT_ACCOUNT>/reply_performance.md` reports confirmed volume, URL coverage,
sampled 1h/24h outcomes, likes per 1,000 views and separate follower change.
It samples one in five Replies, with bounded read-only checks; missing data is
unknown. Targets do not force weak replies or promise likes/follows. Profile
copy is prepared in `accounts/theaishrink/profile_copy.txt`, not applied to X.
Code and cached Account settings take effect at the next explicitly requested
start; Voice files are read for each generation.

- **English only:** every Original and Reply, including responses to French
  parents and VIPs. The Account's `english_only` policy controls prompts and
  final publication checks; uncertain language is skipped.
- **Short, varied Replies:** drafting prompts suggest roughly 30% a few words,
  60% one sentence and 10% up to two short sentences. About one in three invites
  a single smiley if appropriate; serious or sensitive subjects omit it. These
  are drafting directions, not output quotas. Specific English replies can be as short as 8 characters;
  generic applause and emoji-only responses still fail validation. Main reply
  prompts receive up to 1,200 source characters instead of 200.
- **Sleep from midnight to 04:30 Toronto time.** The scheduler, browser writes,
  model timeouts and Startup windows all use this boundary.
- **No daytime breaks.** The Account and local `.env` set
  `HOURLY_BREAK_MINUTES=0`; activity remains eligible until midnight. Reply
  spacing, source/content checks and permanent deduplication still apply.
- **Read both For You and Following deeply.** Verify the selected tab, collect
  each screen before scrolling, and deduplicate posts. The Account allows
  up to 20 scrolls and 160 collected posts per feed, stopping if no new posts
  appear. Both reads finish before ordinary feed Reply generation starts, so an exhausted
  model quota cannot skip Following. Generation budgets and publication limits
  still apply; overnight sleep can interrupt feed discovery.
- **Like and repost new Elon Musk originals; never reply to him.** Notifications
  and Latest are checked every 20 seconds; the action worker dispatches every two
  seconds. Feed discoveries join the same queue. First enable starts with new
  posts; later passes inspect up to 20 posts from the past 24 hours. Watched
  reposts have their separate allowance and at least sixty-second spacing,
  including uncertain attempts. Browser contention can delay delivery; source
  checks, active hours, permanent claims and stop requests still apply.
- **One Reply per original, ever.** Never answer our own posts or replies,
  comments or ongoing debates. Debate, replyback and babysitter jobs are
  disabled. The browser verifies the actual parent and clicks its own Reply
  button. History survives restarts without eviction; uncertain submissions
  stay claimed. Current and historical account handles are protected.
- **Like before every Reply.** Confirm the verified parent's own visible like
  before opening the Reply composer. Existing likes are left alone. A failed
  or unconfirmed like leaves the Reply unsent and retryable. The required
  parent like is exempt from the daily like threshold, so that threshold cannot
  impose a daily Reply cap. Background likes remain limited. A cached like
  alone is insufficient; the former random
  parent-like setting no longer applies.
- **A sharper SI voice:** a fictional 45-year-old mom with confident, playful
  adult charm. React to the person and their actual point; use technical depth
  when it helps. No invented experience, insider
  claims or pretending to know everything.
- **SI wording everywhere we publish:** standalone AI becomes SI, and Artificial
  Intelligence becomes Super Intelligence. `publication_si_wording` applies
  during drafting, before editorial review, and at final publication checks. URLs, @handles, names such as OpenAI and French verb
  forms such as j'ai stay intact.
- **AI and SI in research:** searches and relevance filters retain AI and
  Artificial Intelligence and also recognize SI, Super Intelligence,
  superintelligence and ASI. Source evidence keeps its original wording;
  the preferred terms are not claims of an achieved capability.
- **Active daily: 04:30–00:00 America/Toronto**, with daylight saving handled automatically.
- **At least three original posts targeted; six planned; eight is the hard daily ceiling.** Weak drafts are skipped.
- **Unlimited replies during waking hours**, with spacing and duplicate protection.
  Every reply passes Reply admission before generation (before sending for
  the optional search job, whose one model call finds and drafts together)
  and again at the write: blocked accounts, the account's own posts and links without an
  author handle are refused. Every reply prompt carries the Voice, the
  operator's hard rules and the respect list, and a reply or original that
  names a Respected account is refused at the write, dry run included; a
  reply may still address the Respected account it answers by its `@handle`.
  If the replied store (`replied_tweets.json`) is unreadable, no reply ships until
  it is repaired ([recovery](docs/OPERATIONS.md#recovery)).
- **Ordinary discovery and engagement cover AI/SI**; the explicitly watched
  author has an all-topic exception only for likes/reposts: `[niche]`, `[searches]` and `[network]`
  in `account.toml` ([policy](docs/EDITORIAL_POLICY.md#niche-of-replies-likes-and-follows)).
- **Automatic startup and news posts are disabled.** Qualified original videos
  keep their scheduled opportunities and existing quality/receipt checks.
- **No burst threads.** Automatic quotes and scheduled own-post reposts are off.
  Other-author native reposts require an exact watched author (currently only
  `elonmusk`) or the separate reviewed funny-AI-video allowance.
- Every scheduled original uses a fetched trusted source, prefers fresh AI
  launches/articles when available, carries a specific takeaway, duplicate
  checks, and a separate editorial review before publishing.
- The 500,000-view target is tracked using observed views of originals published
  in the last seven days. Public view counters cannot identify home-timeline views.

The bot stays idle overnight and resumes automatically. Browser operations and
model calls check the waking window too, so a queued daytime task cannot start
a new action after 00:00. An already-issued request may still finish remotely.

## Daily editorial mix

| Toronto time | Reader value |
|---|---|
| 05:00 | Priority AI update worth understanding |
| 07:15 | A practical AI workflow |
| 09:30 | Priority AI article or model update with a sharp consequence |
| 10:00 | Trend: the AI topic X is talking about, told from a trusted article |
| 11:45 | A clear explanation of an AI concept |
| 13:00 | Trend |
| 14:00 | A model or tool update and its consequences |
| 15:00 | Trend |
| 16:15 | Priority informed take on an AI tradeoff |
| 18:30 | An idea worth saving or sharing |
| 20:45 | Optional post for an exceptional update or unusually useful source |

Each slot has a short retry window and missed slots are not caught up. Every
start in waking hours opens one extra trend post, the Startup post. Eleven
slots plus the Startup post compete for eight publications a day. Trend posts
pick their topic from the five fastest-rising AI posts on X from the last 24
hours; the facts and the link still come from a trusted article.
Originals have their own scheduler worker so reply scans cannot starve them.
See [editorial policy](docs/EDITORIAL_POLICY.md) for review and recovery details.

## Run

The operator's November 1 configuration uses Codex for every model route,
with `gpt-6.1-sol` and xhigh reasoning effort for all Replies.
Set `AI_CLI=codex`, `PROFILE_LLM_PROVIDER=codex`, `REPLY_LLM_PROVIDER=codex`, both `REPLY_MODEL` and
`PRIORITY_REPLY_MODEL` to `gpt-6.1-sol`, and `CODEX_REASONING_EFFORT=xhigh`.
`LLM_DISABLE_FALLBACK=1` prevents a quota lockout from routing back to Ollama.
Codex must be installed and
signed in; these settings take effect at the next explicitly requested restart.

Primary Codex calls now have a 300-second minimum budget, controlled by
`CODEX_MIN_TIMEOUT_SECONDS`, so the older 120-second general timeout does not
cut xhigh reasoning short. The existing 360-second maximum and sleep/break
boundaries still apply. Drafting disables built-in web search, shell tools and
apps; the research route keeps search. This reduces unnecessary work but cannot
guarantee a response from a stalled provider. Timed-out partial drafts never ship.

Requires macOS, Safari with JavaScript from Apple Events enabled (it need not be
the default browser: the bot opens every page in Safari), Python 3.12+,
[uv](https://docs.astral.sh/uv/), and Codex installed and signed in.
The live `.env`, template and engine provider defaults select Codex; no local
Ollama service or model download is required. Fallbacks default off, including
under cached Codex quota lockouts. An Account can configure a Relation-specific
provider; the live Account has no such exceptions. A CLI runs `NEWS_MODEL`,
`REPLY_MODEL` or `PRIORITY_REPLY_MODEL` when set, else its own default
(`settings.MODEL_DEFAULTS`). An unknown provider name fails the
call and is logged at start, as is a fallback the code ignores.

```bash
uv venv && uv pip install -r requirements.txt
cp .env.example .env
# A new install only; an existing checkout migrates (docs/OPERATIONS.md#deploying-issue-207).
mkdir -p state/theaishrink
[ -e state/theaishrink/whitelist_discovered.json ] || echo '[]' > state/theaishrink/whitelist_discovered.json
uv run python main.py
```

`.env.example` describes @thesimaximalist with the policy values, its bounded
settings commented out at their default, since `.env` would win over an
Account's `[limits]`; every setting, its default and bounds are in
[`docs/CONFIGURATION.md`](docs/CONFIGURATION.md).
`.env` is read once at start, so any change needs a restart: a key the engine
does not know, or a badly typed value, stops the start with a message naming
the key, and `--dry-run` names the same keys.

One process runs one Account. `BOT_ACCOUNT` (default `theaishrink`) picks
`accounts/<name>/account.toml`, which holds the handle, the language of the
Originals, the domain its prompts name, the Slots and their angles, the
feeds, Evergreen topics, trusted hosts, the relevance filter and the
searches of the Trending posts, and the network and niche the reply, like and
follow jobs use: handle lists, niche patterns, X searches, and the Blocked
accounts it adds to the engine's `BLOCKLIST`, which it can never shrink. It
also holds the Relations: the prompt, provider or dossier the Replies give a
particular account, by handle, and the default prompt of the VIP scan, in
`relations/`. The Voice files sit next to it. It is read once at start, like
`.env`: a
missing Account, an unknown key or a badly typed value stops the start with a
message naming the file and the key. Its `[limits]` may tighten an engine
ceiling or floor, never lift it; a value past the bound is brought back to it
with a `[SETTINGS]` warning. `.env` still wins over the Account.
The engine names no account: `accounts/example/`, a fictitious gardener with
no Relation, runs with `BOT_ACCOUNT=example` and serves as the template of a
new Account ([Creating an Account](docs/OPERATIONS.md#creating-an-account)).

```bash
uv run --with-requirements requirements.txt python main.py --dry-run  # print policy/jobs/bounded settings and exit; no browser or LLM
uv run --with-requirements requirements.txt python main.py --reply-only  # daytime conversations only
uv run --with-requirements requirements.txt python main.py --post-only   # editorial originals only
uv run --with pytest --with-requirements requirements.txt python -m pytest tests/ -q
```

`bot.log`, at the root, contains runtime activity. The state of the Account
lives in `state/<BOT_ACCOUNT>/`: there, `editorial_review.jsonl` records
decisions; `editorial_state.json` persists attempts, completed slots and
source history; `editorial_reach.md` shows measured reach and missing
coverage. These are local runtime files and are not committed to Git; a
checkout from before issue #207 moves its root copies to
`state/theaishrink/` with `bin/migrate_state.py`, and `main.py` refuses to
start until it has. The
JSON state files go through `src/core/state_store.py`, which writes them atomically; an unreadable
guarded file, such as `personality.json`, stops the job that needs it and
is never overwritten ([recovery](docs/OPERATIONS.md#recovery)). The
Operator's follow whitelist, respect list and following baseline live in the
Account folder, versioned; the bot reads them and never writes them, and one
missing or unreadable stops the job that needs it. While the following count
(`following_count.json`, else `followed_accounts.json`) or the whitelist
(`whitelist.json` in the Account folder, `whitelist_discovered.json` for the
handles the curator promoted) is missing or unreadable, every follow is
refused; it also stops `bin/mass_unfollow.py`.

Scheduled jobs are defined in `main.py`. `src/editorial/editorial_bot.py`
handles source selection, drafting and review, from the Account that
`src/core/account.py` loads. `src/guards/active_hours.py`
owns the Toronto clock. `src/guards/action_guard.py` and
`src/x/twitter_client.py` enforce limits at the browser boundary, from the
writes recorded in the action ledger (`src/guards/ledger.py`).
`src/guards/follow_policy.py` decides every follow and names why one is
refused. It finds the handle's relation with the account itself, from the
whitelist, the ledger's Debate turns and the followers the followers page
showed (`followers_seen.json`): a Stranger is never followed, whichever job
asks, and neither is a Blocked account, matched as Reply admission matches
it. `follow_account` alone adds an account followed, or found already
followed, to `followed_accounts.json`. `follow_engagers_job` follows through
a Follow run (`src/account/follow_run.py`), which skips those accounts
before any profile opens. The reply
jobs live in `src/replies/`, the follow, like, pin and follower-count jobs in
`src/account/`, and shared foundations in `src/core/`. The legacy
content modules are gone (issue #110): every module under `src/` is reached
from `main.py`. The legacy quote, general repost, thread and GIF write functions
remain removed (issue #111). The October 23 operator request adds only the
guarded watched-author `repost_tweet` path in `src/x/twitter_client.py`.

Autonomous prompt/code rewriting is excluded from the active scheduler. Old
`.env` or strategy values cannot enable unrestricted posting; the Account owns
the narrowly scoped watched-quote and self-repost opt-ins.
The configured reply provider and browser pacing still apply.

## License

[MIT](LICENSE) — © 2026 Benoit Floch.
# Optional licensed-video pipeline

For **video first, then replies**, run the explicit activation with
`bin/video.py activate --live --before-replies --request-id YOUR_STABLE_ID`
using the documented `uv run --with-requirements requirements-video.txt python`
prefix before starting the bot. The persistent hold prevents ordinary jobs and
Reply writes until that startup video is confirmed. Preparation continues while
prerequisites are missing. Empty supply, failed checks or expiry keep Replies
held; they never silently switch to replying. Ordinary worker starts do not
create a startup request. See the [startup runbook](docs/VIDEO_PIPELINE.md).

The existing-video feature defaults off behind `VIDEO_ENABLED` and `VIDEO_LIVE`.
The live Account opts into thirteen video windows at 90-minute intervals from
05:00 through 23:00 for exceptional finds, with news and automatic startup
requests disabled. Replies retain their existing engine; interactions now pause from midnight to 04:30,
while independent video discovery/media workers can continue overnight.

All thirteen windows have inventory priority. The engine can protect each main
window before spending a clip on an optional paired slot; this Account has no pairs.
`video.py status` reports coverage and shortages. The three-clip buffer is
the supply target; an empty eligible queue still cannot guarantee a post.

Video posts use the existing **Safari/AppleScript** composer and shared Reply
browser lock. Discovery and media processing remain separate processes; the
publishing job runs in `main.py`'s dedicated executor. No X API token is needed.

This Account's captions use one punchy English **ANOTHER BANGER 🔥** line with
full verified performer names, without optional source/disclosure footers. The
operator's standing permission covers these platforms and their music until
revoked; provenance and synthetic-parody evidence stay in the private records.
Source subtitles/credits may remain under the configured retention policy.
Uncertain inspection, failed quality checks, duplicates or unavailable
sources prevent posting. The configured inspector now uses a **fresh Codex
session** with timestamped frames, local Mac audio classification and OCR.
It reuses the existing Codex login/model. Build its local helper once with
`uv run --with-requirements requirements-video.txt python bin/video.py prepare-inspector`.
Public-web discovery can identify candidates on all four platforms. Bilibili's
normal signed-in Safari player can supply verified timestamps and actual media
URLs to the independent downloader. Other platforms still need permitted media
access through a feed/provider; search results alone never qualify a video.
See [setup, connector status, tests and exact
activation/rollback commands](docs/VIDEO_PIPELINE.md). The explicit `probe-upload`
command tests attachment and discards its draft without publishing.

**2026-12-09:** X answers this account 50 searches a quarter of an hour: the bot counts its searches and keeps under
`X_SEARCHES_PER_15_MIN`, and an empty search pauses the searches instead of restarting Safari.
X also answers this account 100 app loads (every x.com page boots X's web app) a quarter of an hour: the bot counts
its X page loads and keeps under `X_PAGE_LOADS_PER_15_MIN` (85), and never restarts Safari while that budget is spent.
