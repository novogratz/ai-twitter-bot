2026-12-16, 21:35, one coach tab — Benoit: "bro why its broken". From 20:50 X pages timed out and one Reply shipped in the hour (25 an hour before). Safari held four copies of the coach's grok.com page, seven web processes at 65 to 80% of a core each, and the swap was full. `coach_page.read_grok` took a page too slow to answer in 10 s for a missing one and opened it again; each copy made the next read slower.
- The coach page is opened only when Safari shows no such tab ("__no_tab__"), never on an empty answer.
- `tab_trim_job` keeps the first coach tab and closes every other copy (`safari.close_extra_tabs`).
- Safari was quit and reopened by hand at 21:27 with one X tab and one coach tab; the login survived.
Grok Imagine and redothat stay off. No DMs.

2026-12-16, 18:20, the coach's Replies before his reposts — Benoit: "lets fucking push hard on replies we are so late with the si coach", "clean the si coach stuff asap". After the 18:02 restart the coach's turn sent no Reply in four minutes: each post's Repost rode with it, ahead of the Replies behind, and three posts "Already reposted" each waited out the shared clock, then restarted it.
- A turn that pressed nothing (REFUSED or FAILED: already reposted, a page X never drew) hands the clock back to the last real action (`action_pace.spared`); only an action that left the page, or may have, starts the next gap. The pace of real actions is unchanged.
- The coach's Reposts come after the turn's Replies and likes, four a turn at most (`coach.REPOSTS_PER_TURN`), and a post waiting only for its Repost no longer holds the usual loops (`coach.has_pending`).
- A repost shipped or refused is not opened again in the same process.
- In the coach's order, a post or comment answered before, or whose line will not be sent (emoji alone, the words of a recent Reply), goes with the likes (`coach.ordered`): eight such posts were liked first, 45 s each, ahead of 164 comments. 
- A comment page read before X has drawn the comment itself is read again, as for its parent (`_comment_page`): at 18:19 a comment directly under our post was refused 'comment_position' and liked only.
Grok Imagine and redothat stay off. No DMs.

2026-12-16, 17:50, X's reply box is a page now — Benoit: "fix it", "restart the bot", "let us know in channel when it is fixed". The last Reply had shipped at 11:58 (232 that day until then, none after; likes went on). At 12:00 X changed its web app: the Reply button opens /compose/post, and the coach's Reply link /intent/post, as a page of its own. No dialog, the reply box and the Reply button in `main`, one compact copy of the parent with no link to its status, and the post itself no longer on screen; after the send X goes to Home and shows "Your post was sent. View" for about five seconds. Every check around a send looked for a dialog over the post.
- The coach's link: `grok_imagine._COMPOSER`, `focus_editor` and `twitter_client._COMPOSER_LEFT` take the page's own reply box on /compose and /intent (the Grok session, 17:25).
- Ordinary Replies and comment answers: `_reply_target(composing=True)` and `_comment_target(composing=True)` accept that page when it holds one reply box and one copy of this author's post (for a Reply, with the text it was written for). What the page no longer shows was read on the post's own page by the read that clicked Reply, in the same write, and stands for four minutes (`_click_reads`, `_comment_clicks`, `_PAGE_MEMORY_SECONDS`): the video, the comment's place under our post. A reply page without that read sends nothing.
- The like floor at the send: a count that met the floor on the post's page stands when no count is on screen (`_likes_seen`: the reply page, or the heart redrawn after our like). A real count under 3 still refuses.
- The receipt: `reply_metrics.capture` first reads the toast's link, one own status made since the send. Home draws none of our Replies, so every send read "outcome uncertain".
- While the coach's Replies failed, `coach.catching_up` held the usual loops for three hours after each restart.
- Four Replies of 17:36 to 17:40 (to @spacex, @demishassabis, @wendy1231, @lindaannemurphy) went out before the receipt fix: pending in the Reply budget, no ledger row, never resent.
- Not done: the GIF picker, `grok_imagine.click_post` and `discard_composer`, the video composer, quotes and news still look for a dialog. A Reply ships without its GIF; the others are off or paused, and must be read live before they come back.
Grok Imagine and redothat stay off. No DMs.

2026-12-16, 17:20, a liked post's count is read after the heart — Every Reply since 13:32 liked its parent, then died "below the required observed likes": X's liked button says "Liked" before the count returns to the label, and a missing count refuses. The like read now takes the button's own number, then the action group's "N likes", then X's favorite_count for that status, and looks again twice when the count is still missing. A real count under 3 still refuses. Grok Imagine and redothat stay off. No DMs.

2026-12-16, 09:20, Telegram back, the video factory paused — Benoit: "just do it for me man go on web.telegram". The bot is @thesimaximalistbot, in his private channel of the same name (its token is in `.env`). `lab_chat.poll` now reads channel posts: they carry no sender, only administrators can post there, so they are his. "pause" or "stop" from his phone arms the kill switch (`faceswap._pause_for_operator`); a restart still takes the Mac. `bin/banger.sh pause` follows his message of December 14, 20:47: "Please stop doing the post yourself Just do the si coach and then your normal loop on replies". `bin/banger.sh resume` brings it back when he asks.

2026-12-16, 08:57, 1,500 Replies a day, evenly spaced — Benoit, told that 1,500 a day is about the pace of the hour before the flag: "nah man we use to do 1500 per day it was ok you just went too crazy". Locally `ACTION_GAP_SECONDS=30`, `ACTION_GAP_JITTER_SECONDS=30`, `MIN_SECONDS_BETWEEN_REPLIES=30`, `REPLY_JITTER_SECONDS=0` (the shared clock adds the random part) and `X_PAGE_LOADS_PER_15_MIN=70`: one post every minute or so, never a burst. These replace the numbers of 08:55 and 08:33.

2026-12-16, 08:55, started again at a slower pace — Benoit: "do all replies and everything today just slow down the pace a bit although we should do 1500 replies a day". Safari was logged in and showed no account check. Locally `ACTION_GAP_SECONDS=45`, `ACTION_GAP_JITTER_SECONDS=75`, `MIN_SECONDS_BETWEEN_REPLIES=45` and `REPLY_JITTER_SECONDS=45`: about 34 posts an hour. 1,500 a day needs 62 Replies an hour around the clock; the flag came after a day of 201 Replies and an hour of 61. The ceiling stays 1,500, and the faster pace is his decision.

2026-12-16, 08:33, paused; one slow clock for every action — Benoit: "pause bot", "you go too fast", then "space likes and comments like a real person we got flag as a bot ... to authenticate again". The pace was the problem: Replies 8 s apart, likes and reposts with no shared spacing, a median of 15 s between two actions and 181 in the busiest hour.
- `src/guards/action_pace.py`: likes, hearts, Replies, reposts, quotes and follows share one clock. A new post waits `ACTION_GAP_SECONDS` (60) plus up to `ACTION_GAP_JITTER_SECONDS` (120) after the last action, about 30 posts an hour at most; the Reply after the like on the same post waits 6 to 20 s. It holds for the coach, the watched author and every job, and survives a restart.
- Locally `MIN_SECONDS_BETWEEN_REPLIES=60`, `REPLY_JITTER_SECONDS=60`, `X_PAGE_LOADS_PER_15_MIN=50`, feed sweep and direct search every 10 minutes. This replaces every "push hard" pace below.
- `src/x/account_hold.py`: when one of Safari's tabs is on X's own login or account-check page, nothing more opens or is sent on X until Benoit has answered it by hand and the bot is started again. The bot never answers that check.

2026-12-16, 08:28, Grok Imagine and redothat paused for a week — Benoit: "lets pause grok imagine and redothat temporary for a week". `CREATIVE_ENABLED=0` and `FACESWAP_ENABLED=0` stay until 2026-12-23. Nothing turns them back on by itself: on or after that day, ask him, then set them in `.env`.

2026-12-16, 08:25, the coach's backlog first, a Safari that opens nothing, the lost settings — Benoit: "we are extremely late on our si coach ... prioritize this when you start the bot - then when you are done do your usual loops", praise Elon everywhere, "dont ... repeat messages of others when you reply and dont sound like a bot", full autonomy, no DMs. From 02:39 to 08:11 nothing was sent.
- Safari opened no X page (tabs on "blank", the coach's buttons "opened no X page in 12 s"). Each failed load still counted, so X's page budget read as spent, and `safari_hygiene.restart_safari` refuses a restart on a spent budget: it never came back. `page_loads.dead()` is true when at least 12 X pages opened over 20 minutes and none drew (X's own limit ends with its 15-minute window). Then the budget no longer blocks the restart, `tab_trim_job` (`safari_hygiene.run_tab_care`, every 5 minutes) does it, and the Telegram group is told.
- The `.env` written on December 14 held only some 25 keys. Everything else ran on the coded defaults: no hidden-tab reads, no reader tab, coach lines not verbatim, no growth follows, no quote answers, the Elon watch every 40 s, Replies on Codex. Not one ordinary Reply shipped from December 14 to 16 (about 1,000 "full source unavailable"). The agreed values of `local_settings.env.example` are back. Not restored: Grok Imagine, redothat, video shares, `POST_CLEANUP_*` (it deletes posts, so Benoit decides) and the Telegram token, which is not on this Mac.
- After a start, until the coach's list is done once (three hours at most, `coach.catching_up`), only the coach and the read of our Replies tab open X pages. Then the usual loops run beside him; his work keeps the watched author's priority. This replaces the December 15, 21:26 rule, under which the Elon watch waited behind every report.
- The coach sends a report in parts, each with its own header ("8:01 AM Toronto · part 2/9"), and only the last part was read: 36 of the 8:01 AM report's 350 actions. `coach.latest_report` joins the parts. His outward posts are answered up to 24 hours old (`MAX_PICK_AGE_HOURS`, was 6).
- A coach line of emoji alone, or with the same words as one of our last 50 Replies ("haha" went out again and again), is liked only, and the comment pass writes its own answer. A Reply holding five of the post's words in a row is refused (`recap_refusal`), the coach's lines on posts included.
- Two searches for posts about Elon with AI, Grok or xAI, and a line on Elon in `voice_en.md`.
- Telegram: with face swaps off, "status" gives the coach's list and the day's Replies and likes.

2026-12-15, 21:26, the coach and our own Replies — Benoit: "do everything from si maximalist coach", then "push hard on your side as well". While a report still has an action, the coach, the feed sweep, the searches, the comment answers and a watched Reply may open an X page. A watch or a repost waits, so it does not spend those loads. Our pace stays at the floor: 8 seconds, no jitter, feed every minute, searches every 2, daily ceiling 1,500. The coach stays at 30 Replies and 60 likes a turn. Grok Imagine and redothat stay off. No DMs.

2026-12-15, 21:21, no sleep for 4 days — Benoit: "no sleep for 4 days". `AWAKE_72H_START=2026-12-15T21:21:00-05:00` and `AWAKE_WINDOW_HOURS=96`: awake until 2026-12-19 21:21 Toronto. Restarts do not extend it. The usual 23:30 bedtime returns after that. Tonight's pace stays: 8 seconds, no jitter, feed sweep every minute, searches every 2 minutes, coach at its ceilings, daily ceiling 1,500. What a Reply says stays. Grok Imagine and redothat stay off. No DMs.

2026-12-15, 20:47, push hard tonight — Benoit: "push hard tonight". The feed sweep goes to its floor, every 1 minute (`FEED_SWEEP_INTERVAL_MINUTES=1`). Replies stay at 8 seconds with no jitter. The night of 2026-12-15 stays awake through 04:30. Searches stay every 2 minutes: X's search cap was already full. The coach stays at its ceilings. The daily ceiling stays 1,500. What a Reply says stays. Grok Imagine and redothat stay off. No DMs.

2026-12-15, 20:45, no sleep tonight and push harder — Benoit: "dont sleep and push harder". `SKIP_SLEEP_NIGHT_DATE=2026-12-15`, so it stays up from 23:30 through 04:30. Reply spacing is the floor with no extra wait (`MIN_SECONDS_BETWEEN_REPLIES=8`, `REPLY_JITTER_SECONDS=0`). Searches stay every 2 minutes and the feed sweep every 2: X was already at 76 of 85 page loads and 34 of 44 searches, and opening more pages was failing. The coach stays at its ceilings. The daily ceiling stays 1,500. What a Reply says stays. Grok Imagine and redothat stay off. No DMs.

2026-12-15, close some Safari tabs from time to time — Benoit: "just make sure you close some of the safari tabs from time to time". `tab_trim_job` every 5 minutes closes up to eight leftover X tabs. The front tab, the reader, one home tab, and every tab that is not X (the coach, ChatGPT, Telegram) stay. Grok Imagine and redothat stay off. No DMs.

2026-12-15, push hard today — Benoit: "push hard today". Spacing stays at the floor (`MIN_SECONDS_BETWEEN_REPLIES=8`, `REPLY_JITTER_SECONDS=4`). The feed sweep moves from 8 minutes to 2 (`FEED_SWEEP_INTERVAL_MINUTES=2`). The daily ceiling is 1,500 and the advisory target 1,200–1,500. Search stays every 2 minutes. The coach stays at its ceilings (read 5, 30 Replies, 60 likes). What a Reply says stays. Grok Imagine and redothat stay off. No DMs. Sleep is still 23:30–04:30; the night of 2026-12-14 was the skipped one.

2026-12-14, 20:10, the night ZIP is a button the page does not call a button — Benoit: ChatGPT's posts first, then the coach, no sleep tonight, push hard. The 5 PM file was on the page the whole time, on a span with role button labelled "Download the agent ZIP", and the factory only read links and buttons, so every look said it was not there. It now clicks that control too. The file is today's queue with zero videos: the report says none qualified and to import nothing, so nothing from it posts. Locally `SKIP_SLEEP_NIGHT_DATE=2026-12-14`, `MIN_SECONDS_BETWEEN_REPLIES=8` and `REPLY_JITTER_SECONDS=4` (the account file still says 25 and 35). Grok Imagine and redothat stay off. No DMs.

2026-12-14, 18:47, a spent page budget waits — Benoit: the report was late, then "Go push hard". The 6:34 PM report met X's page limit and the coach marked every remaining post unreadable in one second, then asked Safari to restart on each failed like. A coach read or like that does not fit the page budget stops the turn and keeps those actions for the next one. The 8 and 4 reply spacing was not in `.env` yet; it loads with the 20:10 restart. Grok Imagine and redothat stay off. No DMs.

2026-12-14, 18:26, the coach's one-line actions — Benoit: "prioritize the SI coach on grok". `COACH_CHAT_URL` points at the SI Maximalist Coach page, with `COACH_READ_MINUTES=5`, `COACH_REPLIES_PER_REPORT=30` and `COACH_LIKES_PER_RUN=60`. The 6:20 PM report puts the Reply and the Like on the @handle's own line, and the Reply link's label is the line itself. `coach.actions` reads that line (a label of "Reply" is the older reports; a Quote link is still left out) and treats "already liked" the same as "liked already". The submit check uses that same coach length (40 words, 220 characters): the first line was admitted, then refused at the watched-author limit of 12 words and 90 characters. Grok Imagine and redothat stay off. No DMs.

2026-12-14, Grok Imagine and redothat stay out — Benoit, after the Daily Banger Factory: take Grok Imagine and redothat.ai out of the loop for now. `CREATIVE_ENABLED=0` and `FACESWAP_ENABLED=0`, with the Imagine, startup, coach-extra, face-swap post and face-swap start ceilings at 0. The studio job and the face-swap job are not scheduled. Replies, the coach and the factory stay. They come back only when he asks.

2026-12-14, Daily Banger Factory — Benoit asked for the whole video day to run itself: ChatGPT's existing 05:00 task (Daily Banger Factory) prepares up to ten attributed AI meme videos, and from 06:00 the bot downloads that ZIP in the signed-in ChatGPT tab, checks each file, and posts the ones that qualify. `BANGER_FACTORY_ENABLED` adds `banger_job` (every minute, its own worker, `src/banger/`). It shares the reply bot's Safari lock. It never types in ChatGPT and never starts a second task. A video posts only when today's queue names someone in `accounts/<account>/banger.toml`, the caption already credits the creator and says it is AI, `x_check` says it is not already on X, and ffprobe accepts it: 1920×1080 or 1080×1920, about 60 fps, H.264, AAC when the source has sound. A repair scales with Lanczos and interpolates with `minterpolate` only when the aspect already fits. It never crops, pads, or draws a watermark. Fewer qualifying files means fewer posts. Slots run 07:00 to 19:00 Toronto and nothing posts after 19:30, one video a turn, at least `BANGER_MIN_GAP_MINUTES` apart. A late queue moves onto the slots still ahead. The ledger action is `banger`, outside the eight profile posts a day, capped by `BANGER_PER_DAY` (10). An upload with no receipt stays uncertain and is checked on the profile before one retry. A second uncertain upload pauses the factory. An X account warning pauses it. Three publish failures in a day pause it. `bin/banger.sh pause` and `resume` do that without stopping Replies. The daily note is a file at 19:30 (`~/BangerFactory/logs/`), not a message, unless the queue is still missing at 08:00, ChatGPT is signed out, or publishing is paused for a warning or repeated failures. Grok Imagine, redothat and DMs stay off. The switch and `BANGER_CHATGPT_CHAT` load on the next start. No public test post.

2026-12-14, the coach as far as he goes — Benoit: "use grok bot coach as much as you can you can also chat with him to improve his report". Locally `COACH_READ_MINUTES=5` (the floor, was 10), `COACH_REPLIES_PER_REPORT=30` (the ceiling, was 20) and `COACH_LIKES_PER_RUN=60` (the ceiling, was 30). A post with a ready Reply is done before the fresh comments, and the likes after those (`coach.ordered`): the 6:06 AM report's hundred comments were mostly replies to our own Replies, liked only, and they filled the turn while the outward lines waited. The coach was told, on his grok.com page, to lead with outward replies and big friends, to keep first-level comments only in the comment list, and to park replies to our Replies in Like only at the end. Grok Imagine and redothat stay off. No DMs.

2026-12-14, push hard — Benoit: "restart the bot and push hard". Locally `MIN_SECONDS_BETWEEN_REPLIES=8` (the floor) and `REPLY_JITTER_SECONDS=4` (10 and 8), `DIRECT_REPLY_INTERVAL_MINUTES=3` and `FEED_SWEEP_INTERVAL_MINUTES=2` (6 and 4), `COACH_REPLIES_PER_REPORT=20` (12). The daily ceiling stays 1,500. X's page budget still waits a Reply, it never fails one. What a Reply says stays. Grok Imagine and redothat stay off. No DMs.

2026-12-14, today's conversations, then a restart — Benoit: "today I give you full autonomy... except sending DMs... start the bot... searching for new content... more followers and more replies". No DMs. The search rotation adds today's talks (GPT-6.3 Astra, Gemini 4 and Nano Banana, Claude Fable, the OpenAI maths proofs, Grok in Tesla, Unitree robots with Claude or Codex) to `latest`, `replies` and `hot_tab`, each alternative still on the AI niche. Grok Imagine and redothat stay off. Restarted so this and the follower settings load.

2026-12-14, followers and likes — Benoit: "goal is to get lots of followers and likes". Ordinary Replies prefer the big AI authors when several posts are ready (`REPLY_PRIORITIZE_LARGE_ACCOUNTS=1`: they come first, then likes, still one author per round). Follow-backs of accounts that liked or reposted us are at the ceiling, `FOLLOWBACK_BIG_PER_DAY=20`, relevant picks `GROWTH_FOLLOWS_PER_DAY=20`, `MAX_FOLLOWS_PER_DAY=40` (the coded ceilings; the old mass-follow push stays retired). The voice asks for the line they would like and never a follow ask; that file is read on every draft, so it is already live. The three settings load on the next restart. The process started at 06:30 still has large-account preference off and 15 + 15 follows. Grok Imagine and redothat stay off.

2026-12-14, 06:30, started — Benoit: "go". `.bot_disabled` cleared and the bot started through `bin/run.sh`. The log: broad discovery, 1,500 Replies a day, target 1,200–1,500, 10 s plus 0–8 s jitter, awake until 2026-12-18 23:00. Studio and face swaps are not scheduled. The coach was liking at 06:31.

2026-12-14, replies that sound cool — Benoit, after the morning's captions: "be cool man", then "review the messages and update them yourself so it sounds cool and we start getting better at twitter". The lines that landed ("The $200 invoice saw MiniMax and kept walking", "Monday meme duty and I'm already late", "Spraying a mailed scent recipe is unhinged") are the voice now, in `voice_en.md`, the style cards and the comment answers. `reply_selection.slop_refusal` also refuses the performed feelings that still shipped ("has me grinning", "took over my scroll", "my kind of", "such a relief"). The coach's line is still sent as written.

2026-12-14, Grok Imagine and redothat generation off; Replies pushed; no caption slop — Benoit: "remove grok imagine and redothat generation from the algo lets focus on replies and on si coach", then "lets push hard today on replies make sure you sound like a human all the time not a fucking slop bot". Locally `CREATIVE_ENABLED=0` (the studio job is not scheduled: no Grok Imagine, no news take, no everyday story, no coach post idea) and `FACESWAP_ENABLED=0` (no remake starts, checks or posts; a link in the lab group is not queued, and the half-hour report does not read X). The coach's Likes, Replies and Reposts stay. `MIN_SECONDS_BETWEEN_REPLIES=10` and `REPLY_JITTER_SECONDS=8` (15 and 15), targets 1,200 to 1,500 (900 to 1,300), the daily ceiling still 1,500. The morning's Replies were captions ("is living in my head", "is the bookmark calling me", "pause the scroll", "such a sweet path", "the encouragement I needed"): `reply_selection.slop_refusal` refuses that stock, one rewrite as for any text refusal, and the coach's own line still goes out as written. A text a person would send is unchanged. Started at 06:30 on Benoit's "go".

2026-12-14, 00:30, a coach report read again without its links keeps its full read — At 00:14 the coach page was
reloaded after 40 minutes without a new report and read before its links were drawn: the 11:08 PM report came back
with 0 actions ("Nothing to act on in report 11:08PM"), which the lab group's issue alert reports as an unreadable
coach, ten minutes after a full read of the same report (73 comments, 72 ready Replies). A read of the same report
that finds no action after one that found some (`coach._read`) keeps the full read's actions, logs "read without its
links", and reads the page again a minute later; a new report with no action is still reported.

2026-12-13, 23:30, four more dance searches — Benoit in the lab group at 22:59: "try face swaps with Elon or Trump
For the next 5 days all day all night". From the 23:15 restart every face-swap search found only clips already tried or
declined at the opening frame (11 of the day's 37 searches found a usable clip), and no remake started. creative.toml
`faceswap_queries` adds four dance searches (partner dances, dance practice and covers, street and happy dances, robot
and tap dances), 16 in all, each still leaving out film, interviews and podcasts, in English, from 2,000 likes.

2026-12-13, 23:05, face swaps on Ref2VA, five nights awake — Benoit in the lab group at 22:59: "Alright so try face
swaps with Elon or Trump For the next 5 days all day all night", after posting by hand the pizza remake of Kaia's
Trump made that evening on redothat's Ref2VA recipe (v21: 5 s parts, pinned join, keys pinned, a launch line naming
only what is always on screen). The face-swap job started every remake on Auto, then Viggle on its refusal: none of
the evening's redothat work (#54 5 s parts by default, the guard's re-renders on a seam or hidden cut #56, a
drifting part's end #65, a stranger's face or the copied grey veil #68) reached it. `FACESWAP_RECIPE` (blank by
default, Auto as before) names the recipe `faceswap._start` passes to `redothat.submit`, which picks its newest
version on step 3; locally `FACESWAP_RECIPE=Ref2VA`. The awake window's length is a setting,
`AWAKE_WINDOW_HOURS` (72 by default, 168 at most); locally `AWAKE_72H_START=2026-12-13T23:00:00-05:00` with
`AWAKE_WINDOW_HOURS=120`: no sleep from tonight to December 18 at 23:00 (it replaces the window of 20:50, which
began on December 14). Every rule on what a face swap posts stays (9/10, likeness, source following).

2026-12-13, 20:50, four nights awake, Replies 15 s apart plus up to 15 s — Benoit in the lab group at 20:45:
"let’s not sleep tonight on the response bot and let’s not sleep for the next 4 days", "Let’s push hard on replies my
man". From 19:47 to 20:47 the bot sent 51 Replies (30 ordinary, 16 coach, 5 comment answers) and waited out the Reply
spacing before 46 of them (25 s on average): the spacing of 11:00 was the limit, with X's page budget close behind (69
to 75 of 85). Locally `MIN_SECONDS_BETWEEN_REPLIES=15` and `REPLY_JITTER_SECONDS=15` (20 and 20), and
`AWAKE_72H_START=2026-12-14T23:00:00-05:00` beside `SKIP_SLEEP_NIGHT_DATE=2026-12-13`: no sleep the nights of December
13 to 16, the usual 23:30 bedtime again on December 17. X's page budget (`X_PAGE_LOADS_PER_15_MIN`, 85) is unchanged:
past X's own 100 a quarter of an hour every X page stays black (2026-12-09). Every rule on what a Reply says stays.

2026-12-13, 17:30, our Replies tab read at Reply priority — From 13:00 to 17:20 the read of our Replies tab
(`manual_replies_job`, every ten minutes) came back "Replies tab unreadable" 25 times in 27: it ran as routine work,
which X's page budget refuses from 55 of 85 loads, and the Reply lanes kept the count above that ("X page waits (60 of
85 ...)"). A post Benoit answered from his phone stayed open to the bot (the page check at the Reply click still
caught it). `manual_replies.sync_manual_replies` now reads at Reply priority, as the comment pass reads its pages
(2026-12-12, 15:30): one page load every ten minutes. At 17:55 it met the whole Reply share in use (75 of 85, the coach
21 and the Elon watch 14): it now waits up to 150 s for room (`PAGE_BUDGET_WAIT_SECONDS`), as a Reply send does.

2026-12-13, 16:05, a comment of emoji alone is answered with emoji — Benoit in the lab group at 16:00: "when people
reply to our post with smileys or emoticons let's reply also with smileys or emoticons please create pr merge it push
it restart twitter bot". This reverses the like-only rule of 2026-12-12, 15:50 for comments under our posts. The comment
pass (`commenter_thanks`) answers a comment of emoji alone with emoji in its mood (laughing, love, hype or wow, else a
heart; `emoji_answer`, no model call), never one of the last three answers; `thank_commenter` likes it first, as every
comment it answers. At the chokepoint, `judge_thanks(emoji=)` admits emoji alone only when the comment the page shows is
emoji alone (`content_guard.wordless` on its text); any other comment answer, and every ordinary Reply, still needs
words. A comment of emoji alone that the coach lists is liked through its button and answered by the comment pass, never
with the coach's line.

2026-12-13, 14:50, a face swap that loses its person for one second is not posted — The rule of 12:30 waited for
2 s of samples in a row under the person's floor. Looked at frame by frame, Kaia's Trump on the pizza post (8e683575),
the take it let pass, shows the source's Elon for 1.25 s at 3.3 s (the one-frame-a-second sheet had cropped it away),
and a take on another seed (c2c3c56e) shows a generic face for 1 s at 17.75 s and again at 28.25 s; every remake
posted since December 10 dips 0.5 s at most. `FACESWAP_LIKENESS_LOST_SECONDS` defaults to 1 (2): over the 26 logged
measures it still changes only the December 11 remake that turned into the profile's portrait.

2026-12-13, 13:45, step 2's new profile tiles — From release 2026.12.13.9 redothat's step 2 asks "Who plays? Tap
profiles in order" (two people at most): each profile is a checkbox in a `label.carte-fiche-flux`, the name in
`.carte-fiche-flux-nom`, redothat's own profiles badged "Character" or "Example", 24 a page (35 that afternoon) under
the list's "Load more". The bot looked for a profile radio, found none and ended every start "profile ... not found"
("the page lists []"); the Account's own Trump profile ("Trump") sat on the second page, and a Character named Donald
Trump and one named Jensen Huang had joined the grid beside the Account's own. `redothat._pick_profile` loads every
page, reads the tiles (id, name, badge), ticks the one asked for alone (by name or by id), and of several tiles of one
name takes the Account's own (no badge), else none. Checked live without starting: "Donald Trump" ticked the
Account's own (ac118ba2), "Trump" by id on page two.

2026-12-13, 13:25, a remake can start on its own seed — Benoit at 11:44: "get Trump delivering the pizza perfectly
redo it multiple time until you are satisfied". Every launch on a redothat version takes the version's default seed
("Seed 2" on the generation page): a second take of Kaia's Trump on the same settings (e9a5c87d) came back nearly the
same as the first (8e683575: average PSNR 30.6 dB, the same red ties on the same seconds), no redo at all.
`redothat.submit(..., seed=)` sets step 3's `input#graine` (a whole number from 0 to 2**31 - 1, read in redothat's
remake form) before Start; a seed step 3 does not take starts nothing, one out of range opens nothing. The face-swap
job's own starts keep the version's default.

2026-12-13, 12:30, a face swap that loses its person for seconds is not posted — A Ref2VA remake of our pizza post
(a4c92372, the mission of cd67958b) lost Trump in three of its 3-second parts, where a generic dark-haired face took
his place (seen one frame a second), and still measured a likeness median of 0.48 against his floor of 0.35: the
median gate would have posted it. With the likeness check on, `faceswap._unlike` also refuses a remake whose samples
run under the person's floor for `FACESWAP_LIKENESS_LOST_SECONDS` (2) in a row, samples without a face neither
counting nor breaking the run ("the face stops looking like ... for 2.5 s in a row"). Over the 26 measures the bot
logged since December 10 it changes one verdict: the December 11 remake that turned into the profile's portrait
(c31f1f88, median 0.81, 3 s; the review's 4/10 had kept it off X). Kaia's Trump on the same clip (8e683575) dips
1.2 s at most, the posted Leverkusen remake (4b35d9bd) 0.5 s; both still pass.

2026-12-13, 11:00, Replies 20 s apart plus up to 20 s — Benoit in the lab group at 10:25: "Yeah I want to push harder
and do more reply". After 10:32 (the comment pass no longer opens mentions deeper in a thread) Safari was 26% free, and
the Reply lanes waited 30 to 57 s with drafts ready: the spacing of 09:20 was the limit (about 35 sends an hour, coach
Replies included). Locally `MIN_SECONDS_BETWEEN_REPLIES=20` and `REPLY_JITTER_SECONDS=20` (30 and 30). X's page budget
(`X_PAGE_LOADS_PER_15_MIN`, 85; 74 used at 10:47) is the next ceiling: past it a Reply waits, it never fails. Every rule
on what a Reply says stays.

2026-12-13, 10:45, the coach's longer lines; mentions deeper in a thread are not opened — Benoit in the lab group
at 10:25, asked about the coach lines dropped for length: "Yeah I want to push harder and do more reply", "I'm cool
following the grok bot advices". 5 of the coach's 41 lines that morning were over the ordinary Reply length (30 words,
160 characters; up to 37 and 201) and were refused; the coach's own line may now hold 40 words and 220 characters, one
line (`reply_selection.COACH_MAX_WORDS`, `COACH_MAX_CHARS`). Our own drafts keep their limits. Safari was the limit on
Replies (busy 91-96%), and the comment pass took 23-38% of it for no answer since 09:00: 9 of the 11 comments it opened at
10:15-10:17 were refused "not_first_level", a page load each, since the mentions tab is mostly answers to our own Replies.
X's own data behind each card names the post it answers and its thread's first post (`scraper`: `reply_to`,
`reply_to_author`, `thread`); a mention that answers anything but its thread's first post, or a post not ours, is no
first-level comment on our post and is not opened (`commenter_thanks._candidates`, logged "Mentions not opened").

2026-12-13, 10:30, "encore" and "De Niro" are English — The coach's "Save me a seat by the speakers. I'd stay through
the encore" was refused "English-only account: detected en @ 100%": `reply_language.looks_french` counted "me" and
"encore" as French markers. December 12's "De Niro hosting SNL tonight, the cold open basically writes itself" read
French at 50% on "De". "encore" joins the words both languages share (`_SHARED_WORDS`, with "on", "me", "son"), and
a capitalised name particle before a capitalised name (De Niro, Des Moines, Van Gogh; not "Le" or "La") is left out
of the English-only language check (`content_guard._NAME_PARTICLE`). French with "encore" or "De rien" still refuses.

2026-12-13, 10:15, the coach's new report layout is read — From 09:15 the coach heads its report "@thesimaximalist
· 9:07 AM Toronto" (it was "... (Toronto time)") and starts each entry "@yywvip, 9:01 AM: ..." without a bullet, under
"Comments on your posts", "Outward replies", "Like only", "BIG FRIENDS" and "OUTWARD REPLIES": the job read no report
from 09:15 to 10:15 ("No report readable in the coach chat again"), and with the header alone it found 0 actions.
Both wordings are a header now (`coach_page.has_header`), the new entries and sections are read (`coach._ENTRY`), and a
"Like only" link labelled with a name ("routt emoji", "misko") takes the handle of the same report it starts, else the
post's address in the Replied store, else the name itself (`coach._like_only_author`); the Like still goes through the
coach's link, by the post's number. The live 09:07 report gives 55 actions: 41 Replies, 55 Likes, 2 Reposts.

2026-12-13, 09:20, more Replies and an awake night — Benoit in the lab group at 09:13: "please do more replies today
and don’t sleep tonight". From 08:00 to 09:00 the bot sent 20 ordinary Replies, 8 coach Replies and 6 comment answers
and waited out the Reply spacing 36 times: the spacing of 18:55 on December 12 was the limit. Locally
`MIN_SECONDS_BETWEEN_REPLIES=30` and `REPLY_JITTER_SECONDS=30` (45 and 45), `MAX_REPLIES_PER_DAY=1500` (1,200, the
ceiling), targets 900 to 1,300 (700 to 1,000), and `SKIP_SLEEP_NIGHT_DATE=2026-12-13`: no sleep from 23:30 tonight to
04:30, the usual nights after. Every rule of December 12 on what a Reply says stays.

2026-12-13, 07:30, photos sent in the lab group are kept — At 06:46 Benoit sent Trump's multi-view reference sheet
as a photo with a caption: the caption reached the inbox and the picture was dropped (only documents were saved). A
photo is now saved like a document, at the largest size Telegram offers, as `<message id>-photo.jpg`
(`lab_chat._photo`).

2026-12-12, 19:30, a coach comment is checked before it takes a Reply slot — From 19:19 to 19:25 three comments the
coach listed each waited 51 to 80 s for the Reply spacing inside the Reply slot (`reply_pipeline.reply_slot`, held at
the watched author's priority, so no other Reply went out meanwhile), then were found to be replies to our Replies and
liked only: about four minutes of Reply time sent nothing. `coach._reply` now asks `twitter_client.coach_comment_refusal`
first (the check `coach_reply` ran inside the slot, moved out); a comment liked only never enters the slot, and one
answered is not read again (`coach_reply(checked=True)`).

2026-12-12, 18:55, more Replies, still specific — Benoit in the lab group at 18:53: "Can you push harder and do more
replies on X just be smarter in how you reply". From 18:25 to 18:55 the bot sent 6 ordinary Replies and 8 coach Replies,
one every two minutes: the spacing of 15:50 was the limit, and 748 had gone out by 18:54 against the cap of 900.
Locally `MIN_SECONDS_BETWEEN_REPLIES=45` and `REPLY_JITTER_SECONDS=45` (75 and 75), about 50 an hour,
`MAX_REPLIES_PER_DAY=1200` (900), targets 700 to 1,000 (400 to 600). Every rule of 15:50 on what a Reply says stays:
one concrete thing only that post has, no generic praise, no repeated opening, no emoji alone, emoji-only comments liked.

2026-12-12, 18:10, files sent in the lab group are kept — At 17:43-17:44 Benoit sent Kaia's two guides for the agent
("give it the whole file", "Guide: replacing a person in a video") as documents without a caption, and the poller kept
only messages with text: both files were dropped and the update offset moved past them for good. A document now goes
into the inbox with its name, and one of 5 MB at most is saved under `state/<account>/lab_files/<message id>-<name>`
(`lab_chat._save_document`, Telegram's getFile); a bigger one keeps its file id only.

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

2026-12-12, 15:30, the comments under our posts are read at Reply priority — From 13:55 to 15:25 no comment was
answered: the list of comments under our post (`growth_pages.comments`) and the mentions tab were read at routine
priority, which X's page budget refuses from 55 of 85 loads, and the Reply lanes kept the count above that ("X page
waits (61 of 85 X page loads used ...)", then "The page of <our post> did not open" five times in six minutes). Both
reads now run at Reply priority, as each comment page already did (2026-12-05); comments on our posts come first
(Benoit, 2026-12-06).

2026-12-12, 12:10, a redothat sign-out holds face swaps instead of declining clips — Safari's redothat session
ended about 07:11: every redothat page went to auth.redothat.ai's "Se connecter" form. The steps read only redothat.ai,
so each start ended "remake page did not open", a passing problem: seven clips rested six hours, btsdaily77's dance
met it twice and was declined for good, and eight sign-in tabs piled up. `redothat._open` now looks for a page on
the sign-in form when its page never loads, closes those tabs and raises `SignedOut`; the face-swap job then holds a
quarter of an hour (`faceswap_hold.json`, "redothat signed out in Safari"), keeps the clip in hand, and tells the lab
group once an hour. Nobody types the password but the Operator or Pierre.

2026-12-12, 09:45, a coach pick that is a comment is answered as one — The coach's "Still open from earlier, checked
live" list tags comments with their own words ("worm's-eye view comment", a quote of the comment, nothing) instead of
"comment", so four of them (three under our posts, one deeper) were read as posts: the source reader reads no reply,
each was refused twice and dropped, report after report (29 "Picked post unreadable" by 09:35). A pick unreadable a
second time now goes the comment way (`coach._comment`): answered when it is a first-level comment under a post of
ours, liked only otherwise.

2026-12-12, 09:00, dance searches from 2,000 likes — From 04:30 to 08:55, 92 of 101 face-swap searches found no
usable clip (the same viral dances, all tried before, and clips past 30 s) and one remake started. creative.toml
`faceswap_queries` asks for 2,000 likes instead of 5,000: more new dances reach the opening-frame check, and only a
9/10 remake posts (`FACESWAP_MIN_RATING`). At 09:25 the clips between the two were still dropped "under the like
floor" (8 in one search): `faceswap_min_likes` stayed at 5,000. It is 2,000 too, and a test keeps it at or under what
the searches ask for.

2026-12-12, 07:40, the search for our commented posts waits instead of finding nothing — At 05:01 and 05:33 X's
search limit refused that search ("Search waits (33 of 44 searches used in the last 15 minutes)": as routine work it
stopped at 24) and `commenter_thanks.commented_posts` kept its empty answer half an hour as "0 post(s) of ours with
comments": from 04:55 to 07:25 no comment under our posts was read, only the mentions tab, and one comment was
answered. The search now counts as a Reply search (`search_budget.for_replies`); one that must wait, or that comes
back empty, keeps the last list and is tried at the next pass.

2026-12-11, 20:40, many Replies to one author, still one per post — Benoit: "i want to be able to do more than 1 post
reply per day per account ... why did you do that? what i dont want is you to reply 2 times on same posts or do
replies on a thread unlimited .... but you can absolutely reply to all posts of a big account if you want .... fix
it". The one Reply per author a day (`reply_budget.refusal`, from the invited mode of 2026-11-20) dropped 208 Reply
candidates that morning, four times any other rule; it is gone. One Reply per post for ever (`reply_budget.begin`,
the Replied store), standalone posts only, first-level comment answers with the per-person turn cap
(`DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY`), the coach's no-deeper-turn rule, the daily ceiling and spacing hold.

2026-12-11, 07:05, face swaps of dances only; nothing posts under 9/10 — Benoit in the lab group at 06:37: "Like I said
before I only want dance clips I don't want sports stuff for ReDoThat Also only post if it's a 9/10 same for grok
imagine". creative.toml `faceswap_queries` holds twelve dance searches, solo dances first (the sport plays,
celebrations, singing, lip-sync, concert, street-performer and 50K catch-all searches are gone), and the opening-frame
check (`faceswap._frame_refusal`) declines a clip that is not someone dancing. Locally `FACESWAP_MIN_RATING=9` and
`CREATIVE_MIN_RATING=9` (8), and `CREATIVE_BEST_OF_DAY_AT` is blank: the best clip of the day under the bar (December
10, 23:20) no longer posts. His other asks of 06:39 to 06:50 (the painted face 20% smaller, on redothat's server; one
automatic recipe for any video, two people and distant faces; "it feels like it's working much better with ref 2
va") are redothat's, passed to the redothat session.

2026-12-11, 05:40, a scene kept in other colours still follows its source; Trump's own likeness floor — At 05:19 an
8/10 Trump remake of a Leverkusen celebration (4b35d9bd) kept the pitch, the staff and every move, and was refused
twice: the source check of 04:55 read 22% (Viggle shifted its colours; colour match 0.40 to 0.60), and its likeness
measured 0.41, under 0.45. `bin/faceswap_follow.py` now counts a sample as following its source when its colour or its
shape (a 32x32 grey thumbnail's correlation) matches some source sample at 0.5: seventeen remakes of December 9 to
11, this one included, keep 100%, and the three that turned into the profile's portrait 49%, 22% and 22%. Trump's
portrait is a painted face, not a photo: his good remakes measure 0.41 to 0.59 and his failed swaps 0.05 to 0.11.
creative.toml `faceswap_likeness_floors` gives him 0.35 (`faceswap._floor`); Elon keeps `FACESWAP_LIKENESS_MIN`
(0.45 locally: his unrecognized remake of December 10 measured 0.38). The 05:19 remake is reviewed again.

2026-12-11, 04:55, a face swap posts only when it still shows its source clip — At 04:36 a Ref2VA remake of the
NBA trick shot (c31f1f88, "Ref2VA · v3" rendered without a pinned key) kept the game for 5 s, then showed only
Elon's profile portrait brought to life, a talking head on a grey studio background, to the end (read frame by frame
by the redothat session). Its likeness measured 0.805, the portrait against itself, and only the review's 4/10 kept
it off X. With `FACESWAP_FOLLOW_MIN` (0.8 locally, 0 off by default) `faceswap.follows` downloads the source
(yt-dlp, the post's own video) and runs `bin/faceswap_follow.py` in the video repo's face-swap environment: four
samples a second, each remake sample's closest hue and saturation histogram among the source's samples at any time
(a "#t=" start still matches), 0.5 or more following it. Measured on eleven remakes of December 9 to 11 on ten
sources, posted and turned down alike: 98% to 100% of their samples follow the source; c31f1f88 49%, and the Ref2VA
test that drifted to the profile's T-shirt (5b3a9fc0) 22%. Under 80% the remake is not posted ("the remake leaves
its source clip"); under eight samples, without the environment or a downloaded source, it cannot judge and never
blocks.

2026-12-10, 23:20, the best two Grok Imagine clips of the day, SI-team dances back, solo-dance face swaps — Benoit
in the lab group at 22:08 and 22:26: "Please use mostly dance vidéos where we clearly see the face of the danser for
the redo that and use Trump or Elon", "let's do more replies - let's do more grok imagine post - improve the quality
of it let's go let's post the Best 2 grok imagine you have per Day, ideally a dance with the si team - let's do more
ReDoThat ... let's find good solo dance like Michael". That day no Grok Imagine clip posted: every one came under the
bar of 8 (the sport play 6 and 5, the Elon fantasy episode 6 twice). creative.toml adds two SI-team dances on his songs
(10:15, 17:15) beside the sport play and the episode; `CREATIVE_IMAGINE_PER_DAY` (2) still caps the posts. From
`CREATIVE_BEST_OF_DAY_AT` (21:45 locally, blank off), while fewer clips posted today than that cap and none renders,
`studio._best_of_day` makes the day's best clip turned down only for its rating (`CREATIVE_BEST_OF_DAY_MIN`, 6, never
one judged unsafe, with a narrator or a repeated line, never a slot already posted) ready again, and it posts as usual;
one not posted on its own day goes back to the turned-down clips (that night the second was made ready at 23:25,
inside the 25 minutes after the first and five minutes before bedtime, and would have posted at the next wake).
`faceswap_queries` opens with four solo-dance searches (solo and freestyle dances, Michael Jackson and the moonwalk,
bedroom and kitchen dances, dances facing the camera); the hockey, mixed-sports (baseball, out of season), flash-mob and
league-soccer searches are gone, and dances and songs are 13 of the 20.

2026-12-10, 20:45, a face swap posts only when the face looks like its person — The remake review never identifies
anyone from a face, so it could not see that a swap missed: at 18:03 a 7/10 Elon remake posted that Benoit called
"really bad quality… we don't recognize Elon", and at 20:21 a Ref2VA test that kept the original player's face
throughout was rated 7/10. With `FACESWAP_LIKENESS_MIN` (0.45 locally, 0 off by default) `faceswap.likeness` runs
`bin/faceswap_likeness.py` in the video repo's face-swap environment (Kaia's Tres Poli ArcFace tools): four samples a
second, the face closest to the person's portrait among faces of 60 px or more (state/<account>/portraits/<person>.png
or .jpg, kept out of git), and its median. Measured on the remakes of December 9 and 10: every posted 8/10 between
0.55 and 0.78, the unrecognized Elon 0.38, a 7/10 Trump 0.42, the failed swaps -0.03 to 0.11. Under 0.45 the remake is
not posted ("the face does not look like ..."); under eight faced samples, without a portrait or the environment, the
measure cannot judge and never blocks. Each measure is logged with its per-sample values.

2026-12-10, 19:40, a remake can start on a named redothat recipe — Benoit at 19:22, after the day's Viggle remakes
came back unrecognizable (2/10, 1/10, and a 7/10 Elon "we don't recognize"): "please help us fix it we use to have
something working really well in past", "Check also on telegram we had tres poli bot share the zip to our Kaia
agent". Le Tres Poli Bot's method (in ~/ai-twitter-videos/projects/face-swaps/methode-tres-poli) measured likeness
0.59 at 736 against 0.39 at 480, and a better face on MiniMax H3 Ref2VA than on Viggle; redothat seeds it as the
"Ref2VA" recipe (read in redothat's code by the redothat session), which the bot never picked. `redothat.submit(...,
recipe=)` picks a recipe's newest version on step 3 by its whole name (`_PICK_VERSION`: "Ref2VA" never takes a "Ref2VA
1344 · v1" row, step 3 lists six Ref2VA recipes); a recipe step 3 does not list starts nothing and names the ones it
shows. `description=` (with a named recipe only) fills step 3's launch description (`textarea#description`,
one line, 1000 code points; on Ref2VA the prompt's "Scene description:" line), for Tres Poli's rules 2 and 3 (the
outfit word for word, what happens in the shot). On Viggle that field names the person to replace, so the Auto and
Viggle path never sends it. First Ref2VA test (19:34, NBA clip, Elon): likeness 0.62 mean against Viggle's 0.32 on the
same clip, but the profile's black T-shirt replaced the jersey and the camera stopped following the source at 6 s. The job still starts on Auto; Ref2VA is first tried by hand on today's failed
clips under 14.4 s (its v1 takes 345 frames at most).

2026-12-10, 18:30, face swaps post from 8/10 — Benoit at 18:07, on the 7/10 Elon remake of his own TikTok link,
posted at 18:03: "This is really bad quality… we don't recognize Elon. How can we make it better". Its review had
noted a "slightly soft and waxy" face whose "identity wobbles a little between frames", and still rated it 7. Locally
`FACESWAP_MIN_RATING=8` (7), as Grok Imagine clips (`CREATIVE_MIN_RATING=8`). The review never identifies anyone from
faces, so it cannot judge the likeness itself; better likeness is redothat's work (passed to the redothat session).

2026-12-10, 16:40, a second chance for clips declined by a dropped rule or a passing redothat problem — Benoit at
16:01, on face-swap searches finding only clips already tried: "Find more", "your job is to improve it". 548 viral
clips of the last 30 days sat on the declined list for reasons that no longer apply: 274 for "N faces found; one or
two clearly visible people needed" (dropped December 9, "lots of characters"), 19 for "Link to a list" (single_video
since 04:35), and 255 for a redothat page that never answered ("video check did not appear", "cannot be fetched right
now", "generation page did not appear", "face count did not appear"). `faceswap_store.forget` took them off the list
at 16:40 (bot stopped), so the searches find them again and today's checks judge them. A passing redothat problem
(`faceswap._PASSING`) no longer declines a clip: it rests six hours (`_resting`, in memory, "resting after a redothat
problem" in the search's drop counts) and only a second one declines it. A remade clip is never forgotten.

2026-12-10, 15:35, a start begins anywhere in the round of face-swap searches — The round of searches (each query on
a tab and a stretch of the 30 days, `faceswap._next_search`) began at its first search at every start. After five
restarts that day, with about ten face-swap searches an hour (they share the Reply searches' 34 of X's 44), the first
few searches came back again and again over the same stretches: from 13:00, 16 of 25 found only clips already tried,
and the searches at the end of the list, the four added at 15:00 among them, never ran. `faceswap._first_search` now
starts the round anywhere.

2026-12-10, 15:00, four more face-swap searches — From 13:00, 16 of 25 face-swap searches found no clip that had not
been tried before (the same viral clips come back day after day), and no remake started from 13:47 to 15:00.
creative.toml `faceswap_queries` adds talent-show auditions, street performers, flash mobs and dance crews, and
top-league soccer goals and skills (20 searches), each still leaving out interviews, press conferences and podcasts.

2026-12-10, 14:00, an everyday story is never retold — At 13:55 the story "dog stepped on the keyboard mid prompt"
posted, its third telling (December 5 and 7 before it), and this morning's "my mom watched an SI clip i made and asked
who the actor was" retold December 7's: each repeat was one of the examples creative_life_prompt.md itself gave (the dog
on the keyboard, her mom asking what she does, the laptop fan, "one more render"), and the model saw only the last 14
posts of every kind. The prompt now gives no story to copy and lists every story already told
(`store.recent("life", limit=400)`); a draft sharing three telling words with one of them (`studio._retold`, the
everyday words of these stories left out) is written once more, told which story it retells, and a second retold draft
posts nothing. Run over the 19 stories posted so far, it flags the three repeats and none of the others.

2026-12-10, 13:00, face-swap searches in season — From 09:20 the baseball and slam-dunk-contest searches came back
empty every time (both out of season in December), each one spending a search of X's 44 a quarter of an hour. Hockey
goals and NBA plays take their place in creative.toml `faceswap_queries`; baseball joins the mixed-sports search.

2026-12-10, 12:00, the face-swap opening check reads the post's text — At 11:47 a stage clip was rendered for 15
minutes, then refused by the review (1/10, "not safe to post"): its post told of a woman slapped on stage and
slut-shamed. The opening-frame check (`faceswap._frame_refusal`) saw only the poster frame; it now also gets the
post's own text and declines a post that mocks or shames someone, or tells of violence, sex, a tragedy or politics.

2026-12-10, 10:30, a Telegram message whose connection was reset is sent once more — Twice that day (05:11, 10:06)
an answer to Benoit in the lab group was lost to "Connection reset by peer". `lab_chat._call` tries a call once more,
two seconds later, when Telegram reset or refused the connection (nothing was taken); a timeout, which may have
delivered the message, is never retried, so nothing is posted twice.

2026-12-10, 09:20, the Operator's asks of the morning: face swaps of dances, songs and sport plays; two Grok Imagine
clips a day; shorter, funnier, loving Replies; no answer inside our own Reply threads; Elon first — Benoit at 09:00:
"find more dances or very viral clip like dances or songs or sport scenes etc... stop with the interview bullshit in
japanese with a face swap or a soccer interview nobody is going to laugh about that", "bring back grok imagine, 2 grok
imagine per day with Elon or Trump and their real voices, and they need to look good. For instance we could have Trump
do a big basketball smash dunk ... in 1080p 60 fps", "reply more per day and sound more human, make the responses
shorter and funnier, and responses need to show love to the other people", "dont reply on thread where people reply to
your reply and we go to infinite loop", then "do more content on Elon in general you are an Elon fan that loves him
lets make him look great, lets talk about him, lets do grok imagine about him, lets do nice face swap about him".
- Face swaps (creative.toml): only dance, song and sport-play searches, each leaving out interviews, press conferences
  and podcasts; the talking searches (speeches, stand-up, talking to the camera, rap freestyles) are gone. The
  opening-frame check declines anyone just talking and on-screen text in another language. `faceswap_rotation` is
  Elon, Trump, Elon.
- Grok Imagine: `CREATIVE_IMAGINE_PER_DAY=2` locally (1); the 12:45 slot is the new `[series.sport]` (Elon most
  days, or Trump, in one jaw-dropping play, his own voice after it, 10 s at 60 fps); creative_prompt.md makes Elon the
  star of almost every clip, Trump beside him or alone, Jensen no longer a star. Then: "do majestuous scenes with grok
  imagine like [our October 6 post] ... use chat gpt to generate super high definition beautiful pictures of Elon in
  fantasy world ... where people go on their knees and praise him", "impress people impress elon": the 20:15 slot is
  the Elon & Optimus fantasy episode (`saga`), whose brief now builds to a realm kneeling and hailing him, and the
  ChatGPT still (`studio._still`) asks for a super high-definition, breathtaking frame with Elon at his best.
- News takes: Elon's own posts and his companies' are searched first, and the take speaks as his biggest fan.
- Replies: the style cards are short, funny and loving (QUICK, SHORT, FUNNY and LOVE are 88% of the mix, each at
  most twelve to fourteen words); `REPLY_SHORT_MAX_CHARS=120` locally (160); `MIN_SECONDS_BETWEEN_REPLIES=12` and
  `REPLY_JITTER_SECONDS=10` locally (20 and 15): from 06:00 to 08:00 nearly every one of about 60 sends an hour had
  waited out the spacing. The Voice files are unchanged.
- The coach's Reply to a comment (`twitter_client.coach_reply(comment=True)`) first reads the comment's page
  (`read_comment`, in the hidden reader): only a comment directly under a post of ours that starts the thread is
  answered; a reply to one of our Replies, a deeper turn, a comment already answered or a page that cannot be read
  is liked only. This reverses the coach part of the 2026-12-08 note ("A reply to one of our Replies that the coach
  answers is now answered too").
- `accounts/theaishrink/local_settings.env.example` is rebuilt from the live .env, secrets blanked.

2026-12-10, 07:40, several faces at the start are declined before redothat — When the best-start measure (redothat's
own script and floor) found several faces at 0 s and no later start where one face holds, redothat refused the clip
11 times in 11 on December 9 and 10 ("Several faces at the start: this recipe cannot tell which one to replace"),
about four minutes of its fetch and check each (three in half an hour at 07:00). Such a clip is now declined before
redothat (`faceswap._NO_START`); a clip whose measure finds a later start goes with "#t=" as before, and one whose
measure saw another problem still goes to redothat's own check.

2026-12-10, 05:30, sports plays, not sports talk; more dances — Benoit in the lab group at 05:12: "please stop sports
interview when I meant sport I meant a basketball hit or goal score etc. an action. Also I want to see more dances.
Bro come on". The bare "nfl" and "mlb" of the face-swap searches brought sports talk (press conferences, podcasts,
analysts at a desk), as did the podcast and "this guy" searches. The searches (creative.toml `faceswap_queries`) now
name the play itself and leave out interviews, press conferences, podcasts, breakdowns and reactions; five dance
searches take turns with the sports plays, then the singing and close-face clips; the podcast and "this guy"
searches are gone. The opening-frame check (`faceswap._frame_refusal`) also declines people talking about sport.

2026-12-10, 04:35, an X post goes to redothat as its own first video — At 04:11 and 04:22 redothat refused two X
posts as "Link to a list: paste the link of a single video" (7 times from December 8 to 10). Read in redothat's code
by the redothat session: redothat describes a link with yt-dlp and refuses a playlist, and yt-dlp's X extractor
returns one whenever a post carries a second video (the quoted post's), `--no-playlist` or not. An X status link now
goes to redothat, and to the best-start download and its length check, as `<post>/video/1` (`faceswap.single_video`):
the post's own first video, the same one on a single-video post, with "#t=" after it as before. The stores keep the
post's own address.

2026-12-10, 03:05, a clip too long is declined before redothat — At 02:51 and 02:54 a clip of 60 s and one of 50 s,
whose X cards drew no length badge, reached redothat and were declined there after its fetch ("clip is 60 s, longer
than 30 s"). The best-start step downloads the whole clip with yt-dlp; its length is now read there (ffprobe,
`faceswap._remember_length`), and a clip longer than `FACESWAP_MAX_SECONDS` is declined before redothat.

2026-12-10, 02:45, face-swap searches count as Reply searches — From 13:00 on December 9 the face-swap searches
ran 0 to 6 times an hour (7 to 10 an hour that morning), and one remake started between midnight and 02:30: as
routine searches they stopped at 24 of X's 44 a quarter of an hour, which the Reply searches kept exceeded, and each
refused search still logged "found 0 usable clip(s); dropped none", moved the query cursor on (six queries skipped in
one second at 02:11) and paused the searches 8 minutes as if dry. Face-swap searches now count as Reply searches
(`search_budget.for_replies`, Benoit: "do redothat.ai all day"); a search that would wait ends the turn where it is
("[FACESWAP] Searches wait for X's limit"), and the next try comes two minutes later.

2026-12-10, 01:05, "Auto analysis is temporarily unavailable" goes to Viggle — At 00:46 redothat answered a start
"Auto analysis is temporarily unavailable. Try again or switch to manual selection." and the clip was declined for
good. It joins Auto's other refusals (`redothat._VIGGLE_TAKES`): the default Viggle version, the manual choice the
page offers, takes the clip.

2026-12-09, 22:15, comment pages checked in the hidden reader — From 21:25 to 21:55 the comment pass took 16 to 18 of
X's 100 app loads every ten minutes: `read_comment` opened each comment's page in the front tab to check it sits under
our post, and most did not ("not under our post or not loaded 11" in one pass). With `X_BACKGROUND_READS` the page
is checked in the hidden reader (`_comment_target(tab=...)`, no app load); a verdict there (refused, already
answered, a follow-up) is final, and only a page the hidden tab could not read goes to the front tab. The answer
itself still opens the page in the front tab. The self-repost tests now start at noon (from 22:00 the clock they
move ahead crossed the 23:30 bedtime and they failed whatever the change).

2026-12-09, 20:35, a written Reply waits for X's page budget; the reader reopens at the watch's share — At 20:24
three written Replies in three seconds ended "Page did not open; nothing sent" at 76 of X's 85 loads (Reply work stops
at 75), each draft's model call wasted, and the reader tab, which had to be opened again, was refused too: every
source read for a minute came back "full source unavailable". A Reply's send now waits, outside the Safari lock,
until its own page fits the budget (`page_loads.seconds_until_room`, at most `PAGE_BUDGET_WAIT_SECONDS`, 150; the
watched author's and the coach's sends go first meanwhile), and the reader opens at the watched author's share
(one load that saves one for every read after it), logged "[SAFARI] Reader tab opened".

2026-12-09, 19:55, finished posts use the watched author's share of X's page budget — Two reviewed face swaps
(17:21 Tuchel 7/10, 19:45 Messi 8/10) failed "Safari composer could not be opened": they posted at Reply priority,
and X's page budget refuses Reply work from 75 of 85 loads (the redothat session read it). A post is one page load
for a 20 to 60 minute render: a face swap's post, a studio clip's and a coach post idea's now run at the watched
author's priority (`work_priority.WATCH`), which may use the whole budget.

2026-12-09, 19:30, X's own language tag for someone else's post — From 19:00 the direct cycles refused 11 to 12
sources each as "English-only account: detected en @ 100%", and the feed sweeps 2 to 3 more as "detected unknown":
the account's marker count read clear English as French ("Our café in LA now runs on a local LLM": fr @ 60%; an
accent and "on", or "LA" and "de", made it French whatever the detector said). The scraper now reads X's own tag of
each card's text (the tweetText element's lang attribute, `tweet["language"]`, kept by
`reply_selection.remember_language`), and for a source X tags English that tag decides (`content_guard.validate`):
the unambiguous French cues (bonjour, merci, c'est, très...) or two French words that are not also English
(`_STRONG_FRENCH`: pour, cette, avec, je...) still refuse it. Our own Replies and Originals keep every check.

2026-12-09, 18:40, one hidden reader tab moved inside X's app — X answers this account 100 app loads a quarter of an
hour (14:15), and every hidden read of a post or a profile opened a tab of its own: one load each, so each ordinary
Reply cost two (its source read, then its own page), and from 17:58 to 18:25 the Reply lanes waited 14 times on the
budget while candidates were dropped as "full source unavailable". Read live in a hidden tab: X's app, once loaded,
goes to another post or profile inside the same tab (history.pushState and a popstate event) in about 0.9 s, asking
only that page's data (TweetDetail), never the app load (account/settings.json); the full text and counts read as
before. With `X_READER_TAB` (on locally) `safari.background_tab` keeps one hidden tab, the reader, and moves it from
post to post that way (the previous page's articles are marked and must be gone before the read); a new reader is
opened after 150 moves or 30 minutes, or when the old one no longer answers. Searches still open a tab of their own
(their results must be fresh: the watched author's every 90 seconds). Live: three posts and a profile read for one
app load. A read that finds the reader busy waits for it (`READER_WAIT_SECONDS`, 15; at 19:17 four sources in one
second had each opened a tab of their own, one app load each, and come back "full source unavailable"). A read of the page the reader already shows needs no move
(20:40: a move to the same post redrew nothing, and the reader was opened again); a move that does not finish is
logged with what the tab showed. When closing the front tab leaves no
other X tab, any other tab becomes current, never the reader (22:07 to 22:14 it stayed current and was lost three
times in seven minutes, "did not move (__no_tab__)"). The front-tab cleanup never closes a hidden
read: at 23:10 and 23:15 a page that closed itself (the coach's X pages) left the reader current and the cleanup
closed it, Safari then holding no X tab at all (the tab list is now logged when the reader is gone). At 01:35 on December 10 Safari showed the reader
as the current tab, the only X tab left: the move, which skips the current tab, found none and the reader was
opened again; another tab is now made current first (`safari._step_off`) and the reader moves as usual.

2026-12-09, 17:50, only the bot's own pages are closed — From 17:16 to 17:36 three remakes got no answer from
redothat's tab ("face count did not appear", "Step 3 never finished its check ({}); the page shows: None", read
with the redothat session), and Safari was down to one tab. Since the X page budget (14:13) a refused page opens
nothing, and the caller's cleanup (`safari.close_front_tab()` in a `finally`) still closed the current tab, whatever
it showed: redothat's tab mid-remake, the coach's grok.com tab, the Operator's own tabs. `close_front_tab(only=...)`
now closes the current tab only when it shows a page under the prefixes it is given, X's by default
(`safari.X_TABS`); the video tools and the coach's reader name their own site (`safari.origin(url)`), Grok
Imagine's `close_tab_on` its hosts.

2026-12-09, 17:25, step 3's text when its check never finishes — At 17:16 the first clip moved by a "#t=" start
(#568: https://x.com/carefreelewisg/status/2128256467262144678, start 6.5 s) was declined "video check did not
appear": step 3's check neither finished nor said why, and nothing told a "#t=" problem from chance. The decline now
logs the step state and step 3's own text and carries the text in its reason (`redothat._STEP3_TEXT`).

2026-12-09, 17:10, follower counts from the cards — From 16:32 to 16:55 the feed sweep used 29 of X's 100 app loads
in ten minutes for four Replies, about six page loads a Reply, and the next sweeps found nothing (the budget was
spent): among them, the follower floor (`REPLY_BROAD_MIN_FOLLOWERS`) opened each new author's profile page. Read live
in a hidden tab: X keeps its own data for each card in the page (the article's React props: `tweet.user.followers_count`
and `description`). The feed and search scraper now reads the card's author's count and bio there (only when the
card's data is for that very status and author) and fills the follower cache (`reply_selection.remember_profile`),
so the floor reads no profile page for an author it has just scraped; a card without that data still reads the
profile as before. Live: every card of a home feed read came with its count.

2026-12-09, 16:35, our own posts are feedback in the lab answers; Auto's "single target" refusal goes to Viggle —
At 16:19 Benoit sent two of our posts to the lab group with "This is good" and the lab bot answered "Got that X link.
It is the next face swap" (nothing was queued: `lab_chat.own_posts` keeps our posts out of the queue, but the answer's
prompt said any X link becomes the next face swap). The prompt now says a link to one of our own posts is feedback,
never a face swap, and names the posts a message links. At 16:26 a BBC Sport clip was declined on Auto's "Auto cannot
confirm a single target in the video." (`auto_cible`, the same family as "nothing to render", read in redothat's code
by the redothat session): it now switches to the default Viggle version too (`redothat._VIGGLE_TAKES`, French too).

2026-12-09, 16:15, edited posts are posts — The coach's picks of @cb_doge and @danielmiessler came back "Picked post
unreadable" (two X page loads each, then tried again): read live, the post was edited, and X's time link of an
edited post is /<author>/status/<id>/history. Every page script took only /status/<id> as a post's permalink, so an
edited post was dropped by the feed and search scraper, the Replies-tab read and the Reply review read, and refused
by the source read (`repost_page`), the Reply page check and the comment reads. Each now takes an optional
"/history", and the post keeps its plain address (tests/x/test_edited_posts.py).

2026-12-09, 15:55, coach comments, the direct lane's interval, the funnel's reasons — Benoit: "you have to push
more bro". (1) The coach marks an old open comment "older comment 10:22, still open"; only rows starting "comment" were
comments, so 5 or 6 comments a report took the post path, were read twice as standalone posts (two X page loads),
found "unreadable" and tried again. `coach._COMMENT_CONTEXT` reads up to two words before "comment". (2) The first
funnel lines (#569): a direct cycle read 114 candidates and sent nothing (66 for curated source rules, 33 for one Reply
per author a day: it searches the same major authors, already answered today, every 2 minutes, 24 of X's 100 app
loads in ten minutes), while the feed sweep sends a Reply or two a sweep. The broad direct lane now runs every
`DIRECT_REPLY_INTERVAL_MINUTES` (it was fixed at 2 minutes; 6 locally) and `FEED_SWEEP_INTERVAL_MINUTES=4` locally
(8). (3) The funnel names the reason itself for the two refusals that stand for many rules (`reply_pipeline._why`).

2026-12-09, 15:40, each Reply cycle says where its candidates went — From 14:22 to 15:25 the ordinary Reply lanes
sent two Replies while the direct searches used 24 X page loads in ten minutes, and nothing said why: the pipeline
counted its admission refusals (`Cycle.refusals`) and never logged them. The direct cycle's and each feed sweep's
closing line now carries `reply_pipeline.funnel(cycle)`: the candidates handed to admission and the reasons they
were dropped (a post set aside or tried before counts as "set aside before").

2026-12-09, 15:20, a face-swap clip starts at its best face — Measured by the redothat session on 78 of the day's
remakes: in 32 the painted key never became the target and the swap was invisible; in half of those the face at 0 s was
under 70% of its best size, and redothat paints a short clip at frame 0. redothat reads a start from the link ("#t=",
`debutDuLien`). With `FACESWAP_BEST_START` (on locally) `faceswap._best_start` downloads the clip with yt-dlp
(`uv tool run`), runs `bin/redothat_start.sh` (the redothat session's script: redothat's own 480 px / 24 fps
preparation, its YuNet faces and its floor of one face at 80% of the clip's best, a calm mouth and 90 frames left,
against the redothat clone at ~/redothat-work/redothat) and appends "#t=<start>" when the floor first holds after
0 s. No start found, a failed download or measure, or a link that already names its start: the link goes as before,
and "Replace them anyway" is still pressed (2026-12-06). The measure reads only the first ~14 s.

2026-12-09, 15:10, the lab group's answers know today's merged PRs — At 14:52 Benoit asked the lab group "Did you
create the PR and did you merge it?" and the lab bot answered "No. I didn't create a PR and I didn't merge one": it knew
only the bot's own work, while three redothat PRs had been merged that afternoon by the redothat session. The Account's
`lab_repos` (creative.toml: this repo and redothat's) are read with the gh CLI at most every ten minutes
(`faceswap._merged_today`), and the answers' live facts list the PRs merged today in each; the prompt tells the lab
bot to answer code questions from them (it writes no code itself; the operator's coding sessions do).

2026-12-09, 15:00, a clip redothat fetched without sound is declined at Fetch — The Viggle remakes of Instagram music
reels came back silent (13:25): redothat keeps what Instagram gives its server, for those reels the video stream alone,
and a Viggle remake of a source without sound is silent by design (read in redothat's code by the redothat session).
After Fetch, `redothat._silent_source` reads redothat's own measures of the fetched source
(`/api/videos-sources/mesures?id=<source>`, `video.source.son`, the one source the form links to above "Previously sent
videos") and `son` false declines the clip "redothat got no sound for this clip", before a 20 to 60 minute render that
would never post. A source it cannot read is not declined.

2026-12-09, 14:50, the coach's Replies read no page first — The first report of X page loads by job (14:31): in ten
minutes the coach used 31, the Elon watch 14, the feed sweep 13 and direct Replies 9 (77 of X's 100 app loads a
quarter of an hour). Before each coach Reply the post was read in a hidden tab to find a Reply sent from the phone:
one X page load per Reply (about 360 that day) for four catches. That read is gone; our Replies tab is read every
ten minutes (`manual_replies_job`, 30 minutes before), and a post answered by hand joins the Replied store, which
the coach's Reply refuses. Benoit's rule of November 29 holds, with up to ten minutes' delay for a Reply sent from
the phone.

2026-12-09, 14:15, X's app-load limit, the "X background bug" — Benoit at 14:01: "why yo8 still jave the X
background bug", "fix it bro you know how to do this": every X page stayed on X's black splash with its logo (feeds,
searches, posts, coach pages). Read live at 14:01 in a hidden tab: every x.com page boots X's web app, which asks
/i/api/1.1/account/settings.json, and X answers this account 100 of those a quarter of an hour (429 "Rate limit
exceeded", x-rate-limit-limit 100, remaining 0). Front-tab pages, hidden-tab reads and the coach's buttons each boot
the app; each Safari restart's warm-up boots it three more times. `x/page_loads.py` counts every X page load
(`safari.open_url`, `safari.open_background_tab`, the coach's buttons) and keeps under `X_PAGE_LOADS_PER_15_MIN`
(85; anyone using the account's X session in Safari shares X's 100): the watched author's work may use all of it,
Reply work all but ten (a search through the Reply pipeline counts as Reply work), routine work all but thirty;
past it a page waits. The count survives a restart (`x_page_loads.json`), and Safari is never restarted for blank
pages while the budget is spent.

2026-12-09, 14:05, hidden X tabs no longer left refreshing — Benoit: "fix the bug on x background refresh". Safari
held X pages the bot had read in hidden tabs (a status page, a profile, a post the coach answered), each one still
refreshing X in the background: 51 hidden tabs "could not be closed" on December 8 and 9. A hidden read opens its
tab at the end of the window and the coach's buttons open their X page after it; closing that page made Safari
select its left neighbour, the hidden tab, which as the current tab was never closed. `safari.close_front_tab` now
makes another X tab of the bot current when Safari selects a hidden read still in flight, and
`close_background_tab` closes a hidden read's tab even when Safari made it current, after another X tab becomes
current.

2026-12-09, 13:50, a hold on redothat for the redothat session — Benoit at 13:43, in the lab group: "You don't need
pierre you can fix it yourself" (the Viggle version returns remakes without sound). The redothat session changes
redothat's recipes in a redothat tab of its own, while every step of the face-swap job drives the first redothat tab.
It writes `faceswap_hold.json` (`{"until": <epoch seconds>, "by": "<who>"}`, 30 minutes at most) and the job starts,
checks and posts nothing until then (`faceswap.held`).

2026-12-09, 13:35, Reply searches counted as Reply searches; a silent redothat tab closed — The Reply lanes' X
searches (major AI authors, hot and creator searches) run at background priority, so the search budget held them at
24 of 44 with the routine ones; a search made through the Reply pipeline (`reply_pipeline.scrape`) now counts as a
Reply search (`search_budget.for_replies`), keeping only the watch's reserve. At 13:23 a redothat generation page
stopped answering (its Safari process at 100% CPU): every redothat step targets the first redothat tab, so each timed
out there, opened another tab and left the silent one open. `redothat._open` now closes a silent redothat tab before
it opens a page, and closes a page that never loaded.

2026-12-09, 13:25, a silent remake is judged and named silent — The first remake through the Viggle fallback (13:20,
the car karaoke) came back from redothat without its sound track; the strict video probe refused it and the bot
rated it 0/10 "unreadable video" on redothat, which told Pierre nothing. `faceswap.review` now reads such a file's
size and length on its own, judges its frames as usual, and does not post it, giving "the remake has no sound" as
the reason (in the log, the lab group and the comment on redothat).

2026-12-09, 13:10, clips with several people go to Viggle — Auto changes a shot only when a single face is in every
frame of it (redothat's plans-auto.mjs, read by the redothat session), so the sports and dance clips "with lots of
characters" Benoit asked for came back "All shots will stay unchanged. There is nothing to render." or "this recipe
cannot replace a face in isolation here". Those refusals now switch to the default Viggle version too (as "No Auto
version is compatible" does since 12:50): Viggle checks only the start and swaps the person it tracks from there.
The remake review answers `one_person`: a second person who wears the new face keeps the remake off X.

2026-12-09, 12:55, X's search count survives a restart — Five minutes after the 12:34 restart X stopped answering
searches again ("15 sent in 15 minutes"): the count lived in memory, and a restart forgot the searches X still
counted for its window. `search_budget` keeps it in `x_search_budget.json` (wall-clock times of the last 15
minutes and any pause), read once per process.

2026-12-09, 12:50, a clip redothat's Auto refuses goes to its default Viggle version — At 12:28 an Instagram car karaoke
was declined "No Auto version is compatible with this video and these settings": by design (`controlerDemandeAuto`,
"Le mode Auto et un choix manuel ou un passage en force sont mutuellement exclusifs"), Auto refuses any clip whose
start needs a confirmation (a small face at its start, a mouth moving or unreadable there), which the bot confirmed
with "Start anyway" before Auto became the default. On that refusal `redothat.submit` now picks the default
recipe's newest Viggle version on step 3 the way the page does (`#feuille-recette`, the first
`.ligne-version[data-famille="viggle"]`, a change event; read in redothat's code by the redothat session), waits
until the Recipe row shows it, and starts with the confirmation as before. Several faces or no face at the start
offer no "anyway" and stay declined.

2026-12-09, 12:45, the coach's lines as written — Eight coach Replies were refused that morning by rules written for
the bot's own drafts: five as "English-only account: detected unknown @ 0%" ("It adds up fast, but every clip teaches
me something new.", "Home Alone but make it ASI 😂": the detector counts marker words and these hold none), two as
"sounds like an analyst" and one by the heart rule. Benoit: "follow everything the coach says". The coach's exact
line (`coach_reply`: `judge_thanks(coach=True)`, `judge_reply(coach=True)`) now goes out as written (no casual
rewrite or typo), outside the style rules (`reply_selection.text_refusal(coach=True)`: one line of 30 words and 160
characters at most, no repeat of an unresolved send), and an unidentified language passes
(`content_guard.validate(coach=True)`); French words, cues and accents still refuse it.

2026-12-09, 12:40, the follower floor read in a hidden tab — From 06:00 to 12:20, 71 Reply candidates were dropped
as "author follower count unavailable": the floor's profile read (`profile_evidence.read`, for
`REPLY_BROAD_MIN_FOLLOWERS`) took the front tab, waited a fixed 3 s and read once, so a profile X drew later counted
as no answer. With `X_BACKGROUND_READS` it is read in a hidden tab of its own, again each second for about ten
seconds, without a turn of the front tab; the front-tab read, kept for when no hidden tab opens, now reads for up to
ten seconds too. The floor itself (2,000) is unchanged.

2026-12-09, 12:30, redothat's own reason for a refused start — At 12:12 an Instagram goal celebration with several
players was declined "video check did not appear": when redothat's start check finds a clip impossible (several faces
or no face at its start, which the page cannot force), its Start stays disabled and step 3 says why, and the bot
waited 120 s for an enabled Start and logged a timeout. The bot now reads step 3's own lines into the decline
("redothat refused the start: ..."), as it does for a generation page that never comes.

2026-12-09, 12:15, the coach's table report — From 11:06 the coach writes for its agent: "REPORT ... | POST NEXT
...", "ACTIONS", one row per action ("1 | REPLY | @handle | [[x.com/intent/post|...]] | the line | comment 11:32:
..."), a JSON "MACHINE BLOCK", and an Elon alert with a [[Ready-to-post reply|...]]. The bot read none of it ("Nothing
to act on in report 11:06AM"); Benoit: "fix that shit bro, grok.com works you need to find this". `coach.actions`
reads the rows (a row whose last column starts "comment" is a comment on our posts) and the ready-to-post replies
(the post found by its own link in the report): 16 actions in the 11:40 AM report. Its "originals today 24/8 ...
POST NEXT 7:00 AM tomorrow" and "no more posts" are advice to post less, which the bot does not follow (December 5);
face swaps no longer wait for the coach's holds ("do redothat.ai all day", "i dont want to pause anything"). Locally
`POST_CLEANUP_HOURS=6` ("the 1000 mark should be after 6 hours not 5 hours").

2026-12-09, 12:05, X's search limit, redothat's painted frames, sports and dance swaps, one Grok Imagine a day —
Benoit at 11:25: "why x has the background issue again? fix it", "also make sure we do fix that for future". Read
live at 11:28 (bot paused, hidden tab): X answers this account 50 searches a quarter of an hour (SearchTimeline's
x-rate-limit-limit 50; one search page load asks it once). In the 15 minutes before 11:22 the bot sent 20 front-tab
searches, 10 hidden-tab ones and quote lists: X then answered every search with nothing, three empty searches were
read as a wedged Safari, and Safari was restarted about every 15 minutes (22 restarts on December 7, 65 on December 8,
34 by 11:25 today), a black X page each time until X's next window. `x/search_budget.py` counts every search (search
pages, quote lists) and keeps under `X_SEARCHES_PER_15_MIN` (44): the watched author's search may use them all, a
Reply search all but ten, a routine search all but twenty; past it a search waits instead of loading. Empty answers
to different searches pause the searches until X's window ends; an empty search never restarts Safari (blank
ordinary pages still do). Then, in the lab group and here: "lets push hard on redothat.ai ... with Elon or Trump",
"you need to tell bot he needs to accept the frames first" (a Trump remake cancelled before it started), "only do
redothat with elon and trump", "push more content on sports like Trump doing a basketball, a soccer goal, a football
americain thing, baseball etc, while they continue to sing or dance", "all face swap < 30s, from close up far away
etc, with small faces, with lots of characters", "do grok imagine like 1 a day". redothat's default recipe, Auto,
paints one frame per shot and waits, with no time limit, until the remake's owner accepts each one (read in
redothat's code: GET and POST /api/admin/remake/cles); `redothat.status` now accepts them
(`redothat.accept_frames`) and our review still judges the finished remake. A clip is declined only when redothat
finds no face (one close face only since December 7), the opening-frame check no longer asks for a single large
face, the searches start with basketball, soccer, American football, baseball, other sports, dances and
celebrations, and Elon and Trump take turns. Locally `FACESWAP_PER_DAY=20`, `FACESWAP_IN_FLIGHT=6`,
`FACESWAP_STARTS_PER_DAY=96` (the ceilings) and `CREATIVE_IMAGINE_PER_DAY=1`.

2026-12-09, 11:40, the coach's post ideas at their times — Each report ends with 🎬 POST IDEAS, each with its time and
a ready button ("1 · Grok Imagine, cinematic: Grok takes the #1 video crown · 11:45 AM (post this one next)" with its
prompt and caption, "2 · Engagement text post ... · about 1:15 PM", "3 · Credited quote, @cb_doge ... · about 2:45 PM"
with a [[Quote|x.com/intent/post?text=...&url=...]] button), and "Next original: 11:45 AM, idea 1". The bot handed
the report's text to the studio as loose ideas. `coach.post_ideas` reads each idea (number, time, kind, the coach's
prompt, its button's exact text and quoted post); `studio._coach_plan` starts a Grok Imagine idea 35 minutes before
its time from the coach's own prompt and caption (our credit line, the caption's line breaks kept), and posts a text
idea or a credited quote at its time by pressing the coach's Post or Quote button (`post_creative("coach", ...,
coach_href=, page=)`, kind `coach` in creative_posts.json under `COACH_EXTRA_POSTS_PER_DAY`): X's composer must hold
exactly its text and the quoted post's link; a text our wording changes (SI for AI) opens the same kind of link with
our words. "Next original: <time>" holds the studio's other posts until then, as "Hold originals until" does. A
ready clip refused for the coach's hold was dropped as if the day were full: it now waits, as for the gap between
posts. An idea with an excluded word, or three hours past its time, is not posted.

2026-12-09, 11:25, the coach's focused report, its reposts, its newest buttons — From 10:45 the coach writes a
"focused report": an ⚡ ACTION LIST (REPLY, LIKE, REPOST and POST buttons in its order), then 🚀 ELON PLAY,
💬 NEW COMMENTS, 🤝 BIG FRIENDS, 🎯 SMART REPLIES and 🎬 POST IDEAS. The bot knew only the older section names and read
9 of its 22 actions: `coach.actions` reads the new ones (a header is a line of 60 characters at most) and each item's
[[Repost|x.com/intent/retweet?tweet_id=ID]]. A Repost presses the coach's button and X's "Repost" sheet
(`twitter_client.coach_repost`, read live: "Welcome! Now you can repost that.", confirmationSheetConfirm "Repost"),
needs the post to show `unretweet`, never presses a post already reposted (a second press would undo it), and goes in
the ledger as `watch_repost`; the restricted-Replies gate and `can_post` admit it for that one status
(`courtesy.allow(..., ("like", "repost"))`). An item the coach itself marks political ("@JeffXmemes · rally meme
(political, Repost only)") and a post with a studio excluded word are not reposted. At 10:54 the bot read the 9:22 AM
report after the 10:12 one: the same comment is listed report after report and the click pressed the first matching
button, in an older report, so the page scrolled up and the newest reports left it; the newest (last) button is
pressed now, and the page is scrolled to its end before each read.

2026-12-09, 11:05, nothing paused; the coach's ideas and every comment it lists — Benoit at 10:55, after the
coach's buttons went live: "i dont want to pause anything follow everything the coach says we should do". Locally
`CREATIVE_IMAGINE_PAUSED_UNTIL` is blank again (the 01:45 pause until Sunday is lifted), `CREATIVE_IMAGINE_PER_DAY=10`
(1) and `COACH_EXTRA_POSTS_PER_DAY=8` (0 since December 5): the coach's post ideas become Grok Imagine clips between
the studio's slots again; `CREATIVE_MIN_RATING` stays 8. A comment the coach lists is answered past the four answers
a person a day (`judge_comment(coach=True)`: 3 of its first 15 had been refused); the bot's own comment answers keep
the limit. The coach's own hold ("Hold originals until 11:30 AM") is still followed: it is what the coach says.

2026-12-09, 10:45, the coach on grok.com, its own buttons pressed, every report all day — Benoit at 10:15: "the si
maximalist coach page is opened on safari so make sure you do follow everything. Please update your flow so you are
following that coach and doing everything it asks all day long .... every 30 mins", then "click directy from the grok
bot coach stuff", "do not do it yourself just click on like click on reply etc", "those are buttons on the page bro".
He had opened the coach at grok.com/bot/<id> (the same bot as the X chat): that page draws the whole conversation,
every report with its Reply and Like buttons (links to X's intent pages, target _blank), and "Working" while the
coach still writes. `COACH_CHAT_URL` points there locally; `coach_page.read_grok` reads it in its own tab (opened at
the end of the front window when missing, reloaded after 40 minutes without a new report), and a report still being
written is read again two minutes later (the 8:56, 9:22 and 9:50 AM reports had been read mid-writing: "0 actions").
Each Like and Reply presses the coach page's own button (`twitter_client._open_coach`: read live, a click opens X's
page in a new current tab), then the same steps as before: X's Like on the like sheet, X's Reply on the reply box
holding the coach's line, the receipt; a button the page no longer shows, or a line our wording changed, opens the
same link instead. Live at 10:36: @nupura18's comment liked and answered ("Glad it made you laugh this hard.") by
pressing the coach's buttons. Each report's "Hold originals until 11:30 AM" holds every studio post and face swap
until then (`coach_picks.hold_originals`, `creative_store.refusal`), and comment answers are one short real sentence,
never an emoji alone (the coach in every report: "Self-reposts and emoji-only replies drag down reach", "Real
sentences are what travel"; it replaces the lone emoji of December 7). The coach's reposts ("Like and Repost
@JeffXmemes"), its asks to undo the self-reposts made by hand and its post ideas are not done.

2026-12-09, 01:45, Grok Imagine paused until Sunday, then once a day at the level of October 6 — Benoit in the lab
group at 01:23: "pause grok imagine until Sunday then do things to the level of
https://x.com/thesimaximalist/status/2107607335971463430 once a day". That post (October 6, 894.7K views, 2.8K likes,
one prompt on Grok Imagine): "POV: Elon and Optimus just logged into WoW For Ever💀 / Stormwind was not ready. ⚔️🦾".
`CREATIVE_IMAGINE_PAUSED_UNTIL=2026-12-13` locally: before that Toronto date the Grok Imagine kinds (imagine, watch)
have a ceiling of 0 (`creative_store.paused`, `cap`), so no slot, watched-author clip or queued idea of his starts or
posts; an unreadable date pauses. From Sunday `CREATIVE_IMAGINE_PER_DAY=1` locally (2 before) and
`CREATIVE_MIN_RATING=8` (6): creative_prompt.md opens with THE BAR, that post, and the review rates each clip against
it. At 01:37 the studio had drawn a ChatGPT still for a clip; the bot was stopped at 01:38, before Grok was asked.

2026-12-08, 23:05, the people on screen speak, no narrator — Benoit at 22:58: "with grok imagine you still have the
bug where we hear both the real elon musk voice and a narrator voice. make sure we only hear the real voices of the
characters". The prompt told Grok to name each person "EVERY time with full name AND company", so the storyboard of
his 22:40 clip said 'Elon Musk, CEO of Tesla and SpaceX, says "Last lap. I am taking it."': words a video model reads
aloud over the real voice. creative_prompt.md now asks for screenplay lines (`Elon Musk (on screen, lips synced, his
own voice): "..."`, the name alone as the tag, nothing else in quotes, a SOUND part without words); its closing line
and the Agent request say the only voices are the quoted lines (no narrator, voice-over or text-to-speech). The review
reads the transcript itself (`studio._narration`): a word only the description has (CEO, says, Musk, Huang, Nvidia,
SpaceX) or eight words of no scripted line fail the clip as "a narrator voice-over", and it is made once more from a
rewritten storyboard that asks for screenplay lines; a dance's song is never judged so. The 22:40 clip of his idea,
still rendering when the bot stopped, is reviewed that way at the next start.

2026-12-08, 22:45, the coach's own links — Benoit at 22:38: "It doesn't press the buttons inside the Grok chat ...
its not the same i want to use the coach links", then "please do it". Read live in a hidden tab at 22:40: the coach's
Like link (x.com/intent/like?tweet_id=ID) shows the post under X's "Like / Cancel" sheet (`confirmationSheetConfirm`);
its Reply link (x.com/intent/post?text=...&in_reply_to=ID) opens X's reply box already holding the coach's line,
"Replying to @author", with a "Reply" button (`tweetButton`). `twitter_client.coach_like` opens the coach's Like link
and presses that Like once the post itself is on the page (LIKED needs the post to show `unlike`; its one-status
allowance, `courtesy.allow`, is granted before `confirmed_write.run`: granted inside a guard, the restricted-Replies
gate refused every coach Like from 22:50 to 22:55 and those posts were set aside unliked and unanswered);
the report is read from the document viewer alone (`coach_page._READ_DOCUMENT`): the whole page's text held the chat's
history before the document and came back cut after 42 of the 10:51 PM report's 253 comments, without its big friends
and posts;
a page of the coach's links X never draws (no like sheet, no reply box: 23:19 and 23:33, blank until Safari
restarted) is FAILED and tried once more, it waits 24 s instead of 15 to 18, and after three such pages in a row
the coach job restarts Safari (`coach._drawn`, `safari_hygiene.restart_safari`);
the chat is read once a report's "(Toronto time)" header shows (up to 40 s), not at its first 400 characters, and a
read that finds no report is tried again a minute later, once (2026-12-09, 01:34 to 01:56: every read found no
report); a report sent as one long chat message, of which X draws only the last part without its header (the
11:53 PM one: 275 actions), is read by scrolling the chat up, a wheel event first since the chat pins its list to
the bottom, and stitching each window X draws until the header shows (`coach_page.stitch`, `_whole_report`; 32 s
live, then the same chat is not scrolled again);
`twitter_client.coach_reply` opens the coach's Reply link, checks one reply box to that author holding exactly the
line, sends it and needs our own-status receipt (`judge_thanks(coach=True)` for a comment, `judge_reply` for a post,
the Replied store, the Reply spacing and daily ceiling; a line the Account rewords, SI for AI, opens the same link
with the admitted line). Before the Reply link, the post's page is read in a hidden tab (`answered_below`): one of our
posts under it, a Reply sent from the phone, and the coach's Reply is not sent (2026-11-29); a page that cannot be read
leaves the decision to the coach's own "unanswered" list. The coach job uses them for everything: the Like link
first, then the Reply link. A reply to one of our Replies that the coach answers is now answered too (it was liked
only, the 2026-12-05 rule), since "act on each and every action of 'si maximalist coach'" (December 7).

2026-12-08, 22:35, the coach first — Benoit at 22:30: "can you prioritize the grok bot coach", "when bot start". The
coach job's reads, likes and Replies take Safari and the Reply send turn at the watched author's priority
(`coach.PRIORITY`, `work_priority.WATCH`), ahead of the ordinary Reply lanes, and its first turn comes one second
after a start (two and a half minutes before).

2026-12-08, 22:45, every Like and Reply of the coach; the lab group's asks of December 7 and 8 — From 3:15 PM every
report of the SI Maximalist Coach came as a document ("simaximalist-958pm-report.md") and the coach job read only its
card: "0 picks" for six hours. Before that it answered three or four big posts a report and never gave a Like or
answered a comment, while a report lists up to 280 open comments on our posts, each with a ready Reply and a Like.
Benoit in the lab group: "please follow and act on each and every action of 'si maximalist coach' grok bot", "you
click on reply it will reply the person you will just have to click submit", "You are late on SI maximalist coach
replies likes etc please do them every 30 minutes", then here: "like and reply to all the things asked in the grok
bot", "always like before hitting replying". `coach_page.read` opens the newest report document (the chat's
`grok-bot-markdown-file-card`, then /file/<id>); `coach.actions` takes every Reply and Like of its comments, big
friends and big posts (a "Like only" list too); `coach.ordered` does the comments under two hours old first, then the
starred posts, the big friends, the other posts and the older comments. Each turn (every minute; the chat is read
every `COACH_READ_MINUTES`, 10 locally) gives at most `COACH_REPLIES_PER_REPORT` Replies (12 locally) and
`COACH_LIKES_PER_RUN` likes (30): a comment gets `thank_commenter` with the coach's line (`coach=True`, the ordinary
Reply length of 30 words and 160 characters), which likes it first; a reply to one of our Replies is liked only (the
2026-12-05 rule); a big post goes through the Reply pipeline with the coach's line as written (`COACH_VERBATIM`, on
locally), which likes it first; a Like alone goes through `like_courtesy_post` or `heart_follow_up`. A coach pick is
no longer refused as "addressed to another recipient" (11 on December 8), "promotion or engagement bait" (6) or an
unknown language; no-bot requests, the excluded topics and French still refuse it. A report the bot cannot read is
told to the lab group. Reposts and the coach's ready posts are not done. Also from the group, unread since the
evening of December 7: face swaps of Elon (twice in three) and Trump only ("Don't do Jensen stuff just Elon and
Trump", "put Elon on it"), one person singing or speaking ("only do basic video with 1 person either singing or
giving a speech with close face"), English clips only (`lang:en`, "we don't understand non English languages"),
two faces declined at redothat; the blank line before "Made with @grok and redothat.ai" is kept (`post_faceswap`
flattened every line break); a link sent about replies is never a clip to remake. Locally `POST_CLEANUP_HOURS=5`
("auto delete post after 5h if we don't have 1k views", which also deletes today's weak posts as he asked at 19:33)
and `CREATIVE_IMAGINE_PER_DAY=2` ("i would like 2 grok imagine posts per day ... make sure we have Elon Trump or
Jensen with their real voices"): two slots on the day's AI news, 12:45 and 20:15, where Elon, Trump or Jensen talk
in their own real voices; the dance, WoW Forever and series slots are off, their briefs kept.
`accounts/theaishrink/local_settings.env.example` keeps the local settings in the repo without the Telegram token
and the coach's address ("save everything from server on the repo"); `.agents/skills` links to `.claude/skills`.

2026-12-07, 23:20, back to three everyday stories — The six story slots of 19:35 lasted four hours: of the seven
stories the view rules had judged since December 5, six were deleted (483, 456, 15, 604 and 600 views at 16 hours, 347
at 3.6 hours by the 23:00 day pass); only the 14:56 one cleared its floor. Benoit at 10:01: "Let's focus on the one
that make views". The three added slots are gone and `CREATIVE_LIFE_PER_DAY=3` locally again. The 19:29 story ("the
dog sat on the laptop mid prompt") also retold December 5's ("the dog sat on the keyboard mid prompt"), which the
duplicate check did not catch.

2026-12-07, 20:35, a post whose replies are all too old rests half an hour — Benoit at 18:11: "bot is not responding
enough to all replies on our posts". From 20:00 to 20:28 no comment was answered: the comment pass read three posts of
December 6 thirteen times (about a sixth of Safari's time), found 30 replies "not yet answered" each time, and dropped
every one without a word, each past `THANKS_MAX_AGE_HOURS` (24). `commenter_thanks._post_comments` now keeps only a
reply young enough to answer, logs the ones past the limit, and leaves a post whose read found none alone for half an
hour (in memory), so today's posts get the reads. New comments on a resting post still come through the mentions tab.

2026-12-07, 19:35, Replies 20 s apart plus up to 15 s, six stories a day — Benoit in the lab group at 18:12: "You
got to push more we want 1k+ replies per day and we want lots of posts", then "push super hard". From 19:05, with a
Reply's source read in a hidden tab, every Reply lane had a draft waiting and the sends were the limit: each Reply
waited 25 s plus 0 to 35 s after the last one, then took 20 to 26 s to send, about 50 an hour with comment answers,
short of the 53 an hour that 1,000 a day needs over 19 waking hours. Locally `MIN_SECONDS_BETWEEN_REPLIES=20` and
`REPLY_JITTER_SECONDS=15` (25 and 35 since December 4): up to about 65 an hour when drafts are ready; the daily
ceiling (1,400 with uncertain sends), the parent like, one Reply per post and per author a day, the text rules and
the receipts are unchanged. With Grok Imagine off since 18:45, three everyday-story slots join the three
(11:15, 18:15, 21:15, each at least 25 minutes from every other slot), `CREATIVE_LIFE_PER_DAY=6` locally (the
ceiling).

2026-12-07, 19:10, a Reply's source and the watch search read in hidden tabs — The `[SAFARI]` reports had Safari
busy all the time, the Reply lanes waiting behind every other job, and the Operator asked for "way more replies".
Read live while the bot ran: X draws a status page and a Latest search in a hidden Safari tab (`visibilityState`
"hidden") in about two seconds, and X keeps the address as typed. With `X_BACKGROUND_READS` (on locally) a Reply's
exact-source read (`twitter_client.read_reply_source`, 5 to 6 s of the front tab before) and a one-screen search
(`scraper.scrape_x_search` with `scroll_passes=0`: the watched authors' Latest search every 90 s, 9 to 10 s and 15%
of the front tab before) open their page in a tab of their own at the end of the front window
(`safari.background_tab`, two at once at most, one per address), read it with `safari.run_js_in_tab` (never the
current tab of the front window) and close it; no Safari lock is taken. A read that finds nothing there is done in
the front tab as before, and a hidden page still loading never counts as a blank page (only the front tab's reads
restart Safari). Live: Elon's post read in 2.3 s with its text, views and likes, a search in 2.4 s with six posts.

2026-12-07, 18:45, Grok Imagine off, a day cleanup, a heart for a comment, the Elon parody account — Benoit in the
lab group: "Please stop with the grok imagine it's shit" (14:49; the lab bot answered "I'll stop queueing Grok Imagine"
and nothing stopped it), "delete the posts of the day that are low quality with low views - I let you judge how a
successful post is or not ... Do this periodically 3 to 4 times a day" and "I mean delete on Twitter as well" (10:01),
"We got flagged [on blockedforaireply.com] so let's be smart when we reply and not look weird. Especially when people
reply on our posts, just an emoticon ❤️ is always better than a weirdly AI long response" (11:02), "this Elon parody
account follow us and retweet our things Like all tweet auto retweet and auto reply ... same as Elon musk", "all
replies to Elon and to this Elon parody are praising Elon musk", "Make sure you reply to all of them" (09:52-09:55),
then "we want 1k+ replies per day and we want lots of posts" (18:12). Locally `CREATIVE_IMAGINE_PER_DAY=0`,
`CREATIVE_WATCH_PER_DAY=0`, `COACH_EXTRA_POSTS_PER_DAY=0`, `CREATIVE_STARTUP_IMAGINE=0`: no Grok Imagine clip starts
or posts (the 17:15 cinematic still rendering was set `rejected`); news takes go to eight a day (two slots added,
`CREATIVE_NEWS_PER_DAY=8`), stories and face swaps stay. `post_cleanup` runs day passes at
`POST_CLEANUP_DAY_TIMES` (11:00, 15:00, 19:00, 23:00): today's posts on the Posts tab (the lab report's read when
under half an hour old), bot-made and manual alike, at least `POST_CLEANUP_DAY_HOURS` (3) old and under
`POST_CLEANUP_DAY_VIEWS_PER_HOUR` (100 locally, 0 off by default) views per hour of age, capped at the 16-hour floor,
are deleted, weakest first, six a pass at most; a page whose views mostly cannot be read judges nothing. Read at
18:30: today's live posts made 150 to 280 views an hour in their first hours. Of the 16-hour rule's posts 57 of 90
were "kept, views never readable": they were gone before 16 hours (deleted by hand), not misread. A comment answer is
now one or two emoji three times in four (`commenter_thanks.PROMPT`, the Account's `thanks_style`), words only for a
question; a lone emoji already passed the text rules and the composer and receipt checks (Safari draws emoji as
text). `auto_engage_handles` adds `elonmuskaoc` (it quoted our post at 11:54, "I love this app"): liked, reposted
and answered like Elon, one Latest search for both (`(from:a OR from:b)`, the watch would have doubled its Safari
share); the Account's `watched_reply_all_topics` answers every watched post a short warm Reply fits, whatever its
subject (politics and the other exclusions still refuse, selector bar 6 instead of 8), and the watched style praises
Elon. `CURATED_WATCH_REPLIES_PER_DAY=60`, `CURATED_WATCH_REPOSTS_PER_DAY=120` locally. For Reply time: the
manual-reply read every 30 minutes (20), `QUOTE_SCAN_MINUTES=60` (40). The couple series asks for long legs and
captions that name the cast (Benoit, 08:58 and 10:45), for when Grok Imagine comes back.

2026-12-07, 15:40, face-swap searches read the 30 days a week at a time — redothat sat idle from 12:43: every X
search showed the same eight or nine clips, all tried before, since a search reaches only its first ten or so
results of the 30 days (179 searches today, 83 with nothing usable); the few new clips were declined by the
opening-frame check or by redothat. `faceswap._WINDOWS` splits the 30 days in four stretches (0-7, 7-14, 14-21,
21-30 days, with X's `until:`), so every query brings up other clips past the same 5,000-like floor; the log names
the stretch ("Search (Top, days 7-14)"). Each query takes the other tab at the next round and the next stretch every
two rounds, and neighbouring queries differ, so the first searches after a start spread over both tabs and every
stretch. The 2026-12-06 tab rotation `(n + rounds) % 2` alternated only for an even number of queries: with 19,
each query had stayed on one tab. At 15:49 a search's nine usable clips gave three opening-frame declines and an
8-minute pause: `_start` took three leads a turn, a bound on redothat's fetches; every usable clip is now screened
and at most three reach redothat.

2026-12-07, 13:50, Reply candidates read at Reply priority; routine work ages — After the 13:26 restart the feed
sweep handled one candidate every 1.5 to 3 minutes: its exact-source read ran at routine priority and waited behind
face-swap searches, quote lists, reports and cleanups (`[SAFARI]` waits of 55 to 184 s), and each Reply lane reads
one candidate at a time, so the lanes shipped 1 Reply in 16 minutes. `_prepare_source` now reads at Reply priority
for every candidate (it did only for a For You-first candidate). The Safari queue was strict priority with no aging:
a routine waiter that has waited `work_priority.AGE_SECONDS` (90) now ranks as Reply work in its order of arrival,
so routine jobs still get their turn; watched work stays first.

2026-12-07, 13:25, fewer wasted page reads for Replies — From 12:00 to 13:20 the bot sent 5 Replies; the `[SAFARI]`
reports showed Safari busy all the time and the Reply jobs waiting two to three minutes per turn. Two reads were
waste: the coach job opened every post its report picked (about 8 s each) before the pipeline refused 7 of 8 as
already answered, since the coach names the same posts report after report; a pick in the Replied store is now
skipped unopened (`coach.run_coach_cycle`, logged "answered before, not opened"). And the follower floor was read
after the post's page: 22 small accounts in three hours were opened for nothing; `_prepare_source` now asks
`_audience_refusal` first (a cached count costs no read). No rule changes.

2026-12-07, 12:50, an English post with "non-", "pour" or "bravo" is English; the coach's Elon picks keep no
two-minute window — 86 sources were refused today "English-only account: detected en @ 100%": for someone else's
post `content_guard.validate` also refused words French shares with English ("non-trivial", "non-profit", "pour",
"bravo") whatever the detector read. 80 of them were one post of Elon's from 02:16, re-read for the like and the
repost of the priority watch at every turn. Those words now refuse a source only when it is not read as English at
75% or more (`confident_english`); French prose, `_UNAMBIGUOUS_FRENCH_CUES` and the checks on our own text are
unchanged. Every coach report from 12:00 lost its Elon pick as "buffered source freshness expired": the full source
read gave a watched post the priority watch's two-minute window (`reply_pipeline._prepare_source`), and the Reply
click refused it too; a coach pick (`coach_picks.picked`) of the watched author keeps neither. One Reply per post,
the parent like and the daily ceilings still apply. After the restart the pick was drafted at 12:57 ("Nine flights
on the same rocket is unreal.") and refused on the opened page, "selected watched source or media changed or its
review expired": `reply_selection.page_refusal` asked it for the selector review that `source_refusal` already lifts
for a coach pick; it no longer does.

2026-12-07, 11:40, a face-swap source's opening frame is read before redothat — Benoit: "For ReDoThat we going to
need better ones". Of the morning's remakes the review turned down a swap that landed on the wrong person (3/10), one
with a sexual emoji on screen and one on a body in a low-cut mini Santa dress (4/10, "not safe"), each after a 20 to
60 minute render; redothat failed three more ("painted face exceeds 110%", "face could not be measured"). The scraper
now keeps the outer video's poster frame (`video_poster`, pbs.twimg.com only), and with `FACESWAP_FRAME_CHECK` (on
locally) `faceswap._frame_refusal` has Claude read it before a searched clip goes to redothat: revealing clothing or a
sexual pose, sexual content, a child, violence, tragedy, protest or politics, no single clear large face, or a
screenshot declines the clip (kept with the declined sources). A frame that cannot be read or judged never blocks.
Links sent in the lab group skip it. Benoit's other ask, a redothat recipe chosen per video with @TresPoliBot, is
open: our remakes still use the default recipe, with a rating and comment on each.
Live from 11:56 every verdict was logged "Claude review unreadable" ('{"ok": false, "why": "two people, revealing
outfits with bare midriff"}'): `_claude_review` asked every review for a 0-10 rating, and the check let the clips
through, an anime clip with several people included. A review without a rating now needs only its own keys.

2026-12-07, 09:40, the composer's resting progressbars are not a send — The Post-button wait of 08:55 held both GIF
Replies after it (09:24, 09:34), and every GIF Reply from 08:43 had failed. Read live at 09:36 on an empty draft (bot
stopped, nothing posted): with a GIF the Post button is enabled, and the dialog holds two progressbars at rest, a 3 px
bar along its top at aria-valuenow 0 (there with or without media) and the character-count circle
(`dual-phase-countdown-circle`). `_COMPOSER_LEFT` read any progressbar as "busy": after a keystroke X ignored, the
Post button was never clicked (the 2026-12-06 fallback could not fire), and `_post_ready` always timed out. Only a bar
under way (aria-valuenow above 0, or none) now counts as sending, beside a disabled button.

2026-12-07, 08:56, every Reply likes what it answers — Benoit: "please always like a post when you reply to a post
and like a reply when you reply to a reply". Locally `REPLY_PARENT_LIKE_SHARE=1.0` (0.8 since November 29, when
one Reply in five shipped without a like to look less like a bot): every Reply, coach picks included, first likes
its parent and sees the like on the page. A comment on our post is liked before its answer since 08:02
(`thank_commenter`); quotes of our posts and pinned posts were already liked before their answer. A third GIF Reply
came back without a receipt at 08:54 ('nice'), before the Post-button wait loaded.

2026-12-07, 08:55, a GIF Reply waits for X's Post button — At 08:43 and 08:49 two Replies with a GIF ("this is
fine") came back "no exact own-status receipt" and are not on our Replies tab: nothing was published. The submit
check read the dialog's disabled Post button as "busy" (sending) after the keystroke; X keeps it disabled while a GIF
loads, so the keystroke had done nothing. After a GIF, `twitter_client._post_ready` now waits up to 12 s for the
button; still disabled, the draft is left unsent (FAILED, the claim released). The same GIF went through 45 times.

2026-12-07, 08:20, comment answers follow their own rules — From 08:14 the restarted pass declined "I wish these were
reel", a fan under our dance clip, though the comment prompt says to answer "a fan wishing the clip were real": the
shared Reply DELIVERY block framed it ("SKIP if the point requires an unseen clip", "SKIP is welcome"). `ReplyCall`
gains `delivery` (default on); the comment answer leaves the block out (`commenter_thanks.CALL`), keeping the Voice,
the recent-text memory, the hard rules and its own SKIP rules (hostile, insult, spam, sexual, partisan, opt-out).
At 08:44 it still declined "I wish these were reel": the Voice says to skip politics, and the clip shows Obama and
Trump. The prompt now says our posts are parody clips starring public figures, so a fan's friendly comment on one
is not politics (tried on Grok: answered "I'd be front row if it were real 😂"; "Obama Care with Blu-ray" still
declined).

2026-12-07, 08:00, daily series, Elon and Optimus, no narrator; like before answering; the coach — Benoit in the
lab group, December 6 and 7: "for the grok imagine ones please do Elon and Optimus don't bring Trump", "I want every day
series on grok imagine minimum 1 shivon and Elon, 1 Optimus and Elon in wow forever, 1 in GTA6 with Elon Optimus
Trump and gta characters, one funny clip, one dance at the SI White House etc + a cinematic one", "redo the big viral
clips with Elon ... with grok imagine", "Why don't you copy big ai memes", "why do we hear two voices a narrator and
the Elon voice… come on remove the narrator voice", "you forget to like replies before replying ... Always like
first", "follow what SI coach is saying in grok and do everything he says". creative.toml gains `[series.<name>]`
tables (title, brief, note, seconds, quote, queries, min_likes; `config.Series`), whose name is a slot kind: couple
(Elon & Shivon Zilis, wholesome), gta (GTA 6 with Elon, Optimus and Trump), cinematic, remake (a viral post found by
`studio.series_leads`, remade with Elon and Optimus and quoted). Twenty Grok Imagine slots a day (five dances, four
episodes, three gags, two of each series); a series slot keeps its place under the daily ceiling like a dance
(`_held_for_slots`); locally `CREATIVE_IMAGINE_PER_DAY=26` (ceiling now 30), `CREATIVE_MAX_POSTS_PER_DAY=55` (60),
`COACH_EXTRA_POSTS_PER_DAY=6`. The prompt and briefs make Elon and Optimus the stars, Trump only in GTA 6, and ask for
no narrator; the Agent request says so, and the review answers `narrator` (`studio._judged`: a voice-over fails the
clip, a dance's song never does). `thank_commenter` likes the comment through `_heart_script` and reads the like back
before it answers (a LIKE row when it clicked); unconfirmed, nothing is sent. The comment prompt answers every
friendly comment, "lol" included, and stays off politics. 24 coach picks since December 6 were refused "detected
unknown @ 0%" and 8 for the watched author's selector review: a pick now passes both for that exact status
(`reply_selection.basic_refusal`, `source_refusal`). creative.toml and its prompt files are read once per process
(`config.load` caches): a change loads at the next restart, not at the next turn as two notes below say.
`REPLY_BROAD_MIN_FOLLOWERS=1000` locally (2000).

2026-12-07, 06:40, the clip review downloads in a tab of its own — From 06:22 the review of the WoW episode failed
"clip fetch did not finish" again, ranges and all: in the fresh grok.com/imagine tab `fetch_clip` opened, the
download script's own variable never appeared. Safari gives a new tab its address before the page commits, and the
blank placeholder answers readyState "complete": the fetch started there and was wiped when grok.com's page
arrived (02:57 had worked in an old tab already loaded). A tab found by origin alone could also be the bot's front
tab, which the Reply jobs navigate mid-fetch. The fetch now opens its own tab on https://grok.com/robots.txt (plain
text of Grok's origin, never shown in the front tab), addressed by that exact address, starts only once that page
answers its own address and "complete", fails at once when the page is replaced, and closes the tab after. Live:
the 15 s 60 fps WoW episode, 37 MB, in 9.3 s.

2026-12-07, 05:50, a comment the model declines is logged — At 05:48 the model declined 8 of 13 unanswered comments
under our post at 36,500 views, and nothing said what they were: right (spam, hostile, political) or a lost fan.
Each declined comment is now logged with its text ("[THANKS] The model declined ...").

2026-12-07, 04:20, a refused comment answer gets one rewrite — At 04:14 the answer "Wonders, plus a full dance
number 😂" was refused as French ("plus" is a French marker, and the line had no English one), and at 03:21 "Same
energy, he's not letting anything slide 🤣" as an unknown language; neither comment got an answer. Replies get one
rewrite told why since 2026-12-04, comment answers had none. `commenter_thanks._text_refusal` reads the draft with
`judge_thanks`'s text rules, and a refused draft is written once more with the reason. No check is loosened.

2026-12-07, 04:00, every face-swap caption is checked before it posts — At 03:50 a 7/10 Trump remake was ready to
post as "Good girls only, Donald Trump is checking the list ꒰ঌ": a sexual innuendo about him that also points at "the
list" of a criminal case. Set aside by hand before its post (nothing published) and told to the lab. The review
judges the frames and the original's caption; ours, written after it to keep "the spirit" of a suggestive trend
caption, was never checked. `faceswap.write_caption` now writes under explicit rules (no innuendo, no women he picks
or lists, no lists, files, islands, scandals, crimes, courts or jail, nothing that mocks him), refuses a risky word at
once (`_CAPTION_RISK`), else asks Grok whether a reader could take it that way (`_caption_refusal`); a refused caption
gets one rewrite told why, and a second refusal leaves the remake unposted ("no safe caption naming the person").
The Grok Imagine review's `safe` now covers the caption too.

2026-12-07, 03:00, the clip review downloads in ranges — From 02:45 every review of a ready clip failed "clip fetch
did not finish": the grok.com tab every earlier review had borrowed (open for hours, once shown) was gone, and in the
fresh hidden tab `fetch_clip` opened, the whole file in one request stayed pending for minutes, no bytes and no error,
while a 1 KB and a 3 MB range of the same file came back at once (307 ms) and the page's `fetch` was the browser's
own. Each try held the studio worker 3.5 minutes. `grok_imagine.fetch_clip` now fetches the file in 4 MB ranges
(22.3 MB in 2.4 s live, in that hidden tab).

2026-12-06, 22:45, a clip's 60 fps file is as long as asked — At 22:38 the 30 s Mayahi dance's render check took a
15 s 60 fps file of the WoW episode, shown large on its page (the dance started at 22:25 while the episode, re-queued
by hand, still waited to post: two clips at once on Grok's side, against the one-at-a-time rule the check relies
on). The new review caught it (4/10: "a fantasy ride on an armored griffin ... not the South Lawn dance") and the
dance was made again. `studio._check_render` now takes only a file within max(1.5 s, 8%) of both the clip's requested
length and the cut its page shows large; when those two disagree (that page showed the 15 s file large) nothing is
taken. Every clip of the day matched both (30 s: 29.5 to 30.1 s, 15 s: 15.0 to 15.1, 10 s: 10.0).

2026-12-06, 22:35, a WoW Forever episode is not a duplicate on the series words alone — At 22:20 the first clip the
review passed (7/10, the royal gryphon episode) was refused at the post as a near-duplicate of the 10:26 episode: the
two captions shared only "POV: Elon and Optimus just ... in WoW Forever", the series' own frame (Benoit's October
pinned post). As for face swaps at 07:00, the studio's post check now reads a caption without its series words
(`caption_frame` in creative.toml, the Account's own) and without the cast's names (`twitter_client._studio_frame`);
the exact-text check still reads all of it. The refused clip was made ready again by hand after the restart.

2026-12-06, 22:30, Grok Imagine clips reviewed before they post; four nights awake — Benoit in the lab group at
11:03, on our 10:26 WoW Forever episode: "This was trash ... we hear two times the dialog and quality is really bad",
on the 10:08 Christmas clip "This one was good", then "Please have an agent reviewing the grok imagine video before
posting. If the grade is not good enough, update prompt and update video on grok imagine. If it's still not
satisfying after a second prompt, discard it and save it in your data base." The lab bot passed it on and it waited
until 22:00. With `CREATIVE_REVIEW` (on locally) a clip whose 60 fps version is found is reviewed before its post
(`studio._review_render`): its file is fetched inside a signed-in grok.com background tab, never the front one, and
handed back in base64 slices (`grok_imagine.fetch_clip`, no Safari lock; Grok's asset host answers 403 for a clip not
yet shared, measured at 22:15, and serves it once shared), its dialog is transcribed on the Mac by Whisper small through `uv run --with mlx-whisper` (not for a dance, whose song
repeats on purpose), and ten frames go to a fresh Codex session, Claude while Codex is locked
(`faceswap._claude_review` now takes the keys it asks for). Under `CREATIVE_MIN_RATING` (6), not safe, or a line of
three words or more said twice (`studio._repeated_line`), the storyboard is rewritten by Grok from the review and
the clip made once more (`attempt` 2); a second failure leaves it `rejected` in `creative_renders.json` with its
rating, review and dialog, holding its slot and source. Run live on the two clips he named: the WoW episode 5/10,
"The capital is open." at 0.0 s and 9.2 s; the Christmas clip 6/10, hence the bar at 6. A review that cannot run is
tried five times, then the clip posts unreviewed. At 11:26: "Don't sleep for 4 days straight":
`AWAKE_72H_START=2026-12-06T23:00:00-05:00` and `SKIP_SLEEP_NIGHT_DATE=2026-12-09` locally keep the bot awake the
nights of December 6 to 9.

2026-12-06, 20:00, crazy fast dances, single-shot face swaps, our own links — Benoit in the lab group at 19:37,
on our 19:35 Tektonik dance: "It doesn't look like they are dancing crazy breakdance we need them to do fast
movement dances this sucks get better for future grok imagine". The dance brief (creative.toml, read at each studio
turn) now asks for CRAZY FAST dances: full speed from the first frame to the last, sharp hits on every beat, and
breakdance power moves (windmills, flares, flips) on every drop, never a slow sway or a pause; in a breakdance
battle each dancer chains rapid footwork, windmills, flares, a headspin and an air flip without a pause. At 16:12:
"Usually when the face is close to caméra it works better / And when there is only 1 caméra plan in the video":
three face-swap searches for single-shot, close-face clips (talking to the camera, car and mirror selfies, lip sync,
GRWM) come first. His 19:37 link was ".../status/<id>/video/1?a=..." and the /video/1 suffix hid that it was our own
post: it was queued as a face-swap source (twice today; redothat could not fetch either). `lab_chat._ours` reads
the status part of a share link.

2026-12-06, 17:00, a failed render says why — Three remakes in a row failed at 16:34, 16:38 and 16:50, logged as a
bare "failed"; redothat's home page showed "The painted face exceeds 110% of the source face width." for each (five
today, Trump, Jensen and Elon alike, told to the lab group by hand at 16:55). The generation page shows the reason
on the line after "Failure": `redothat.status` now keeps it (`failure_reason`), and the log line, the job's reason
and the lab group's "Render failed" message carry it.

2026-12-06, 15:55, "Start anyway" — Read live at 15:50 on a clip the sheet had stopped (walked to the dialog in
redothat's background tab, nothing confirmed): step 3 shows the warning "Heads-up about the start of the video"
("Mouth movement could not be checked at the start of the video: it may stay frozen. Face at the start: 383 px,
against 415 px at best (92%)") beside the page's own Start, and Start opens a dialog "Start anyway?" whose buttons
are ×, "Start anyway" and "Change video". The 14:52 and 15:48 tries had clicked nothing, then the page's Start again.
`redothat._CONFIRM_SHEET` now clicks only an "anyway" button, anywhere on the page, once; while the dialog has not
shown it waits, and at 60 s it declines the clip naming the page's buttons.

2026-12-06, 15:00, the start sheet is found by its start button — At 14:52 the sheet came back and the bot found
only "Recipe Viggle 480 · 60 s · v2": it took the nearest block around "Heads-up" holding any button. It now takes
the nearest block holding a start, confirm or continue button, never a recipe, buy, cancel, back, change or close
one, and when none fits it logs every clickable of the page, so the label can be read at the next miss.

2026-12-06, 14:25, face-swap searches read Latest every other round — From 12:53 no remake rendered: every Top
search of the sixteen queries showed the same eight or nine clips, already tried, and redothat declined most of
the rest (no face, three and more, longer than 30 s). Searches take X's two tabs in turn, Top then Latest (the
newest clips past the like floor), each query on the other tab at the next round, four viewports instead of three
(`faceswap.candidates`; at 15:20 they still alternated by round only, so Latest came two hours after a restart).

2026-12-06, 14:00, redothat's start sheet is confirmed — The 13:40 log named the cause of the thirteen lost
starts at its first occurrence (13:51): after Start, redothat opens a sheet at /remake?feuille=confirmer-debut,
"Heads-up about the start of the video: At the start of the video, the face is smaller than later on (person
further away ...", with the credits the remake costs, and starts nothing until it is confirmed. The sheet only
shows during a live start (its address alone opens step 1), so its button labels were not read:
`redothat._generation_page` clicks the sheet's "anyway" button, else its start, confirm or continue button, never
cancel, back, change or close, once, logs the buttons it found, and declines the clip naming them when none fits.

2026-12-06, 13:40, a Start that leads nowhere says why — Thirteen face-swap starts since the evening before
ended "generation page did not appear" (21:54 to 13:36, before and after redothat moved to its background tab),
with nothing logged about why; redothat's home page showed none of them as a remake (one Elon remake there is not
the bot's). Start now waits 60 s for the generation page (30 before: Safari slows a background page), and when it
still does not come, `redothat._after_start` logs where the page stayed and what its alerts and error lines say.

2026-12-06, 12:45, the swap review reads the clip's story — An 8/10 Trump remake was ready to post with the
caption "Donald Trump gets called the top visionary and the audience laughs 😂": its original is a German TV
interview whose audience laughs at the guest for naming Elon Musk the top visionary, so with Trump's face it was the
audience laughing at Trump and Elon. Set aside by hand at 12:44 and told to the lab. The review prompt judged "only
what the frames show"; it now also reads the original caption for what the clip is about, and `flattering` is false
when an audience laughs at, boos or mocks the person on screen or the caption makes fun of them.

2026-12-06, 12:10, a Submit ignored while the photo uploads is clicked once more — With a ChatGPT still attached,
five Agent starts in nine sat 60 s on an enabled Submit with the prompt still in the editor (08:38, 08:49, 08:55,
10:07, 12:00; every clip with a song among them), while 10:26 and 11:29 reached their post page within three
seconds: the click came while the photo was still uploading. Grok clears its editor when it takes a request, so
`grok_imagine._second_submit` clicks Submit once more when the prompt is still there under an enabled Submit 20 s
later. A clip that still does not start goes at once from its storyboard alone, and the stills pause for six hours
only after two such failures in a row, counted apart for clips with a song and without one (the pause of 10:07
stopped the stills that worked; a restart also reset it).

2026-12-06, 10:15, dynamic energetic clips; the Operator's ending on every Grok request — In the lab group, on
the 09:22 clip: "This one is not bad but we could have more dynamic dance it feels a bit slow…. Let's give dynamic
energetic clips", then "Please always add this to your grok prompt at the end of / Ok now please put it full 1080p
and 60 frames per seconds some scenes are not that smooth ... please update it one final round / Ask for ffmpeg
smooth 1080p up scaling and 60 frames per seconds 60fps during entire video". The morning's anti-glitch rules had
asked for slow camera moves: creative_prompt.md, the dance and saga briefs and the Agent request now ask for fast,
punchy, energetic motion and a smooth camera that rides the action, still one or two shots, never shaky or
whipping. Every Agent request ends with the Operator's words (`studio._OPERATOR_ENDING`); a long storyboard is
trimmed to leave them room. At 10:07 Grok again refused to start from the ChatGPT still; the clip started from its
storyboard nine seconds later, as designed.

2026-12-06, 09:45, redothat in its own background tab — The `[SAFARI]` reports showed the face-swap job at 7% to
37% of Safari's time (08:14, 08:47): a redothat Fetch held the front tab for minutes while each Reply waited one to
three minutes for its turn. Every redothat page now opens in redothat's own tab (`redothat._open`, `_js` with
`target_prefix`), added at the end of the front window when none is open and closed when the step is done
(`safari.close_background_tab`, never the current tab of the front window); no redothat step takes the Safari
lock. Posting a remake on X still does.

2026-12-06, 09:30, the keyboard went to macOS's out-of-memory window; issues told on Telegram — From 07:48 to
09:05 no Reply was published: after a short memory squeeze macOS opened its "Your system has run out of application
memory" window (loginwindow's Force Quit list, Relaunch and Resume), which kept the keyboard while Safari stayed the
frontmost app. A recorder in the page saw no key event at all, and the reply box still showed its "Post your
reply" placeholder at every send: nineteen Replies and one comment answer unconfirmed, none resent. The 08:25 fix
had read that placeholder as text. `_paste_or_abort` now reads the composer's own editor after Cmd+V: our words
missing, it closes that window (`safari.close_memory_dialog`, its close button only) and pastes once more; still
missing, nothing is sent. The Post click after an ignored Cmd+Return reads the editors only. Typing with
insertText is no way out: X's Draft.js editor doubled the text in Safari (tried in a background tab, nothing
posted). Grok would not start a clip with the ChatGPT still attached (08:38, 08:51, 08:56: Submit started
nothing): such a clip starts at once from its storyboard and the stills pause for six hours. Face-swap captions
name the person since 07:15, so every Trump caption was a near-duplicate of the last Trump swap by its name and
credit: the check now also reads a caption without the cast's names (`faceswap_profiles`); the 8/10 Trump remake
set aside at 08:48 is queued again. The Operator: "when you have an issue send a telegram message to explain
what the issue is": `lab_chat.IssueHandler` reads the bot's log and tells the lab group in plain words (three
uncertain Replies in a row, the keyboard, the memory window, stills, clips not starting, the Grok login, a face
swap that cannot be posted, a job error), once in 45 minutes per issue. "prioritize responding to replies on our
own posts": `THANKS_POST_SCAN_MINUTES=8` locally (15).

2026-12-06, 08:25, no Reply published from 07:48: X ignored Cmd+Return — From 07:48 every Reply came back
"Submission outcome uncertain: no exact own-status receipt" (seven in a row) while the Operator's own answers
from the phone went out. Read live six seconds after a send: the reply dialog still open at /compose/post, the
text in it, its Reply button enabled, Safari frontmost: X's dialog ignored the Cmd+Return keystroke. Our Reply
was not under the parent (checked on @miniii_codes' post). `_submit_or_abort` now reads the dialog after the
keystroke (`_composer_left`): still open with its text under an enabled Post button three seconds later, it
gets one click on that button; a dialog sending (button disabled, progress bar) or gone is left alone, so
nothing is sent twice. Every write through the keystroke (posts, Replies, comment answers, shares) has it.
The browser-layer write tests stub that check (`tests/x/conftest.py`); one test marked `real_composer_check`
runs it.

2026-12-06, 08:15, ChatGPT draws the opening still — The Operator: "for new grok imagine, you can use chat gpt
to generate pictures first to help you, its open on safari", then "dont forget to use chat gpt to generate
photos". With `CREATIVE_STILL_FIRST` (on locally) each Grok Imagine Agent clip first gets its opening frame from
ChatGPT in Safari (`chatgpt_page.make_still`): a new chat in the ChatGPT tab, the prompt typed with insertText,
Send, the "Generated image" read back from its blob in base64 slices, saved as JPEG in `state/<account>/stills/`
(the latest forty). The concept now returns `still`, the first frame described as one photo; the Agent gets the
picture through the page's image input (`grok_imagine._attach_image`, "Remove image" shows it attached) and is
told to start from it as the very first frame. Verified live: a White House dance still and a WoW Forever still
in about 30 seconds each, Trump, Elon and Optimus recognizable. All of it runs in the ChatGPT tab found by its
address (`safari._run_js(target_prefix=...)`; a missing tab is added at the end of the front window by
`safari.open_background_tab`, which never becomes the current tab): the bot's front tab never moves, and the
still is drawn before Safari's lock is taken. A clip whose still fails (a refusal, a limit) starts from its
storyboard alone. A Grok render was not tried from a second tab: the studio counts any new 60 fps file as its
own render's.

2026-12-06, 07:55, more face swaps, redothat busy all day, more dances and WoW — The Operator: "always do
replace them anyway", "i want to see more face swap per day also", "i want redothat.ai to run all day almost",
"i want to see more posts of grok imagine like more dances videos like we discussed breakdances and more
fantasy world of warcraft stuff". "Replace them anyway" is now picked on every remake whenever redothat offers
it (`redothat._REPLACE`: any label, button or radio whose text holds it, checked afterwards): every start of
the morning read "0.0 s far away", and the exact-text click could miss a label with a second line. The
face-swap turn let render checks go first, so with two renders in flight no turn was left for a start;
a start and a check now take turns, a render is first looked at 12 minutes after its start, then every 4,
and a start that finds nothing pauses the searches for 8 minutes. The searches were dry (0 to 2 usable
clips, the rest "already tried"; 80 of the remakes declined had no face or three and more): sixteen queries
for one person close to the camera (speeches, interviews, dances, singing, reactions, POV), 5,000 likes
over 30 days, six searches a turn. Locally `FACESWAP_PER_DAY=16`, `FACESWAP_IN_FLIGHT=5`,
`FACESWAP_STARTS_PER_DAY=80` (ceilings 20, 6, 96). creative.toml: six dances (07:15 to 21:45, every other
one a breakdance battle, `studio.breakdance_slot`, the first of the day included), five WoW Forever
episodes, three gag clips, six news takes, three stories; `CREATIVE_IMAGINE_PER_DAY=16` (ceiling 20),
`CREATIVE_MAX_POSTS_PER_DAY=45` (ceiling 50) and `CREATIVE_MIN_GAP_MINUTES=25` locally so the day holds
them. The dance brief grew past its 2,000-character limit (now 3,000). The Agent skipped its 60 fps
conversion on 3 of the 8 clips of the night and morning (two WoW episodes, an Elon clip): the heavier
interpolation settings of 07:15 took 64% longer on this Mac (46 s against 28 s for 4 s of 1080p), so the
request is back to the plain `minterpolate=fps=60:mi_mode=mci`, interpolated before the scale.

2026-12-06, 07:15, Elon clips as replies, cleaner clips, manual posts judged, redothat ratings — The Operator:
"for Elon i dont want a quote retweet grok imagine, i just want a reply on his post with grok imagine", "grok
imagine is really shit right now the new posts ... so many glitches or its ridiculous", "you should delete even
the manual posts if they dont meet the 1k views in 16hours", "please fill on the redothat.ai website the grade /
note and put comments on why it was good or bad and what should have been changed", "please use unique titles
on redothat.ai for each post". A watched-author clip (`kind` watch) is now a Reply under his post: Grok's Post
to X opens `x.com/compose/post?externalMedia=<grok post>`, and X's intent page takes both
(`x.com/intent/post?in_reply_to=<id>&externalMedia=<grok post>`, verified live without posting: "Replying to
@elonmusk", "<id>.mp4: Ready", "Made with AI"; `grok_imagine.reply_with_clip`); the receipt is read on the
Replies tab. The prompt asks for one continuous shot or two at most, slow camera moves, at most three cast
members close to the camera, 700-1,500 characters, and bans "ridiculous" twists (animals bringing things,
creatures from the sea, objects by the hundred) and the "X brought Y 😂" caption; the 60 fps request names
ffmpeg's clean settings (`mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff`). Two Agent clips (02:22, 05:55)
never got their 60 fps version: the Agent made only 720p cuts. With `POST_CLEANUP_MANUAL` (on locally) the
view rule also judges the posts made by hand from 07:18 on (found on the Posts tab every half hour; Replies
and the pinned post never). Each reviewed remake gets our 0-10 rating and a comment (review, why not posted,
what should change, our post) on its redothat page (`redothat.rate`, the page's `note` select and
`commentaire` box); the seventeen remakes so far were rated from 07:12 to 07:14. redothat names remakes by itself
("Trump · video from December 5", no title field), so the captions are what is unique: the person is named
inside the sentence, never as a "(Name version)" tag, and unlike our last twelve captions.

2026-12-06, 07:00, two 8/10 face swaps never posted: the frame was the "duplicate" — From 23:11 an 8/10 Trump
remake ("they got 43 facial muscles and not one sat out (Donald Trump version)") was refused 142 times as a
near-duplicate of the previous day's Trump swap: the two shared only "(Donald Trump version)" and the credit
line, 3 of 5 content words. The face-swap turn always tried the first ready remake, so an 8/10 Jensen remake
(ready 05:58) waited behind it and render checks ran only inside the gap. `content_guard.is_duplicate(frame=)`
now reads a caption without its series frame (the exact-text check still reads all of it); one admission,
`twitter_client.faceswap_refusal`, serves the chokepoint and the turn; a remake refused at the post is set
aside with its reason and told to the lab (a near-duplicate caption is rewritten once first), and the next
ready one goes.

2026-12-06, 02:05, the login refresh worked; refused ideas name their word — At 02:00:29 Grok's login lapsed
again; the bot ran `grok models` at the first failed call, the CLI logged "auth.refresh.success", and a Reply
shipped at 02:02:41 (two minutes lost, against 42 at 19:17). At 02:02 a castle archery idea was refused as an
excluded topic and the log did not say on which word: a refused idea now names it ("excluded word ...").

2026-12-05, 23:50, dances and episodes keep their place; one start-up clip a day — At 23:02 the day's ten Grok
Imagine posts (`CREATIVE_IMAGINE_PER_DAY`) were used up: the start-up clip of each of the day's restarts and the
coach's extras had taken them, and the 21:45 dance never ran. A gag clip, a start-up clip or a coach extra now
starts only while the day's remaining dance and episode slots still fit under the ceiling
(`studio._held_for_slots`, `_extra_room`); the Operator's own clip ideas and the watched author's clips keep
their own rules. The start-up clip (`CREATIVE_STARTUP_IMAGINE`) is made once a day, not at every restart.

2026-12-05, 22:35, "dead center" is not a death topic — The 21:45 dance ("On the White House South Lawn at
night, President Donald Trump and Elon Musk ... stand dead center and lead a perfectly synced Numa Numa party
dance") was refused as an excluded topic: the word "dead". The stars rule puts Trump and Elon in the middle,
so Grok writes "dead center" often. `excluded` in creative.toml now skips "dead center", "dead-center" and
"dead centre"; "dead" elsewhere is still refused. creative.toml loads at the next start (read once per process).

2026-12-05, 21:30, every commenter answered, not one Reply per person a day — The 21:21 pass answered three
comments and refused five: their authors had a Reply from us elsewhere that day (`REPLY_INVITED_ONLY`'s
one Reply per author a day). On Benoit's "Make sure you do reply to each and every person", an answer to a
first-level comment on our own post is no longer stopped by that rule (`reply_budget.refusal(comment=True)`,
`begin(thanks=True)`); the daily ceiling and the per-person turn cap (`DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY`,
4) still apply, and ordinary Replies keep one per author a day.

2026-12-05, 21:00, comment answers skip the comments we answered — From 20:38 to 20:46 a pass opened 14
comments under our posts and answered one: X does not always draw our answer under a comment on the post's
page, so after each restart (six tonight) the pass re-opened comments it had answered, only to look for a
follow-up to heart. A comment in the Replied store is now closed without a read (we never answer a
follow-up, so it is not one), and each pass logs why the others went unanswered ("not answered: ...").

2026-12-05, 20:45, no film or TV clips for face swaps; a report for Pierre — Benoit in the group: "pierre ...
cares about ReDoThat.ai give him a report", then "give some tips on what to improve? And how?". Of the day's
12 remakes, 3 posted (Trump 8 and 7, Jensen 8, later deleted by Benoit), three came back "Done" with the
original face still there (1-2/10, two of them Netflix or film clips), three failed or stuck; Elon and Dario 0 of
5. The face-swap searches no longer ask for scenes or movie moments and leave out movie, film, scene, trailer,
Netflix, episode, series and anime posts (creative.toml, read at start). Pierre got the numbers
and ideas for redothat in the group.

2026-12-05, 20:30, Benoit deletes from the group; no more coach-idea clips — At 20:20 Benoit sent the group
our 20:19 clip ("The stunt car had a better idea 😂", a coach idea: a self-driving stunt car refusing to crash
on a film set) with "This is shit please delete and drop posting shit like this", then "Please stop doing
shitty things like tuis" and "I did delete it". The bot had queued his link as a face swap and answered "your
clip is next in line". A link to one of our posts, or any link in a message asking to delete, is never a
face-swap source (`lab_chat.own_posts`, `lab_chat.DELETE`); Benoit's "delete <our post>" goes through
`twitter_client.delete_own_post` (only a post the bot made after the view rule started) and the group hears
the outcome; each answer the lab bot sends is logged (`[LAB] Answer to`). Locally
`COACH_EXTRA_POSTS_PER_DAY=0`: no extra clips from the coach's ideas. creative_prompt.md bans movie sets,
film shoots, stunt shows, backlots and "a machine that politely refuses" gags.

2026-12-05, 20:10, Grok's login refreshed by the bot — From 19:17 to 19:59 (and 12:45 to 13:16) every Grok
call failed with "Couldn't set model 'grok-4.7': Invalid params: unknown model id": the CLI's login had lapsed
and a headless call never refreshes it, so no Reply, clip idea, comment answer or group answer went out. A
plain `grok models` refreshes it (the CLI's log at 19:59:57: "oidc try_refresh_pure succeeded ...
auth.refresh.success"). After such a failure `llm_client._refresh_grok_login` runs `grok models` in the
operator's own Grok home, at most every five minutes, and logs it; when calls keep failing the Operator runs
`~/.grok/bin/grok login`.

2026-12-05, 19:50, the lab bot answers Benoit and makes his clips; replies per his tips — The Operator:
"please have bot respond to benoit in channel and do what benoit asks". In the redothat.ai group the bot now
answers every message of Benoit's (first name "Benoit", `lab_chat.is_operator`) and any message naming
@RedothatAiBot with a Grok answer built on live facts (`faceswap._live_status`: replies today, studio posts,
clips rendering, next slots, the studio's recent events, face swaps); a clip idea of Benoit's is queued
(`lab_chat.add_idea`) and the studio makes it next among the clips, after a watched-author clip, under the
ceilings and the 40-minute spacing, without the viewer score (his idea is his call; the excluded topics and
faces still apply). Anything else is passed to the operator's session, which reads the inbox. The 30-minute
report opens on the top 3 posts of the last 48 hours with their source (one X search of our originals), as
he asked at 16:46. His tips at 19:26 ("Reply with substance ... instead of one-word comments", "Ask better
questions ... that invite personal experiences and opinions", "Be consistent with your community"): the quick
card (12%, was 26%) must add something, open questions are 12% (was 2%), thank-yous answer what was said and
make people feel welcome instead of two-to-six-word thanks. Face swaps: Trump three times in six (he deleted
the Jensen swap: "Jensen doesn't look like Jensen").

2026-12-05, 18:20, comment answers read our commented posts; "Bill Gates", not castle gates — The
Operator: "bot is not replying to all the replies we got", after "there are so many replies on my posts
that are not answered by bot like literally the top post that is close to 200k today". The mentions tab is
flooded by answers to our own Replies in other threads (38 of the day's comment pages were refused as not
first-level) and a viral post's comments fall out of it. Each thanks pass now first reads the replies under
our most commented posts: one X Top search (`from:<us> -filter:replies min_replies:3`, two days) every half
hour, then two posts' reply lists a pass, each at most every `THANKS_POST_SCAN_MINUTES` (15), stopping at
X's "Discover more"; the mentions tab is read only when the pass still has room. Every reply is still checked
on its own page (first-level, directly under our post) before its one answer; follow-ups are hearted.
`unrecognizable` names "bill gates": the bare word refused a fantasy episode at "the citadel gates". The
first-viewer check is told what a fantasy episode and a dance are (`studio._KIND_NOTE`): it had refused an
episode for "unexplained 'WoW Forever' jargon", the Operator's own series named after World of Warcraft.
Face swaps: from 13:00 to 18:30 only three remakes started; most clips were declined on redothat after a
two-to-three-minute Fetch (0 or 4-6 faces, or 60 s long). The X search now reads each card's video length
badge (`scraper.video_seconds`), and a clip it shows longer than `FACESWAP_MAX_SECONDS` never reaches
redothat; an unknown length still goes to redothat's own check. Each comment page is read at Reply priority: at routine
priority the first pass answered three comments in thirteen minutes on a post with 197 replies. A reply
X draws with one of ours right under it is already answered and is not opened (19:16-19:27, a pass opened
twenty answered replies and answered none); the post page is scrolled eight viewports to reach the newer
ones, and each pass logs how many comments it found already answered.

2026-12-05, 18:00, dances, majestic fantasy and epic gags; more face swaps; redothat tabs closed — The
Operator, on a pancake-flip clip: "wtf are those stupid post trump and elon cooking ... I said make music
dance stuff with the music I shared with you, do Elon and optimus in fantasy worlds like world of warcraft
in majestuous scenes, and do short funny clips but the ones you currently have are not funny and are
trash", then "I dont see enough face swaps on my profile" and "you open too many redothat you need to close
them from time to time". The prompt's own examples (a cooking show, a game show, a talent show) had steered
every funny clip into a studio sketch. creative.toml now makes ten Grok Imagine posts a day as four dances
(the songs in turn, mostly at the White House, now and then another grand stage), three Elon & Optimus
episodes (majestic fantasy worlds in the style of World of Warcraft, Trump as the realm's king beside Elon)
and three funny clips; creative_prompt.md asks for an epic scene with one absurd twist (the dogsled hit is
the model, never remade) and forbids cooking, game-show, talent-show, studio, office and other small-room
sketches. Face swaps: `faceswap_rotation` shows Trump and Jensen twice in six (their swaps passed the review,
2 of 2 and 1 of 1; Elon's and Dario's did not, 0 of 3 and 0 of 2); locally `FACESWAP_STARTS_PER_DAY=40` and
`FACESWAP_IN_FLIGHT=4`. Each redothat step (remake form, render check, download) closes its own tab when
done, only when the front tab still shows that page; ten had piled up.

2026-12-05, 17:50, Elon watch every 90 s, six news takes — The `[SAFARI]` reports showed the Elon watch
at 25-28% of Safari's time (17:11-17:41, with no new post of his in that half hour) while each Reply waited
one to two minutes for its turn. The Operator: "ok for Elon watch at 90s and yes add 2 news slots". Locally
`PRIORITY_WATCH_INTERVAL_SECONDS=90` (40 before): his posts are seen up to 90 s after they appear, so some
Replies to him miss the two-minute window. creative.toml adds news slots at 05:00 and 22:30 (six a day,
`CREATIVE_NEWS_PER_DAY=6` locally), at the edges of the day, where the 40 minutes between studio posts push
no other slot.

2026-12-05, song dances, Elon & Optimus in WoW Forever, Trump and Elon in the middle, 60 fps only — The
Operator sent five songs ("save them in the repo and do at least 2 video dance a day with grok imagine -
make sure its extremely smooth high 60 frames per second use the agent mode", "I gave you music use that
for 30s grok imagine with agent"), then "revive optimus and elon in wow world continue to do 1 grok
imagine per day", "always put donald trump and elon musk in middle of videos in future", "fully 60 fps"
and "bot shouldnt sleep tonight exceptionally" (`SKIP_SLEEP_NIGHT_DATE=2026-12-05`). The songs sit in
`accounts/theaishrink/dance_music/`, kept out of git (the repo is public; some songs are commercial),
listed by `dance_tracks` in creative.toml and taken in turn. creative.toml now has two dance slots (11:45,
18:45) and a daily `saga` slot (09:50: Elon and Optimus adventure through a WoW-style world, the October
series whose pinned post was "POV: Elon and Optimus just logged into WoW For Ever💀"), still ten Grok
Imagine posts a day; the prompt file and both briefs put Trump and Elon side by side in the middle of
every clip. Measured live: every clip Grok makes is 24 fps (Video mode, the Agent, and a clip page's Upscale
button, whose `generated_video_1080_hd.mp4` is 1920x1056 at 24 fps). The one true 60 fps clip came from the
Agent told in the same request to "use ffmpeg to convert that video to 1920x1080 at a true 60 frames per
second with motion interpolation (minterpolate fps=60, mi_mode=mci), keep the audio": a new 1920x1080 video
at 60 fps beside the 24 fps cut (the Operator's own "tell him to use ffmpeg to upscale to 1080p 60 fps").
Asked only to upscale to 60 fps, without ffmpeg, it made new 10 s clips at 24 fps. With `CREATIVE_60FPS` (on
locally) every Grok Imagine clip is made in Agent mode with that ffmpeg request before its storyboard
(`grok_imagine.sixty_fps_ask`); dances are 30 s and carry their song, attached in the Agent composer from
Grok's library or uploaded. `src/guards/render_store.py` (`creative_renders.json`, disposable) keeps the
clips rendering so Safari is never held while Grok works. Live at 15:05, the first Agent clip did it: its
ffmpeg output (1920x1080, 60 fps, 10.05 s, with sound) got its own post page and showed on the clip's page
only in the side list of the latest generations, beside the 10 s 24 fps cut; the morning's 30 s dance had
two such 60 fps versions too (29.5 s and 29.2 s). Opening the clip moves to its latest video's page, and
that page has no Agent chat box, only the prompt editor: the request lives in the first prompt, never in
a follow-up. Every `CREATIVE_RENDER_CHECK_SECONDS` the studio reads that page; a video counts when it
came after the clip started (the list is recorded at Submit), is not another render's, is shown large or
is a 1080p file about as long as the cut, and measures 50 fps or more (first 600 KB,
`grok_imagine.clip_facts`, ffprobe). Renders go one at a time (`CREATIVE_RENDERS_IN_FLIGHT` 1), so a new
1080p file is the clip's own; a first-frame comparison was tried and does not tell them apart. The 60 fps
video is posted from its own page through `post_creative(grok_post=...)`, from whichever page shows it as
its main video, and X's composer must hold that very file. A clip not at 60 fps within
`CREATIVE_RENDER_TIMEOUT_MINUTES` is never posted. Escape on a Grok clip page closes the clip: never press
it. The first start-up clip was lost at "Agent mode not reached": the Agent button was clicked before the
page answered clicks; the click is now tried up to three times, five seconds each. The side list's
thumbnails load only their metadata (readyState 1), so a video counts from readyState 1 with a known length.
First 60 fps post, 15:39: https://x.com/thesimaximalist/status/2129314733182632291 (1920x1080, 60 fps, 10 s,
with sound, posted from its own Grok page). A 60 fps clip now starts inside the gap between studio posts
(`studio._start_refusal`; news takes and everyday stories still wait), and its post waits for the gap. A
news or story slot waiting for the gap no longer holds the clip slots behind it: the next clip slot renders.
From 13:00 to 17:00 only 39 Replies shipped: Grok answers in five seconds, but each candidate waited minutes
for Safari to read its post and its author. Every ten minutes `[SAFARI]` now logs each job's share of
Safari's time and its average wait (`work_priority.Usage`, labelled by `health.wrap_job`). The first reports
(17:21, 17:31) showed Safari busy all the time: the Elon watch 25-28%, Reply lanes about half, waits of one
to two minutes. So a clip is not looked at in its first 12 minutes (`studio._FIRST_LOOK_MINUTES`; its 60 fps
version came 20 to 28 minutes after the start), the manual-reply read runs every twenty minutes instead of
ten (the page check at the Reply click still closes a post answered by hand), and each quotes list is read
again every 40 minutes locally (`QUOTE_SCAN_MINUTES`).

2026-12-05, face swaps on redothat.ai — The Operator: "we can now do faceswap i have developed a
tool with a friend ... find a very viral clip on tiktok instagram etc... then you ... faceswap with
either trump elon or jensen", "use default algo", "we need the face of the person to be clear and
big", "speech or dance close face", "always do Elon Trump Jensen or Dario", "post the video bro with
similar caption as the original one + you add the name", "lets do 5 to 10 face swap a day", "add all
of this to your repo". I flagged that this reposts other creators' footage, against the December 4
"no stolen videos" rule; the Operator chose to go ahead, so this narrows that rule for face swaps.
`FACESWAP_ENABLED` adds `faceswap_job` (every 2 minutes, its own worker, `src/creative/faceswap.py`):
X Top searches of the Account's `faceswap_queries` (10,000+ likes, past two weeks, up to three searches a turn until one finds a usable clip), then
`src/x/redothat.py` drives redothat.ai in Safari: /remake, the link, Fetch (one or two people found,
else declined), the next profile of `faceswap_profiles` in turn, the default recipe, "Replace them
anyway" when parts are far away, Start. Every 3 minutes the generation page is read; a Done remake
is downloaded through its Save link, eight frames are reviewed by a fresh Codex session (one stable
face, flattering, safe) and Grok re-says the original caption with the person's name. The post is a
local upload (`twitter_client.post_faceswap`, `safari_video.Composer(studio=True)`), claimed in
`creative_store` as kind `faceswap`: studio spacing and ceiling, `FACESWAP_PER_DAY` (6 by default, 10
at most), one post per source for ever, an uncertain send never resent. `faceswap_jobs.json` keeps
every remake and declined source; clips live in `state/<account>/faceswap_clips/`. Off until the
Operator enables it in `.env`.
Then: "dont redo it but find new one", "we need to have redothat.ai always doing something", "maybe
find 20 a day or something minimum": a failed render is never redone; up to `FACESWAP_IN_FLIGHT` (2)
render at once and a new clip starts as soon as one ends, up to `FACESWAP_STARTS_PER_DAY` (24)
starts a day; only reviewed remakes are posted (`FACESWAP_PER_DAY`, 10 locally). Each search logs
how many clips were usable and why the rest were dropped. The profile is picked by its `fiche` radio label line. Studio fix the same morning: the excluded
topics now judge the caption and the premise only, since film words in the storyboard ("lands
dead-center", "shooting angle") had refused every idea; a storyboard past 3,800 characters is cut at
a sentence instead of refused.
Later that morning: "give it a rating on /10 and if you think we should post we post" for semi-failed
swaps; the frame review now rates each remake 0–10 and posts from `FACESWAP_MIN_RATING` (7) when the
person comes across well and the clip is safe. redothat's Save link now opens the share sheet, so a
remake is fetched inside its signed-in page and read back in base64 slices. A Telegram lab
(`TELEGRAM_FACESWAP_TOKEN`, bot @SIMaxFaceSwapLabBot, `src/creative/lab_chat.py`, `lab_chat_job` every
minute): the first group the bot is added to (the Operator, Pierre and the bot) gets every remake
started and why, failed renders, the result video with its rating, review and tip, and every post;
links sent there (X, TikTok, Instagram; "elon", "trump", "jensen" or "dario" picks the person) are
remade before any search, "status" gets a summary, other notes are kept in `faceswap_lab_chat.json`
for the agent session. Grok Imagine prompts now end "Highest frame rate possible, at least 60 fps".
Comment pages read before X draws our post above the comment are read again (up to four times):
every comment on the night's best post had been refused `comment_position` on the first read. `bin/run.sh` loads the video requirements when face swaps are on (the first review died on a missing module); a review that cannot run is retried at the next check. While Codex is locked out (usage limit until December 10) the signed-in Claude Code CLI reads the same frame sheets. Searches widened to ten queries at 10,000+ likes over two weeks (they ran dry within the hour); an
error redothat shows after Fetch ("Video too large: 200 MB at most") declines the clip at once; culture-war
words (cultures, religions, protests, politics) join the excluded topics after a search picked a "Not all
cultures are equal" speech, which redothat had declined before Start. The form is read without the "Previously sent videos" list below it (a title there with "couldn't"
was taken for an error), and a form that reopens on the last clip is cleared with Change before the new link. The face count waits 180 s (long clips fetch slowly) and a timeout logs what the form shows. At 10:00 the Trump remake (8/10) was refused "Restricted Replies: this X action is disabled": the
write gate now admits `FACESWAP` beside `CREATIVE`. Then: "made with @grok ... and redothat.ai" in the
caption, "always upscale to 1080p 60fps with ffmpeg", "the watermark @thesimaximalist with redothat.ai":
`finish_video` renders 1080p (short side) at 60 fps with a two-line badge (Pillow, since this ffmpeg has
no drawtext) bottom right, and `with_credit` ends the caption "Made with @grok and redothat.ai". grok.com moved "Post to X" out of the "Post actions" menu onto the post (three clips failed that morning); the driver clicks it directly, the menu as fallback. Posting a remake and checking a render take Safari at Reply priority, as studio posts do; starting one stays routine, since its fetch can hold Safari for minutes (the Trump remake had waited behind routine reads), and a reviewed remake is posted before any render check. First face-swap post, 10:20: https://x.com/thesimaximalist/status/2129234418913161512 (Trump, 8/10); its receipt was missed because X drew "redothat.ai" as "https://redothat.ai", so receipts ignore the scheme X adds. "Link to a list: paste the link of a single video" is read as a fetch error too. A link wiped by a page still loading is filled again (three tries) until Fetch is under way.
Then: "when we do a new post with this bot, if it does less than 1000 views in 8hours, delete it,
otherwise leave it". `POST_CLEANUP_ENABLED` adds `post_cleanup_job` (every 10 minutes,
`src/account/post_cleanup.py`, records in `src/guards/post_cleanup_store.py`): each post the studio or face-swap job confirmed in creative_store after
the rule started (`since` in `post_cleanup.json`) is read once at `POST_CLEANUP_HOURS` (16; 8 until the Operator's "update the 8h to 16h for the deletion 1k" at 11:30); under
`POST_CLEANUP_MIN_VIEWS` (1,000) `twitter_client.delete_own_post` removes it through the post's own menu
(ledger action `delete`), otherwise it is kept for ever. Replies, posts from before the rule and the
pinned post are never touched; an unreadable count is retried six times, then the post is kept; an
unconfirmed delete is never pressed again. Each deletion is reported to the Telegram lab.
Then, at 11:00: "create a new channel on telegram redothat.ai and bring a new bot redothat bot and brin
pierre and myself", "provide details on what he picked as a face swap and why, when he posted it, when he
gets it, what is his rating", "the same logo as website redothat.ai", "only pick videos up to 30seconds
max", "the best 5 posts we did today with redothat.ai number of views ... and likes etc... a report every
30 mins". The lab is now the group "redothat.ai" (the Operator, Pierre Marx and @RedothatAiBot, whose
profile photo is redothat's "r." logo); the token in `.env` and the chat id in `faceswap_lab_chat.json`
moved to it from @SIMaxFaceSwapLabBot. A clip longer than `FACESWAP_MAX_SECONDS` (30) is declined on
redothat before Start, Telegram links included. The "posted" message carries the time, the rating and our
status link. `lab_report_job` (every `FACESWAP_REPORT_MINUTES`, 30) reads today's face-swap posts on X and
sends the best five by views with likes, replies and reposts; "report" in the group asks for it at once.
`reply_metrics` now also reads replies and reposts.
Then: "bot should say hello and say what he will do", "make sure we do 1 grok imagine and 1 new faceswap
directly when we start and have bot report current status". `CREATIVE_STARTUP_IMAGINE` (on locally) makes
one Grok Imagine post per start outside the slots, under the daily ceilings and the 40-minute spacing;
`FACESWAP_IN_FLIGHT` is 3 locally so a new remake starts beside the two rendering; the report goes to
the group a minute after start.
Then: "the grok imagine dont have enough frame rates please be clear on getting 60 frames per
second", "for the ffmpeg etc you should say it to grok imagine not us since we want to post from the
online platform", "multiple zoom, plans, extremely high quality, detailed, photorealistic ... absolute
cinema scenes", "do 1 grok imagine for each elon musk post". Grok Imagine renders 24 fps (measured on
that day's clip), so every prompt now ends asking plainly for 60 frames per second, photorealism and
several camera angles and zooms, and the brief asks for at least four shots; storyboards are cut at
3,700 characters. Clips still go out through Grok's own Post to X. Locally `CREATIVE_WATCH_PER_DAY=20`
and `CREATIVE_MAX_POSTS_PER_DAY=30` (the ceilings). "Follow more the grok bot except the one where he
says post less or reply less": lines advising to slow down are dropped from the coach's ideas
(`coach.SLOW_DOWN`), `COACH_EXTRA_POSTS_PER_DAY=8` locally. "sometimes reply with a GIF, like maybe
30% of the time": `REPLY_GIF_SHARE` (0.3 locally), a stable draw per status, the GIF search follows
the Reply's mood (`reply_style.gif_for`), best effort. The group report now reads every post of the
day on our profile (`reply_metrics.own_posts_today`): totals, redothat.ai's share of views and likes,
the best three with their source (redothat.ai, Grok Imagine, news take, or manual) and every post.
Then the Operator's list: "Bring posts funny like 'Bought gta6 for my sons today they are living their
best life, I can finally do my videos in peace haha'", "Try to find relevant accounts to follow everyday
like 10 to 20 the best ones and follow them + like and comment their pin post + like another post of
them ... at different time of the day", "when big accounts or verified accounts like or retweet our
posts, we make sure we follow them + we like and reply on top of their pin post and we like a random
post relevant in their home page", "Bring what he suggest as new content new reply". `growth_job` (every
`GROWTH_MINUTES`, `src/replies/growth.py`, records in `src/guards/growth_store.py`): one account per
turn, an unfinished one first, then a verified account (`FOLLOWBACK_BIG_MIN_FOLLOWERS`, 1,000) that liked
or reposted one of our last 36 hours of posts (likes and reposts lists, every `FOLLOWBACK_SCAN_MINUTES`),
then a relevant pick (AI bio, `FOLLOW_MIN_FOLLOWERS`, mid-size before giants) from the authors our Replies
read, spread evenly from 07:00 to 21:30; each gets the follow, a like and one Reply on its pinned post and
a like on one other recent post (relevant first). Picks are the follow policy's `PICK` relation; an
engaged account needs no AI bio, the excluded topics still refuse it. `courtesy.allow` lifts, for that
exact status only, the 24-hour age, the AI-topic evidence, the follower floor and the one Reply per author
a day; coach picks also skip the author-a-day rule (three picks a report were refused on it). Locally
`GROWTH_FOLLOWS_PER_DAY=15`, `FOLLOWBACK_BIG_PER_DAY=15`, `MAX_FOLLOWS_PER_DAY=30` (ceiling raised from 20
to 40). Everyday stories: a `life` studio kind, three slots (06:50, 13:45, 19:30), text typed in X's
composer, written from `creative_life_prompt.md`, the one place the persona tells a made-up moment of her
life; the Reply Voice is unchanged (`CREATIVE_LIFE_PER_DAY=3` locally). A kind at its daily ceiling no
longer holds the slots after it. News takes: `CREATIVE_NEWS_PER_DAY=6` locally. Memes stay our own Grok
Imagine creations: other people's memes are never reposted with their watermark removed.
Then, on our top post of the day: "there are so many replies on my posts that are not answered by bot".
Only 8 comments had been answered: a thank-you gave up "too soon after the last Reply" whenever an
ordinary Reply had taken the shared slot, and from 12:45 to 13:16 a lapsed Grok CLI login failed every
draft while the log showed only a harmless warning ("--disallowed-tools ... names no tool"). A comment
answer now waits for the next Reply slot at the watched-author priority (`reply_pipeline.reply_slot`),
each pass reads 60 mentions and answers up to `THANKS_PER_CYCLE` (10 locally), and CLI failures are logged
by their error line (`llm_client.error_line`). `following_count.json` was resynced to the profile's 571.
Then: "please reply to people quote retweeting my bangers and like it bro". `quotes_job` (every 5 minutes,
`QUOTE_THANKS_ENABLED`, `run_quotes_cycle` in `src/replies/growth.py`) reads the quotes list of our posts of
the last 36 hours (most viewed first, two lists a turn, each every `QUOTE_SCAN_MINUTES`) and likes and
answers each quote once, the draft told the post quotes our own (`Candidate.note`). A courtesy Reply also
lifts the parent-like floor, at admission and at the click (coach picks too, at the click). The growth
job's pinned-post Reply had no ReplyCall and raised in the pipeline; both jobs now declare one.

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

2026-12-04, Grok not found after the 20:13 restart — From 20:19 every Reply and every studio
concept failed with "grok is not installed" (rc=127): that start had a PATH without `~/.grok/bin`.
The model client now also looks in `~/.grok/bin`, `~/.local/bin`, `/opt/homebrew/bin` and
`/usr/local/bin`, and `bin/run.sh` appends them to PATH. Restarted on the Operator's request.
At 23:55, "i dont see enough grok imagine stuff though ... increase it", then "10 per day is cool":
creative.toml has nine Grok Imagine slots plus the daily dance (10 a day, `CREATIVE_IMAGINE_PER_DAY=10`
locally) and four news takes. Spacing (40 min) and the first-viewer check are unchanged. Sleep stays
23:30–04:30 ("5h a night") from December 5; the night of December 4 is skipped.

2026-12-04, grow hard: a Grok Imagine studio, AI news takes, the coach, 1,000+ varied
Replies — The Operator: "update fully this repo so we get more followers more likes and more
everything", "Do not bring videos you steal somewhere else, only legit creative new content",
"at least 1000 responses per day", "sound like a real person not like a bot and be mindful on
repetitive anwsers", "vary diversify responses between long responses, short ones with emoticons,
medium ones, smart ones, sharp ones, funny ones", "bot can use grok imagine at
https://grok.com/imagine using safari", "post it from grok imagine app directly so it shows the made
with grok imagine on the X", "make at least 5 grok imagine posts per day like big bangers", the
daily White House dance "like we did", "any Elon musk tweet directly like and retweet as fast as
possible ... and generate a grok imagine that you can upload as a response", "we post something they
reply on it we reply on their reply then if they reply we just heart it", "never reply more than 1
time on a reply thread", "there is a SI maximalist coach ... follow what the bot says ... on top of
your flow", "i give you full control", then "create pr merge it push it and restart bot".

- No more videos from anyone else: `VIDEO_ENABLED=0`, `VIDEO_LIVE=0`, `VIDEO_SHARE_ENABLED=0` locally.
  Every own post is our own Grok Imagine creation or a take quoting AI news.
- Studio (`CREATIVE_ENABLED`, `studio_job` every minute, `src/creative/`, Account `creative.toml`
  and its two prompt files): ten Toronto slots a day, five Grok Imagine bangers, the daily dance
  (the SI team at the White House, 15 s, 16:9, festive caption plus "Made with @grok @imagine") and
  four news takes quoting the hottest fresh AI post (Top searches, 300+ likes, under 12 hours).
  A banger riffs on today's AI news (it may quote the post) in the formats other Grok Imagine
  creators are winning with (one Top search of viral Grok Imagine posts every 90 minutes). Concepts
  come from Grok (the Reply route); every prompt ends "1080p, 60fps, super smooth framerate".
  `src/x/grok_imagine.py` drives grok.com/imagine in Safari: Video mode, 1080p, 6/10/15 s, aspect,
  prompt, Submit, the clip on /imagine/post/<id>, then Grok's own "Post actions → Post to X", which
  opens X's composer with the clip attached; we paste the caption (and the quoted status URL last)
  and click Post. If the tab moves to another post while the clip renders, the driver goes back to it.
  The same evening the Operator called a Mars clip captioned "The Dec 10 waitlist just got a lot
  longer" "missing context" and said a Satya Nadella clip "doesnt look like" him: a standalone caption
  may not lean on news the viewer cannot see (`viewer_refusal`: a news-hook pattern, then a Grok
  first-time-viewer check that must find the post clear and score it 7/10 or more); news-driven ideas
  quote their source; faces are limited to the cast Grok Imagine renders (Elon, Trump, Jensen, Sam,
  Dario, Zuckerberg; `unrecognizable` in creative.toml drops the rest); the proven formats lead the
  prompt. Replies that mostly restate the author's post are refused (`recap_refusal`). First live post, 18:54 Toronto: https://x.com/thesimaximalist/status/2129001325287342418
  (15 s 1920x1056, X's "Made with Grok Imagine · Make your own" label, Satya Nadella's post quoted).
  `twitter_client.post_creative` is the chokepoint; `creative_posts.json` (guarded) keeps one post per
  source for ever, daily ceilings by kind (imagine 10, news 4, watch 8, all 22 locally) and 40 minutes
  between studio posts; an uncertain send stays pending and is never resent. X draws a quoted post
  without a link, so the receipt matches the quoted author's handle.
- Watched author: every new original is liked and reposted at once (`watched_action_share = 1.0`,
  `CURATED_WATCH_REPOSTS_PER_DAY = 60`), a post with no detectable language included (the first
  live hour refused one; French and content refusals still stop it) and gets a Grok Imagine response quoting it within 45 minutes
  (10 s clip, ten minutes from the last studio post). Grok's share button opens a new post, never a
  Reply, so the response is a quote, as in the Operator's "Like this? 🤣" hit. Elections, wars,
  tragedies and the other `excluded` topics of creative.toml get no clip.
- Coach (`COACH_CHAT_URL`, `coach_job`, `src/replies/coach.py`, `src/x/coach_page.py`): the Grok bot
  in X chat posts a report every 30 minutes. Every 15 minutes the bot reads the chat (shadow roots,
  scrolled to the newest report), answers each picked post under four hours old with the coach's own
  angle through the ordinary Reply pipeline (`Candidate.coach`, rewritten in our voice), and hands the report's ideas to the
  studio (preferred in its concepts, up to three extra coach posts a day). A pick lifts only the AI
  topic and like-floor checks for that exact status (`core.coach_picks`); heads-ups are logged.
- Replies (Grok `grok-4.7`): 1,400 a day at most, target 1,000–1,400, 25 s plus 0–35 s jitter, the
  watched search every 40 s instead of every 5 (it took half of Safari's time on November 24). A style
  card per draft (`src/replies/reply_style.py`: tiny with emoji, short, warm, funny, now and then sharp,
  rarely smart or a question; never the same card twice in a row; emoji used recently are avoided).
  After the first live hour the Operator said "replies are too robotics not enough human and are too
  long": two short sentences, 30 words and 160 characters at most, casual texting tone, and analyst
  shapes ("X is the headline, but", "the real story", "turns X into") are refused (`ROBOTIC`); the
  coach's lines are now an angle for our own short draft, never pasted; a thumbs up at most once in four;
  refused when the first two words repeat two of the last ten Replies or the last three words repeat
  one of the last thirty; a refused draft gets one rewrite. Both Voice files follow the live bio.
- Conversations: a first comment on our post still gets one Reply; a reply to one of our Replies is
  liked once (`heart_follow_up`, `THANKS_HEART_FOLLOW_UPS`), never answered. Manual Replies still close
  their post (`manual_replies_job` and the page check at the Reply click).

2026-11-29, look human; never answer a post already answered by hand — Before a
restart the Operator says "i dont want to look too spammy or like a bot", then
"make all changes to look like human also dont reply to posts already replied or
if i replied manually with my phone already" and "like 80% of replies". The
ledger showed 423–596 Replies a day, each one after a like of its parent.

- Ordinary Replies: `MIN_SECONDS_BETWEEN_REPLIES = 120` plus 0–180 s jitter (two
  to five minutes apart), `MAX_REPLIES_PER_DAY = 200`, targets 200. Thank-yous
  share that spacing.
- Watched author: his Reply keeps an 8-second gap from the last Reply
  (`action_guard` spacing is target-aware), so the two-minute window survives the
  slower pace; 20 Replies and 25 reposts of his a day at most.
- `REPLY_PARENT_LIKE_SHARE = 0.8`: a stable draw on the status ID decides whether
  a Reply first likes its parent; one Reply in five ships without a like. The
  watched author's selected posts are still liked by the action job.
- `manual_replies_job` (every ten minutes, twenty from 2026-12-05; first at start) reads our profile's
  Replies tab and adds the post right above each of our Replies to the Replied
  store, so a Reply sent from the phone closes that post before any draft. The
  page check at the Reply click stays. A wrong pairing only ever skips a post; a
  manual Reply older than the four viewports read is only caught by the page check.
  The first live read found the tab still empty after six seconds; the first viewport
  now waits up to twelve more and its answer is logged. The next read recorded nine
  answered posts the store did not have.
- Launch and stop scripts select the bot by its working directory
  (`bin/bot_pids.sh`): `bin/run.sh`'s bare `pkill -f "python.*main.py"` had
  also killed the video pipeline's ComfyUI server (`main.py --port 8188`) mid-render
  at 22:33. Never stop a process by the bare name `main.py`.
- Grok: `grok-4.7-build-fast` now fails most calls ("unknown model id"; one
  draft in six got through). Replies use `grok-4.7`, which the CLI bills as
  `grok-4.7-build`; the output check accepts exactly one served model of the
  requested family and still refuses any other.

# AGENTS.md

2026-11-25, one share every ninety minutes, cast required — After the two test
shares the Operator says "lets do 1 repost every 1h30 all day make sure it fits
our stuff with Elon trump jensen or the other tech ceo which was not the case
here" (the burger clip he had named himself), then "restart bot". Locally
`VIDEO_SHARE_WINDOWS=07:00-23:20=11` and `VIDEO_SHARE_SPACING_MINUTES=90`
replace the coach's four windows. `VIDEO_SHARE_REQUIRE_CAST=1`: the frame
review answers `cast_shown`, true only when the creator's text or a legible
caption names someone of the video taste (never a face alone), and the job
queues nothing without it. Every `video_share_queries` search now names the
cast. A slot stays an opportunity: no fitting clip, no share. Own uploads stay
off. The bot is restarted on this request.

2026-11-25, no own uploads; shares and Replies only — After a pause at 16:34 the
Operator says "dont do any posts anymore just the responses and the rest - dont
post new things except the post from a X video where you double click". Local
`VIDEO_WITH_REPLIES=0`: the video scheduler and its workers do not run beside
Replies, so nothing from outside X is uploaded. Replies, thank-yous, the watched
author's likes, reposts and Replies, and video shares (`VIDEO_SHARE_ENABLED`)
stay. `bin/run.sh` loads the video requirements when shares are on, since their
frame review uses the video modules. On "can you try one" two shares shipped by
hand outside the windows: one the job chose ("The crowd gets it 😂") and one the
Operator named ("Burger hype overload 🍔"). The bot stays paused until an
explicit start.

2026-11-25, no watermark at all, first-level thanks only, share reviews get
Safari — After the four live tests the Operator pauses (12:32), then asks:
"lets not add anymore our watermark to the videos ... any video we post with
bot"; "never respond to a response to our response ... reply to replies only if
the reply is the first reply to the thread"; "if we already replied manually ...
dont reply again"; and why no video share and no Elon reply came in the half
hour the bot ran. Then "restart bot when ready".

- `stamp_watermark = false` (Account): the render draws nothing and needs no
  placement; the output gate requires `watermark_present = false`, so an older
  stamped render is held until rendered again. Foreign marks are still removed
  and still hold a clip (`clean_watermarks_only`). This ends the
  @thesimaximalist stamp of 2026-11-01 for this Account.
- Thank-you: the comment must be the second post on its page, directly under a
  post of ours that starts the thread (`not_first_level`, `parent_is_a_reply`).
  Nothing is answered under one of our Replies in someone else's thread; the
  first live thank-you had gone to exactly such a comment.
- A reply written by hand already stopped the bot: every Reply and thank-you
  reads the page and refuses when one of our own posts sits below the target.
  It only sees what X renders on that page.
- No share in the 12:00 window: the frame read asked for Safari at background
  priority, waited five seconds, lost to the Reply jobs every time and dropped
  the lead. It now asks at Reply priority and a deferred read keeps its lead.
- No Elon reply: his search showed the same seven posts for the whole run; none
  was new inside the two-minute window. Nothing to fix.
- "Elon robot jam" (12:00) against the pinned "Elon and Optimus" post of
  October 6: the two fingerprints share no frame, so the bot holds them to be
  different videos. 53 of the 169 own video posts on record have no
  fingerprint, so a repeat of one of those would not be caught.

2026-11-25, first live sends and what they caught — On the Operator's "lets go",
one thank-you (https://x.com/thesimaximalist/status/2125622302717177919), one
watched Reply with a GIF (https://x.com/thesimaximalist/status/2125626095772786968)
and one video share (https://x.com/thesimaximalist/status/2125632102364315980)
shipped, the two-minute window lifted for that one test on an older post. Nine
defects surfaced and are fixed with tests: the submission reservation applied
ordinary Reply text rules to a thank-you; a short watched Reply with no
detectable language, or with one word both languages share (" on "), was refused
as not English; the prepared watched Reply still expired after a fixed sixty
seconds; a watched quote post was compared with its quoted text included and
always refused; that refusal was silent and now logs its reason; the selector's
twenty-second model limit cut two of seven calls (thirty now); the video
history was asked with a float where it wants an aware time, which stopped every
share and the thirty-minute thank-you pace; a fresh share claim held its own
submit back; the share receipt was looked for on the source page instead of our
profile, and the composer text check counted an emoji X draws as an image.
Share searches use plain words plus the job's own `since:` date (emoji
alternatives returned nothing), and the cast in the video taste is a preference
for shares, never a requirement.

2026-11-25, viral AI videos from X with a short take — The Operator's coach:
"quote big viral AI videos with a 2-4 word take ... right click on the actual
video ... and click post. do it at least for 4 to 6 videos a day ... between 8
and 9, 12 to 1 pm, 5 to 6 and around 10 PM", with an example of the Operator's
own that reached 24K views. `VIDEO_SHARE_ENABLED` (on locally) adds
`video_share_job`: one X Top search per turn from the Account's
`video_share_queries`, a like floor read on the exact page (500), the existing
sampled-frame review with two added answers (`take`, `brand_fit` under the
video taste, so Trump and Elon are never mocked), then `post_video_share`
opens the player's own "Post Video" menu, checks that the composer holds
exactly that media beside `postVideoRemove`, pastes the take and requires an
own-status receipt. `video_shares.json` keeps one permanent claim per status
and per media. Windows (`VIDEO_SHARE_WINDOWS`): 08:00-09:00 five, 12:00-13:00
three, 17:00-18:00 six, 21:45-22:30 two; ten minutes between shares and from
our own video posts; sixteen a day at most. A window is an opportunity, never a
quota: "at least 4 to 6" is the aim, not a promise. This is the second profile
publication allowed beside restricted Replies, and it is separate from our own
uploads, which still come from outside X. Verified live up to the paste step,
without submitting; no share has been posted yet.

2026-11-25, thank every commenter; answer about three watched posts in ten — The
Operator, with notes from a coach: "always reply 1 time when people reply on our
posts ... Thanks and ... the emoticon ... do it naturally like dont spam", "first
30 minutes of a post, reply to every comment"; for Elon "Dont auto retweet like
and comment all his posts. Do it maybe for 30% ... the one that are relevant to
us ... within 2 minutes ... Ideally add a GIF", "Always like and retweet the ones
you respond to. the other 70%, retweet and like 50% of them", "be nice and sharp
... you are a fan". The bot stays paused; this loads on the next requested start.

- `thank_commenters = true` (Account): `commenter_thanks_job` reads the mentions
  tab and sends one short Reply under each comment that sits directly under one
  of our posts. This is the one conversation turn `standalone_replies_only` now
  allows; debate, replyback and babysitter stay off. The browser refuses a
  comment whose parent is not ours, a thread where we already appear twice (a
  reply to our answer) and a thread we already answered. `judge_comment` and
  `judge_thanks` own the rules: opt-in, Blocked account, own post, opt-out, one
  per comment for ever (Replied store), one per author per day, daily ceiling,
  spacing, at most 12 words and 80 characters, no link, mention or hashtag,
  never the same line as one of the last three. `thank_commenter` ships only
  with an own-status receipt. A full pass runs every three minutes, every minute
  for thirty minutes after one of our video posts (`THANKS_HOT_MINUTES`), then
  up to ten per pass. `thanks_style` carries the Operator's own recent answers.
- Watched author: `watched_action_share = 0.5`. A post the selector approved or
  that we answered is always liked and reposted; of the other posts a stable
  draw on the status ID takes half, once the Reply window has closed. The
  selector prompt asks for about three posts in ten, the relevant ones, with no
  quota; `watched_reply_style` holds the tone (his own short register, a fan,
  nice and sharp). The Reply window is `PRIORITY_WATCH_REPLY_WINDOW_SECONDS`
  (default 60, 120 locally): a goal, late work is still discarded.
- GIF: the selector may return a two or three word `gif` search;
  `reply_to_tweet(gif_query=...)` picks the first result of X's own GIF search
  in the composer. Best effort: the Reply ships without one when the picker
  fails. Verified live on an empty draft; no GIF has been sent yet.

2026-11-25, hourly videos from outside X, no mark but ours — After a pause at
09:16 Toronto (the bot stays stopped until an explicit start), the Operator sets
the video rules: "1 post every 1 hour", the best candidate, never a duplicate,
"cleanly remove all watermarks and only keep @thesimaximalist", "from outside X
and not be on X yet", 1080p 60 fps, an AI meme or AI song with Trump, Elon,
Jensen, Sam, Dario or Zuckerberg, Trump and Elon "in good posture", "the most
viral on another platform ... OR an underdog if our rating is high", ideally on
the current trend ("right now jensen is a solid trend").

- Seventeen windows, hourly from 07:00 to 23:00 Toronto (`scheduled_daily_cap = 17`).
  A window is still an opportunity: an empty reserve skips.
- `x_exclusive = true`: an X source is refused and the final gate accepts only
  `checked_no_match`. This ends the 2026-11-04 allowance for X sources and for
  copies under 50,000 views. `[platforms.x]` is disabled. The check is a bounded
  X search, not proof of global absence.
- `clean_watermarks_only = true`: the source inspector locates logos, icons and
  credits (`foreign_marks`, small boxes only) and the render removes them with
  the OCR-measured ones; the output inspector must report
  `foreign_watermark_visible = false`, and another account's handle that OCR
  still reads in the output overrides it. Subtitles and scene text stay. This
  narrows the 2026-11-01 "overlays may remain" allowance for marks.
- Underdog: an Instagram reel below the audience floors but with 5,000 plays or
  200 likes reaches inspection, then needs 75/100 on the inspector's own
  judgments (`underdog_min_editorial`), in source and output. Posted clips
  scored 64 to 79.
- `trend_cast = ["jensen"]`: every other Instagram search turn reads a trend
  query, and among comparable ready clips the trend cast is chosen first. The
  list is the Operator's; nothing measures the trend.
- 1080p60, cast, portrayal and permanent dedup were already in force.

The morning's three skipped slots had a cause: the X duplicate check failed on
every turn at one search result with no playable video ("native video duration
unavailable"), so approved clips never became ready. After three reads such a
post is recorded in `novelty.unreadable_posts` and the check moves on; any other
read failure still fails it.

2026-11-24, twenty windows, creator credits removed, the real capture cause —
The Operator asks "lets do 20 posts a day", "GO push hard today", and "please
remove watermark why do we see evolving ai ... fix it for future". Twenty video
windows now run every fifty minutes from 07:00 to 22:50 Toronto
(`scheduled_daily_cap = 20`, bound raised to 24); each stays an opportunity, an
empty reserve still skips and no gate is lowered. Inspection gets 600 Codex
calls and 30M input tokens a day. `remove_source_logos` also removes a
persistent creator handle or name anywhere in the frame (text starting with "@",
or matching the creator), never a title or subtitle. The capture failure was a
redirect race: the first poll answered on `/reel/ID`, the read then asked only
that address, and Instagram had moved the tab to `/reels/ID`. Every poll now
tries all three addresses. This supersedes the five-window schedule above.
With captures flowing the inspector became the limiter: a 258K-like reel was
refused for a 5.5/10 opening against the floor of 6. `min_hook_score = 5`; the
audience floor and every other gate are unchanged.

2026-11-24, Instagram captures died beside Replies — After two posts the reserve
was empty: every Instagram capture since 01:03 (twelve reels, one at 994K plays)
ended "source player unavailable: ValueError". The reel tab was gone on every
poll ("Requested source tab is not open"), the empty answer reached `canonical('')`
and raised. Capture now opens the page again when the tab is missing for four
polls (twice at most), ignores a not-yet-JSON answer, and names the failure
"source page did not stay open". What closes the tab beside Replies is not yet
identified. The failed reels were queued again.

2026-11-24, 1080p 60 fps and no source corner logo — After the reopened 07:00
post the Operator says "you left the watermark top right", "i wanted 1080p 60 fps
upscale" and "always do the upscale". `upscale = true` renders a 1080-pixel short
side (Lanczos) at a constant 60 fps; repeated frames, no invented
motion, and technical QC expects 60. `remove_source_logos = true` removes small
OCR-measured text that stays in one corner on at least 60% of the cut's sampled
frames (platform logo, creator credit) with ffmpeg `delogo`; subtitles and centred
text are never touched, and a logo with no readable text is not detected. The
output inspector is told both edits are approved. This narrows the 2026-11-01
"overlays may remain" allowance for corner logos only. The Operator also says
"you are the one running the bot do it": while he is away the agent restarts
through `bin/run.sh` when a merged fix needs loading. Asked for "the most trendy
video" and "thousands of views": ranking already prefers the most-played leads;
views are not something the bot can promise.
The first upscaled render was held ("output overlay quality uncertain"): the
retained-overlay pixel proof compared a 960-wide output sample with a 720-wide
source sample and found no frame of equal size. Both are now compared on the
output's raster when proportions agree; the sharpen filter was dropped so the
upscale stays verifiable against the source.

2026-11-24, short captions died at the Post click — Reopening the missed 07:00
slot on the Operator's "lets do the 7 AM slot right now" showed the third and
decisive cause: the upload was ready, then `authorize_submit` refused the caption
("English-only account: detected unknown"). A name and three words have no
detectable language, so no short caption could ever ship; the midnight post used
the long form. The video publisher now passes `short_title` for a short-caption
Account: an unknown result of at most 45 characters passes for that caller only;
detected French, French cues, Replies and ordinary Originals are unchanged. The
refusal reason is logged instead of a bare `ValueError`.

2026-11-24, empty 07:00 slot: two starvation causes — The Operator reports no
video this morning. The 07:00 slot closed with no eligible clip. (1) Every
publisher read turn first reopened Home to prove the Safari account, waiting
eight seconds; beside Replies that failed 61 times overnight and each failure
stopped preparation. The proof now waits up to 25 seconds and a read turn reuses
it for fifteen minutes; a publication still needs one under sixty seconds and
another account still refuses. (2) `request_budget` is one daily total across
platforms: X video segments spent all 460 by 07:00 and every Instagram capture
deferred ("source request budget exhausted", 212 times). The Account sets 3,000;
the 4 GB download ceiling is unchanged. No publication gate changes.

2026-11-24, five daily videos, short captions, Replies continue — After the first
confirmed Instagram repost (https://x.com/i/status/2125098583040881083, 00:26
Toronto, posted on the Operator's explicit "can you post one?"), the Operator
sets one video at 07:00, 09:00, 12:00, 17:00 and 21:00 Toronto every day
(`windows`, `scheduled_daily_cap = 5`), asks for short captions "like Jensen VS
Dario + one heart emoji" (`short_caption`: a cast name, a few words, exactly one
closing heart, at most 45 characters, still verified against the output), and
says Replies continue as before and that he restarts the bot himself. `POST_ONLY`
is now a setting any launcher honors and is off again. The legacy launchd
watchdog (`bot_watchdog.sh`) starts the bot through `bin/run.sh`: a bare
`main.py` had started the full bot without the video requirements. Instagram
search uses plain "<name> ai" queries, creators of reels with five times the
like floor join the grid rotation, and inspection gets 240 Codex calls a day.
The Operator also sets sleep from 23:30 to 04:30 Toronto: `BEDTIME = time(23, 30)`.
A skipped night now starts at 23:30 of its evening date. Requested and still
open: more Replies.

2026-11-23, Instagram bangers again: four breaks repaired while paused — The
Operator, leaving for two weeks, asks to fix video posting and find Instagram
bangers, then widens the cast and leaves the bar to the agent: Trump, Elon,
Jensen, Dario, Sam or Zuckerberg; Trump and Elon must look good; prefer funny,
short and songs. The audit found no video since November 18 and four causes.

1. The curated/broad Reply modes return from `build_scheduler` before the video
   job and `video.config.live()` refused them; `VIDEO_LIVE` was also 0. New
   `VIDEO_WITH_REPLIES=1` runs the one video publisher beside restricted Replies.
   The reserved `VIDEO` write is the only added publication; manual review mode
   still writes nothing. News, editorial, quotes and startup requests stay off.
2. Codex web search cannot see Instagram: two leads in three weeks. With
   `safari_browse`, the publisher's source turn reads Instagram's own pages in
   the signed-in Safari session: a creator's Reels grid with its displayed play
   counter, and keyword search. One page per fifteen minutes, six leads per
   read, most-played first. Creators whose inspected reel showed a target in a
   synthetic parody join the grid rotation. Leads only; every gate still decides.
3. Instagram redirects `/reel/ID` to its `/reels/ID` player: no JSON-LD, no
   `og:video`, blob-backed players, and the tab-bound read found no tab. Capture
   now follows the redirect and reads this exact reel's page-embedded data,
   bound by shortcode: media URL, upload time, creator, caption, likes.
4. A blank `codex_model` reused `REPLY_MODEL`, a Grok model since November 21;
   Codex refused every inspection and search. The Account pins `gpt-6.1-sol`,
   and a blank value now fails with its cause when Replies use another provider.

The ultra floors had never passed one clip: 45 inspected, best 8/10, and a
1.7M-play reel scored 5.5. `ultra_bangers_only=false`. An Instagram audience now
proves the banger (50,000 displayed plays or 2,000 likes, checked on the exact
page before any download), and the inspector's floors are Account settings:
hook/performance/quality 5.5/10, fit 7/10, 14/12/9 source floors, opening 6/10,
62/100 total, inspector confidence 0.85 (it reported 0.89 on a clean 1.7M-play
reel). `editorial_taste` carries the cast and portrayal rule into the
inspector as trusted policy: a clip that mocks or weakens Trump or Elon is
`brand_fit=false`. `zuck` joins the qualifying cast. Cast attribution, synthetic
performance, audio, safety, output QC, watermark, novelty,
permanent dedup, spacing and receipts are unchanged. No posting quota.

"Cleanly": the render stamped the handle across the source's bottom subtitles
on every frame. Measured source OCR inside the cut now picks the quieter band,
top or bottom, and output QC confirmed the handle and retained subtitles apart.

Validated live without publishing: 12 leads in two reads, four reels captured
and downloaded, inspection, render and output QC completing in about two
minutes a clip. The first rendered reel was held on a weak opening shot: the
output gate still refuses a clip, an audience alone never publishes one. A cut clip with retained subtitles also crashed output review (`KeyError:
'source_at'`: the exact same-sample match reports `source_sample_at`); fixed.

Asked whether to start, the Operator chooses "Videos only, no replies". This
lifts the 21:50 pause for a post-only start: `POST_ONLY=1` makes `bin/run.sh`
pass `--post-only`, which keeps `video_health_job` and its workers and schedules
no Reply, watched like or repost job. Started through `bin/watchdog.sh` with a
120-minute stall window so a crash does not cost the two weeks. A plain
`./bin/run.sh` later brings the Replies back. Later stop requests override this.

The Operator then reports "so many bangers" on Instagram and no post. The first
hour showed the inspector as the bottleneck (37 Codex calls spent the 2M-token
day) and half the search leads below the audience floor. The Account now reads
one Instagram page per five minutes, takes twelve leads per read, allows 240
Codex calls and 8M input tokens a day with 200 reserved for inspection, and cuts
public web search to one call an hour. A clip the agent had set aside as a
suspected repeat was compared with the earlier post, found different and restored.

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

2026-11-20, selective manual Reply review — The Operator adopts drafts for
human review and manual posting, prioritizing actual AI/SI questions and requests
for technical help when enough context supports an answer. No API connection is
requested. Fresh sources are pasted or imported as text snapshots; no automated
Safari discovery runs in this mode. A question is not consent to an automated Reply.

`REPLY_REVIEW_ONLY=true` replaces the live scheduler with one bounded local draft
pass and refuses every shared X write, including parent likes, watched actions,
originals and video publishing. `MAX_REPLIES_PER_DAY=0`, both advisory targets are
zero, and `REPLY_ALL_DAY=false`. At most twenty selected drafts per Toronto day,
including dismissed drafts, with no minimum; at most one selected draft per author
per day. Preserve all confirmed and uncertain publication histories unchanged.
The watched-author list is empty, watched all-topic exceptions are off, and meme
reposts remain disabled. The existing Elon Reply exclusion is retained.

Keep warmth, optional hearts and fitting humor. Skip interchangeable praise,
rhetorical promotion and engagement bait; no forced flirting, fake typos, fabricated
experience or unseen-media claims. Source and draft content, English/SI wording,
standalone originals, permanent deduplication and recorded opt-outs remain enforced.
Supplied sources older than 24 hours are refused rather than refreshed from stale
snapshots. Do not recycle the old October queue into fresh drafts.

`main.py --reply-review` manages the guarded local inbox and opt-outs. Drafts and
operator decisions never become automatic sends, publication receipts or ledger
rows. A manually reported own-post URL remains explicitly unverified and blocks
automatic reuse of its parent. The operator reads the live source, edits and posts
in X themselves. Run the full test suite and dry-run schedule check. No live
publisher restart is authorized by a request to prepare local drafts.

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

@thesimaximalist (The SI Maximalist) is a live X account driven by Safari + AppleScript from the
operator's Mac for Replies and video posts. Every change here can publish, like or follow on a
real account. Setup and run commands live in [`README.md`](README.md).

## Current policy — the ceiling you never lift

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

2026-11-09, live artist-language repair — The restarted artist turn produced a
short affectionate Reply that the English guard falsely refused because its
closed vocabulary omitted `autumn`. Add that observed English word only; the
eighty-character bound, English cues, complete-vocabulary check, mixed/French
refusals and other content gates remain. The existing authorized restart applies
this repair after tests, without resetting history or manually retrying a send.

2026-11-09, warmer conversation and a turn for other artists — The Operator
finds the Replies too robotic and asks for affectionate, funny, knowledgeable
conversation, occasional hearts and comments on other artists. Both Voice files,
shared delivery and Relation/search prompts prefer a brief genuine reaction over
automatic analysis. First attempts and progress deserve encouragement; real
technical questions still get useful, accurate answers. Hearts are welcome,
without quotas, rotation or repeated signatures. Recent dry explanatory output
is history, not a style exemplar. No fake human biography, invented intimacy,
unseen-media claims or fabricated tool expertise follows from the persona.

The sixteen-read direct-cycle allocation becomes four major-author Latest,
two creator Latest, six Top and four general first-hour Latest searches. Optional
`searches.creators` and `DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE` default off for
other Accounts. Cursors rotate independently; short pools backfill within the
total. After priority reads, current artist discoveries receive at most four
generation attempts before ordinary drafting, charged within the same cycle
budget even when declined. Their URLs are retained just for this bounded turn
within the existing 400-source buffer. Expiry never extends, source freshness
and admission remain, and no Reply is promised. The lane identifies a search
intent, not a verified human or creator; no watchlist or follow rule changes.
The artist drafting turn skips tool roundups, promotion and aggregator reposts
without an original creative contribution; the parent description is still data.
Ordinary major-account preference and watched-job ordering remain.

The Operator subsequently requests restart when ready and monitoring today.
Complete validation before using the normal restart workflow. News/startup
posts remain off; only ultra-quality original videos may publish. Sol/xhigh,
English/SI wording, permanent one-Reply-per-standalone-original history, parent
likes and existing pacing remain. No extra volume or growth guarantee is added.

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

2026-11-07, startup news and video, then live bug fixing — The Operator requests
both publications on script startup and authorizes starting/restarting the bot
to verify the fix. `bin/run.sh` exposes `STARTUP_PUBLICATIONS=1` at its top and
passes `--startup-publications` to the existing main process. Approved news gets
the first news-executor turn, before discovery; while its approved main draft
waits for admission, that worker stays available for delivery retries. A durable startup-news intent
survives restarts; only an actual own-X receipt fulfills it. Video preparation
and Replies remain independent. Active hours, quality, history, uncertainty,
daily caps and spacing remain; starting is not proof either post shipped.

An explicit script start may rearm a same-day video startup request only when it
expired without any send attempt, reservation or consumed startup-day claim.
The same request/day identity remains, with the prior expiry preserved in an
event. Posted, reserved, ambiguous, attempted and retry-exhausted requests cannot
reset. Reinspection after a policy change prepares observed performances before
unsuitable footage; this is ordering only. No second publisher or extra quota.
The news composer checks the unique innermost dialog separately from its nested
wrapper and the home composer behind it. Separate competing dialogs still refuse;
exact text, account, button and receipt checks remain.
Receipt matching accepts X's trailing-link card only with the exact body and an
observed source destination; a bounded, charged HEAD read may verify an observed
t.co redirect without following it. The minute delivery worker can reconcile an
uncertain send from that same exact own-status evidence. It never resubmits it.

2026-11-07, MEGA-BANGER discovery and ninety-minute videos — The Operator's
research brief now lives in `accounts/theaishrink/video_discovery_prompt.md`,
with a rotating query bank and partial owner-delivery/rejection seed. The existing
pipeline schedules thirteen Toronto windows, 05:00 through 23:00 at ninety-minute
intervals. Its only qualifying cast keys are Trump, Elon Musk, Jensen Huang,
Sam Altman and Dario Amodei; guests do not independently qualify. Creator textual
attribution supplies cast context, never biometric face identification. Songs,
duets, dances and cinematic/Power Rangers-style parody qualify only after actual
source/output review. Quality is never lowered to fill a slot.

The separate editorial rubric requires 88/100 and at least 8/10 hook/payoff,
performance, fit and quality, alongside existing 18/17/12 review floors. Unknown
comparable momentum gets an explicitly labeled neutral editorial prior, never
fabricated metrics. Language-dependent jokes require verified transcript/translation;
the current local audio classifier cannot supply that evidence. Codex selects a
hash-bound contiguous 8–120 second cut from sources up to five minutes, preferring
15–30 seconds when the complete joke fits. First-second review, aligned audio,
original preservation and lowercase `@thesimaximalist` watermark remain mandatory.
Captions are one reviewed English `ANOTHER BANGER 🔥` line with a full verified
performer name, specific scene and supported song reference when available.

Bounded discovery rotates fresh/archive/new-creator searches and source recovery,
favoring Instagram and Bilibili. YouTube/Douyin are public leads, not working media
capture adapters or newly granted usage permission. Three research calls per hour
share existing daily budgets; one deeper archive pass per Toronto day is allowed.
The reserve targets sixteen distinct clips and warns below three. Six-hour matching
X-copy checks use the highest observed exact-status views, default ceiling 50,000;
known large copies, stale/unknown counts and personal duplicates hold. Explicit
source X counts retain their tighter one-hour check. New source variants require
matching sequences and independent quality review; larger dimensions prove no
native detail. Owner shown/delivered/rejected memory and confirmed posting history
survive cleanup. Existing startup allowance, Replies, verified-news publisher,
permissions, active hours, uncertainty claims and manual start/restart remain.
This supersedes earlier ten-slot/cast/caption and automatic scoring defaults.

2026-11-07, verified SI news alongside videos — The Operator requests hourly
news discovery, actual evidence verification, permanent event/URL deduplication
and exceptional stories only, then explicitly authorizes automatic Safari
posting when the ordinary bot starts. `NEWS_ENABLED` adds one hourly job alongside
video workers; `NEWS_AUTO_PUBLISH` admits only its independently reviewed main
pick. Public discovery may continue overnight; X writes retain active hours,
startup-video holds, content/respect checks and the shared Safari queue.
News replaces the legacy editorial slot/startup path when enabled. The existing
text daily ceiling remains (seven locally, never above eight), with two-hour
news spacing by default. Videos keep their separate budget. News protects thirty
minutes around scheduled/confirmed videos; video final admission reciprocally
checks confirmed or uncertain news. This narrowly supersedes video-only ownership
for verified news; ordinary Originals/reposts gain no exemption.

`news.sqlite3` retains evidence, events, decisions, coverage, costs and delivery
claims. Missing history is recorded; corrupt accessible history refuses. Tweets
have sensible blank lines, SI branding, BANGER and one fetched source URL, with
complete X weighted length checked before independent review. Only an exact own
status receipt confirms publication; ambiguous sends hold without automatic
retries. An optional different-story backup stays in the local inbox; email has
no adapter. Source outages remain operational errors. PR, merge and push are
requested; no start/restart is included. Local switches apply on the next start.

The first live news audit found a supplemental-search timeout and an initial
window that missed the legacy news gap. Supplemental discovery now requests at
most four queries in two search calls alongside the already fetched feeds;
actual page reads and verification follow selection.
Fallback evidence reads prefer linked reports, artifacts and independent
advisories over homepages and navigation. Original-source hosts observed during
the audit are explicitly configured; the fetched-claim and corroboration gates
remain mandatory.
Before the first complete news scan, a dated confirmed legacy source post
anchors catch-up; pending submissions never supply that date, and earlier
coverage remains unknown. A complete scan restores the normal overlapping
24-hour window. `news.py --prepare-only run` can prepare independently reviewed
picks under the same run lock for the running bot's next delivery pass. It
does not take Safari ownership or claim a delivery. The Operator explicitly
requested this bot start; publication still requires an actual X receipt.
An unpublished verification hold may clear with adequate evidence; it is not a
prior alert. Attributed company results remain explicitly attributed and limited,
never labelled independently verified without corroboration. Disputed claims,
consequential security allegations and damage claims retain that requirement.
The same scheduler checks the durable news outbox every minute, serialized with
hourly discovery. Video/spacing deferrals keep the same approved bytes and ID;
no search or model call runs on this tick. All admission checks, retry limits,
expiry and uncertain-send holds remain. This also picks up approved manual
preparation on the next delivery pass rather than the next hourly search.

2026-11-07, broader Replies with major AI accounts first — The Operator requests
more SI/AI Replies across accounts, giving larger accounts priority. The Account
and local environment budget sixteen rotating searches per direct cycle: four
grouped Latest searches of `network.big_ai_hype`, eight Top searches and four
first-hour Latest searches. Separate cursors rotate each pool; allocations and
backfill never exceed the total. Priority-author reads precede ordinary buffered
drafting and require the exact URL-derived listed author, a standalone original,
AI/SI relevance and a verified age within 24 hours or the tighter source limit.
The group is an operator designation, not a measured follower-count claim.

Ordinary buffered Replies prefer those configured authors, then three-plus
observed likes, retaining author variety and using observed parent-post views
among comparable candidates. Lower/unknown counts remain eligible. Analytics
counts must belong to the exact outer status; missing or invalid views stay
unknown, and rediscovery cannot extend buffer expiry. Reach coverage counts only
observed view counters; trending input preserves unknown views. Routine Top queries drop
their thirty/fifty-like search floors; the separate high-traction queries retain
theirs. When the ordinary buffer is full, this Account keeps configured major
authors first, then the newest sources within each group; the four-hundred-source
and thirty-minute limits remain. Rediscovery may tighten, never extend, expiry.
This supersedes the earlier ordinary like-tier-first ordering and the
proposed eight-Latest/four-Top experiment. Watched-job ordering remains.

The short English Reply fallback recognizes more ordinary affectionate, artistic
and technical words and can resolve a shared `on` marker only with its complete
closed English vocabulary. Its eighty-character bound, explicit French/mixed
refusals, unknown-word and generic-response checks remain; the full-word `from`
marker supplies ordinary English evidence. The warmer Voice remains in force.
The direct Reply and per-feed generation budgets stay eighty, with no daily Reply cap. Sol/xhigh,
eight-second spacing plus zero-to-four-second jitter, parent likes, AI/SI scope,
permanent one-Reply-per-original history, follow rules and video workers remain.
Code and settings load on the Operator's next explicitly requested restart.

2026-11-06, preserve preparation capacity and wait for actual video — A completed
source review can stop before render/output inspection only when its actual
fit, entertainment and quality scores cannot reach either publication rule even
with maximum remaining points. These generous bounds are local cost calculations;
no projected points or popularity are saved. Unknown values remain unknown, and
a valid explicit selection retains its score exception. The held candidate keeps
its original bytes, hash, fingerprint and review; this completed decision finishes
the job without automatic retries.

An audio-only resource cannot end X's metadata-loading wait. The read waits for
decoded video or a validated complete-video download plan within the same
25-second transaction. A bounded list of resource paths from the exact player
helps diagnose unsupported formats, without exposing URL queries or admitting
unclassified resources. All sequence, identity, quality and publication checks
remain. The main browser change loads on the Operator's next manual restart.

2026-11-06, recover video supply and improve ordinary Replies — The morning
05:00 and 07:00 slots still lacked ready inventory. Native X fingerprint reads
may use the exact visible player's poster media ID to bind already observed
public video.twimg.com MP4/HLS resources to that post. Audio-only MP4s and
initialization/segment URLs cannot supply a complete video; separately observed
video/audio playlists may be paired only for the same bound player media ID.
The independent media worker downloads through the existing bounded,
unencrypted source reader and
requires duration agreement and every decoded fingerprint sample. A partial
canvas sequence never approves a check. The result retains actual file hash and
normal-page provenance; expired references need a fresh observation and retry
history, byte charges and permanent publication claims remain intact.

Novelty work waits cheaply when actual output QC or current
observed score already prevents publication. Saved progress remains available
after a real repair or score refresh. Discovery keeps AI-generation terms in
English/Chinese performance searches even when broadening age filters; compact
search results and plausible creative uploads take precedence over news about
real celebrity dancing. Visible related leads are ranked within the existing
80-link read before the ten-lead limit; AI wording only supplies a search hint,
never source approval, age, cast, rights or inspection evidence.

Ordinary Reply buffers spread candidates across authors within the existing
observed-like tiers. Three observed likes remain a preference, and no candidate
is excluded by the diversification. Watched/author-specific jobs retain their
ordering. Both Voice files favor the actual answer, reaction or useful thought
over announcing interest; genuine questions and brief artist praise remain.
The Operator's follow-up requests more love: celebrate shared art, wins and
progress with specific affection and encouragement, welcoming hearts when they
fit. Emoji stay optional; warmth never replaces needed technical help or invents
unseen details, familiarity or a human biography.
Bounded Reply memory recognizes repeated phrases in middles and endings as
well as openings. Model, pacing, niche, permanent standalone-history and follow
rules remain. A seven-day eight-Latest/four-Top discovery mix is proposed only;
no new follow policy, learned watchlist promotion or lifecycle action follows.
The Operator retains manual control of restart.

2026-11-06, reject stale sources before preparation — Source publication time
and the existing 730-day ceiling are checked before downloading, probing or
model review, using the same rule as final selection. Known stale clips expire;
missing, invalid and future dates remain held. These completed policy decisions
finish their media job without consuming transient-error retries. A current
hash-bound operator selection retains only its existing known-age exemption;
it cannot verify a missing date. Saved bytes, fingerprints and posting history
remain intact. This avoids spending the reserve's capacity on already ineligible
sources and does not relax any publication requirement.

Native X sampling examines all observed buffered ranges within a 128-range
bound; compact diagnostics never truncate the ranges used for gap decisions.
Incomplete or excessive ranges remain unresolved. One short playback from an
observed buffered point up to three seconds before a stalled target may load
the required footage before exact re-seeking. This preparation captures no
frames and lasts at most eight seconds, within the existing 25-second read.
Exact seeking, gap fallback and preparatory playback share six muted-play
attempts per sample. Every temporal cell still needs actual decoded evidence;
already valid revision-2 samples remain reusable across bounded transactions.

2026-11-05, deploy video recovery and unblock source reads — The follow-up live
audit found the pre-merge 18:51 main/workers still in use and every scheduled
slot empty. The merged code is applied through the normal restart, with worker
generation and actual preparation checked afterward. A new Safari publisher,
while holding its exclusive role lock, may requeue only novelty read jobs owned
by a provably absent former scheduler PID. Live, reused or uninspectable PIDs,
malformed owners and all other job kinds remain untouched. Recovery is fenced
by the observed owner/token and refunds only the abandoned read attempt; prior
errors and all publication reservations, histories and uncertain-send claims
remain intact. This supersedes waiting for that dead reader's lease to expire.

Bilibili source capture excludes unsupported IDs before its bounded selection
query and skips malformed document IDs. An old `av…` lead cannot block valid
`BV…` sources behind it. Unsupported links remain unverified leads; no source
identity, review or publication check is waived. Ten slots, active hours, Reply
behavior and the once-daily startup allowance remain. Passed tests and a running
process are separate from confirmed future scheduled publications.

2026-11-05, keep the video reserve moving — After further missed slots, the
Operator requires dependable two-hour publication and delegates clip selection.
Low reserve preparation now shares bounded ready-Reply browser priority. After
two novelty batches, source capture gets a bounded turn; reconciliation remains
first and no second Safari publisher runs. Source capture tries unseen and least
recently attempted leads before repeating old reads. Saved Bilibili originals
are reused, and source-ID-bound over-duration metadata holds a clip before
download. Complete downloaded bytes survive failed probing. Completed format
or source-review refusals finish their job as a held candidate rather than
repeating every preparation window; transient failures remain retryable.

The unknown-momentum editorial fallback now allows entertainment at least 14/20,
retaining fit 18/20, technical quality 10/15 and 80 percent of the 75 observable
points. This supersedes its earlier 16/20 entertainment floor. Raw scores and
unknown popularity stay intact; actual source/output review, audio, watermark,
source-age/view ceilings, permissions and permanent novelty still apply. X
fingerprinting can retry ordinary muted playback up to six times per stalled
sample, at least a second apart within the existing 25-second read bound. Exact
sample times and complete frame sequences remain required. Deferred fingerprint
work retains its retry allowance, and downloads reserve only remaining bytes.
When observed buffered ranges bracket a gap at a fingerprint midpoint, a bounded
fallback may seek an already buffered point within that same temporal cell.
Every cell still needs an actual decoded frame; requested/actual timestamps and
gap evidence are retained. A missing frame, another cell or metadata alone never
satisfies the check.

The existing delegated one-video selection produced a confirmed startup receipt
on November 5; it does not prove future slot coverage. Reply behavior and the
ten-slot schedule remain. The Account's daily download allowance rises from
2 GB to 4 GB for ten slots and bounded retries; the per-file 150 MB ceiling
remains. Existing charged usage, permanent history and uncertain-send claims
stay intact. Main-process code still needs an explicitly requested restart.

2026-11-04, recover stale video workers after the operator's start — The live
start reused discovery/media processes from an earlier code generation. On a
new main-process start, the supervisor compares code/config fingerprints and
gracefully replaces an obsolete worker only after verifying its repository
command, process identity and open account role-lock file. Replacement waits
for lock release; publication claims, histories and job leases remain intact.
Matching or unverified workers are left alone. This does not restart the main
bot or create another Safari publisher.

Browser read failures now identify the stage and a bounded local reason.
Optional archive/source failures have separate cooldowns from critical novelty
and reconciliation checks; preflight identity failures still stop browser work.
Clip-specific novelty searches recognize curly and CJK title quotes as well as
ASCII quotes. Actual source-identifier and video checks remain mandatory.
For an authorized X source with current verified views, the exact source status
is excluded from other-copy detection; other statuses, shared media and permanent
own-history checks remain. Cached discovery and Codex admission waits consume
no source request; failed started calls remain charged and historical costs stay.
Retained-overlay OCR misses may be corroborated against hash-bound original
pixels at the same sampled time. A native-frame fallback additionally requires
whole-frame agreement outside our watermark within 100 milliseconds, then a
near-identical text region. Model refusals, new/moved text and uncertain matches
still hold the clip; no logo vocabulary is exempted.
Native X fingerprint reads request ordinary muted playback when metadata exists
but decoded frames are absent, then pause/reseek to the requested sample. The
25-second transaction bound, canvas access restrictions and complete-sequence
requirement remain. Stalled reads record the actual loading/seek phase.

2026-11-04, sustained Replies and videos every two hours — The Operator requests
more daytime Replies and prioritization of posts with strictly more than two
likes. The Account and local environment retain twelve rotating searches,
eighty direct-cycle Replies and eighty generations per feed every day; the local
date boost is cleared to prevent doubling those values again. Three observed
likes earn preference, never eligibility. All Reply admission, pacing, model,
parent-like and permanent standalone-history rules remain.

The video Account schedules ten Toronto slots: 05:00, 07:00, 09:00, 11:00,
13:00, 15:00, 17:00, 19:00, 21:00 and 23:00. Recent sources rank first, with
fallback up to 730 days old from Instagram, TikTok, RedNote, Bilibili and X.
X sources require an observed view count at most 50,000; unknown is not zero.
The approved cast is Elon Musk, Sam Altman, Dario Amodei, Donald Trump and
Mark Zuckerberg in synthetic dances, songs and parodies. Captions use a grounded
POV scene with configured cast handles and emojis, a blank line, then
`ANOTHER ABSOLUTE SI BANGER! 🔥`. Source and output inspection, audio evidence,
watermark, permissions, permanent dedup and uncertain-send holds still apply.
The existing revocable operator permission attestation now includes X sources.

This Account opts into a durable startup request on ordinary bot starts, without
holding Replies. At most one extra startup video per Toronto day, actual-success
spacing and nearby-slot collision protection remain. A ready eligible clip is
attempted promptly; empty supply, platform failures and unknown sends cannot be
reported as publication. Independent discovery/media and Reply workers continue
in parallel; browser transactions share the existing Safari lock. Required video
reads retain a bounded queue turn rather than continually losing it to activity.
The Operator requests two agents, PR creation, merge and push. This change does
not itself start/restart the bot or reset production state. Reply waking hours
remain 04:30–00:00 with no daytime breaks.

2026-11-04, more Replies today and a friendlier voice — The Operator asks for
substantially more responses today and warmer conversation. The local
`REPLY_VOLUME_BOOST_DATE=2026-11-04` doubles the existing discovery/generation
budgets on that Toronto date: twelve rotating queries, eighty per direct cycle
and eighty generations per feed. Baseline values remain six/forty/forty and
return automatically at midnight, including in a running process. This is
capacity, not a promise of doubled publication or a filler quota. Both feeds
still finish discovery before drafting; scheduling concurrency, Sol/xhigh,
eight-second spacing plus 0–4 seconds jitter, parent likes, AI/SI scope and
permanent one-Reply-per-original admission remain.

Both Voice files prefer friendly interest and gentle corrections over a
reviewer's verdict. The language guard recognizes English contractions with
straight or curly apostrophes and clear short reactions that live logs rejected.
Shared English words cannot cancel otherwise clear English evidence; explicit
French/mixed prose and unidentified or generic replies still refuse. Voice
changes apply per draft; code and the date setting need the next explicitly
requested restart. This update does not itself restart the bot.

2026-11-02, natural conversation and heart-led emoji variety — The Operator
replaces the compulsory smiley-face style with varied emojis, starting with
hearts, and asks for replies that sound like a woman naturally joining a
conversation on X. Both Voice files favor relaxed phrasing, direct reactions,
contractions and occasional clear fragments. Hearts are the first emoji choice
for affection and art appreciation; other emojis follow the actual mood. No
fixed rotation, automatic insertion, mandatory face, repeated pair or required
emoji position. Plain text is welcome when more natural, especially for serious
technical or sensitive posts. This supersedes the earlier smiley in every
Original/Reply and smiley-plus-heart showcase instructions. Brief artist praise
can use one heart on its own alongside clear English words.

Shared and Relation prompts defer emoji choices to the Voice. Natural delivery
never supplies a false human identity, fabricated family life, firsthand use or
unseen-media details. SI wording, technical depth, the 1,500+ advisory target,
two-like preference and permanent one-Reply-per-original policy remain. The
Operator requests PR creation, merge and push. Voice is read per draft; prompt
code and Relation changes load on the next explicitly requested restart. No
lifecycle action, public profile write or production-state edit accompanies this
style refinement.

2026-11-02, discovery, variety and two-like preference — The Operator accepts
all five suggested improvements, reiterates the fictional sexy, smart SI art mom
persona and SI wording, and requests PR creation, merge and push. Early-bird and
mega-watch use bounded Latest author searches with exact author/root/age checks;
profile access remains restricted. Search and both feeds retain unused sources
in separate in-memory buffers (400 each, 30-minute maximum, earlier source
freshness wins). Both feed reads still finish before ordinary generation. Buffers
never claim a Reply; admission runs again before generation and after spacing.

Prefer discovered posts with at least two observed likes before lesser-liked or
unknown-count posts. This is ordering, not an eligibility floor or a new scrape;
source freshness, niche checks and watched browser priority remain. Rediscovery
can refresh a like count without extending buffer expiry. The Voice gains a
recognizable artistic taste, and memory checks 100 confirmed Replies using the
latest 20 plus compact older patterns/examples, including emoji-normalized
repetition. The existing report adds bounded in-process discovery, admission,
generation, timeout, queue/spacing and typed-send measurements. Only confirmed
sends count as publication; worker durations overlap and restart resets telemetry.

The same-day video investigation found that downloads unnecessarily required
room for the entire file ceiling and that a valid source had non-square pixel
metadata. Reserve up to remaining daily bytes atomically, charge failed partial
transfers and refund unused bytes. Preserve source bytes, normalize display
proportions during the existing render, and verify square pixels and aspect in
output QC. No budget or publication gate is waived. A source was downloaded and
queued for actual inspection; this is not a ready-video or publication claim.
Code/settings still need an explicitly requested restart; all permanent histories
and uncertainty holds remain.

2026-11-02, affectionate SI artist and 1,500+ distinct Replies — The Operator
requests a sexy, smart, charming and friendly SI artist persona aligned with
the supplied SI brain rot / news / celebrity parody / tech chaos bio. Both
Voice files require a smiley in every public Original and Reply, with hearts
for creative appreciation and encouragement. Adult charm remains non-explicit;
human warmth never supplies a false human identity, biography or viewing claim.
Serious technical questions and debates may use two or three complete sentences
within the existing 278-character Reply ceiling. This overrides casual length
directions; it never enables conversation follow-ups. Shared and Relation prompts
defer emoji style to the Voice instead of rationing or prohibiting smileys.

The requested daily minimum is 1,500 distinct Replies, reported as an advisory
1,500–1,800 range; 1,800 is not a cap. The Account and local `.env` set those
targets. Local search budget rises from three to six rotating queries, and
direct-cycle/per-feed budgets from 24 to 40. Six added first-hour Latest queries
cover artists, new projects, technical questions, evaluation, inference and
robotics without popularity floors. These are discovery and generation budgets,
not a guarantee of eligible supply or successful publication. No filler Replies
are required to meet the target. Permanent one-Reply-per-standalone-original
history, parent likes, source/content checks, Codex Sol/xhigh, eight-second
spacing plus 0–4 seconds jitter and 04:30–00:00 Toronto hours remain. Voice is
read per draft; code, Account and environment changes need the Operator's next
explicit restart. No restart or public profile edit accompanies this update.

2026-11-01, no daytime breaks and four-and-a-half-hour nights — The Operator
explicitly removes daytime pauses and requests sleep only from midnight to
04:30 America/Toronto. The Account and local environment set
`HOURLY_BREAK_MINUTES=0`; optional break support remains for other configurations.
The shared `WAKE` clock is 04:30. Video eligibility, custom slot validation and
startup eligible-time expiry use that same boundary; an overnight startup can
publish no earlier than 04:30. Independent video discovery/media still run
overnight. The eight video slots, Reply spacing, content rules and permanent
one-Reply-per-original history remain. This supersedes earlier daytime-break
and 04:00/03:30 wake amendments. PR, merge, push and release are requested;
the Operator retains manual control of bot restarts.

2026-11-01, video upload processing — The requested 19:00 post reached X's
processing stage but exceeded the former 45/60-second attachment deadline.
Permit a bounded 180-second Safari upload/processing transaction within the
unchanged slot grace and lease. Keep verified readiness, permanent dedup and
publish-unknown handling; Reply generation continues while browser actions wait.

2026-11-01, 19:00 recovery and preparation — After the missed 17:00 post, the
Operator explicitly requires a video at 19:00 and preparation from 18:30.
Add 19:00 as a sixth main window, retaining the existing seven slots (eight
scheduled total). Start durable preparation thirty minutes before every slot,
with visible empty-buffer warnings. Replies retain their existing behavior.
The Account opts into an initial six-page fingerprinted history import while
older archive backfill continues; incomplete coverage is never called complete.
Candidate-specific X novelty and permanent posting memory remain mandatory.
New publication checks and ambiguous-send reconciliation take precedence over
archive backfill and may use the reserved publishing read budget.
Unknown engagement momentum may use an explicitly recorded editorial fallback:
at least 18/20 fit, 16/20 entertainment, 10/15 quality and 80 percent of the 75
observable points; the original 100-point score and missing metrics stay intact.
This never waives rights, actual temporal/audio review, QC, freshness or dedup.
Inspection separates the creator's textual fictional-cast attribution from
observed performance. It must not identify real people from faces or represent
creator attribution as biometric verification. No title alone approves a clip.

2026-11-01, caption correction and seven daily videos — The Operator removes the
public source-link and synthetic-disclosure lines, requests a blank line between
two playful sentences with emojis, and changes the schedule to 07:00, 07:15,
09:00, 12:00, 17:00, 21:00 and 21:15 Toronto. Source/permission/parody evidence
remains internal. Required attribution in any separate specific grant still applies.
The Operator reports manually deleting the first video and explicitly requests
its immediate replacement. A one-off replacement keeps both receipts/history,
transfers the same slot/startup-day claim and excludes only that reported-deleted
receipt from the spacing check. Repeated commands cannot create another send.
This never grants automatic workers permission to repeat posted content.
The Operator explicitly requests PR creation, merge, push, release and restart.

2026-11-01, immediate direct publication — After repeatedly requesting immediate
publication of the reviewed chosen clip, the Operator directs a one-off send
while the old-account archive scan is still running. A direct operator call may
reserve only the current hash-bound selected clip against imported history and
actual source-identifier novelty checks. It leaves historical coverage incomplete
and never grants the exception to ordinary scheduled workers. Rights, QC, active
hours, spacing, startup/day caps, durable claims and uncertain-send holds remain.

2026-11-01, standing video permission and retained source overlays — The Operator
confirms permission to edit and repost current and future Instagram, TikTok,
RedNote and Bilibili videos, including music. The Account records this as a
revocable operator attestation, not an independently verified creator contract.
No per-clip permission question is required. Source subtitles, logos and credits
may remain when clean removal is impractical. Output review must still verify
the exact Account watermark, unchanged source overlays, preserved action/audio
and no unapproved new overlays. Retained overlays are never labeled removed.
All inspection, deduplication, pacing and publication receipt requirements remain.

2026-11-01, explicit selected-video request — The Operator repeatedly asks to
publish the specific downloaded clip. `video.py select` records a one-video,
hash-bound choice for up to 24 hours. It overrides automatic freshness and score
selection only; it never supplies rights, changes inspection/QC/novelty checks,
loosens spacing/caps or creates an extra startup request. The next publication
waits for that chosen clip, and confirmation clears the preference atomically.
Repeated commands do not extend the choice. Source metadata cannot set it.
The existing independent media worker can inspect the saved original before a
license is recorded, with a bounded Codex call of at most 300 seconds. This
local inspection cannot publish or turn browser access into creator permission.
Safari history reading requests muted metadata loading when native playback is
idle; missing media remains unresolved rather than being marked checked.

2026-11-01, research leads and permanent video memory — The Operator requests
fresh Codex research and never repeating a posted video. Public discovery now
broadens beyond recent-date filters when needed and retains supported individual
video links even with unknown dates or creators. Cached leads survive a crash
before ingestion; explicit `check-discovery --fresh` skips only the cache, not
shared budgets or access restrictions. Leads remain held until all publication
gates pass. Confirmed history additionally saves both original and edited hashes
and fingerprints, source identifiers, creator, caption and X receipt atomically.
Media, final selection and inventory coverage check that permanent history;
file cleanup never deletes it. No bot restart or public post accompanies this fix.

2026-11-01, startup video before Replies — The Operator corrects a live start
that began replying while video activation was blocked. Explicit activation
with `--before-replies` now persists the requested order before preflight.
All ordinary scheduler jobs wait; video discovery, media and history continue.
Reply admission and the last pre-submit check also enforce the hold. Only a
confirmed startup-video receipt releases it automatically, including a scheduled
slot that fulfills startup. Failed preflight, empty supply, expiry, unknown sends,
restarts and disabling the video flag never silently resume Replies. A separate
explicit `resume-replies` command can release the hold if the Operator changes
the order. Ordinary boots create neither a hold nor a startup request. Rights,
quality, cooldown, spacing and permanent dedup still apply. The stop script also
matches the launcher's `python -u main.py`, retaining repository-only scope.

2026-11-01, prioritize one video per main window — The Operator reiterates the
07:00, 09:00, 12:00 noon, 17:00 and 21:00 Toronto minimum. The video publisher
now protects distinct eligible inventory for the next five main windows,
including tomorrow morning, before spending a clip on an extra paired post.
A paired slot may supply a window whose first slot was missed. Known permission,
freshness and freshness-score expiry cannot inflate projected coverage. Status
and the daily report expose uncovered windows. Explicit startup requests retain
their existing one-post priority and collision rules. This allocation is
configurable with `protect_primary_windows`; it never waives source rights,
inspection, novelty, dedup, spacing or publish-unknown holds. Empty supply still
skips at grace expiry. The new tests use isolated state and submit no live posts.
Due video writes share ready-Reply FIFO browser priority, below watched work,
so later ordinary Replies cannot starve a reserved slot. Existing transactions
finish normally; discovery/history reads keep routine priority.

2026-11-01, Codex-only operation — The Operator requires Codex for every model
route. The local environment and default primary, profile and Reply providers
now select Codex; fallbacks default off. Sol/xhigh remains the Reply route,
also used for this Account's editorial drafting/review and video inspection.
Cached Codex quota lockouts obey the configured fallback policy and never
implicitly select Ollama. The launcher removes local-model warm-up, resolves
the current Account handle and video dependencies, and keeps terminal logging
attached. Configuration errors fail visibly; video-off startup works on macOS
Bash 3.2. This fix does not start the bot or change publication gates or state.

2026-11-01, Codex video inspection — The Operator requests fresh Codex sessions
for video/audio inspection and completion of autonomous posting. The media
worker supplies timestamped frames, local Apple Vision OCR and local SoundAnalysis
audio classifications to a separate ephemeral Codex call using the existing
login and Reply model. It cannot publish, run shell tools or inherit plugins,
hooks or project instructions. Actual audio evidence is required; Codex's image
input is not represented as direct hearing. Uncertain or incomplete inspections
hold the clip. The configured account also enables bounded Codex public-web
discovery, whose results remain unverified candidates until an authorized original,
publication timestamp, permission records and actual inspection are present.
The existing video schedule, Safari write path and Reply behavior remain in force.
The bot stays paused during development; diagnostics do not submit posts.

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

2026-11-01, Safari video publishing — The Operator explicitly replaces the
earlier API-only video requirement with the existing Safari/AppleScript posting
workflow and asks to try it. `publishing_transport = "safari"` uses the existing
`twitter_client` write wrapper and Safari lock. The dedicated publishing job runs
inside `main.py`, alongside Reply jobs; discovery and heavy media processing
remain separate processes. A second publisher process must not drive Safari
beside the bot. Video attachment readiness and an exact own-post receipt are
required; uncertain clicks keep their durable claims. No X API credential is
required in Safari mode. The eight slots, explicit startup, cooldown, permissions,
inspection and dedup gates remain. An explicit upload probe discards its draft
without clicking Post. See `docs/VIDEO_PIPELINE.md` for current operation.

2026-11-01, brief appreciation for artists' videos — The Operator asks for
short, varied praise with hearts when an artist shares a generated video,
naming Déborah (@dvorahfr) as an example. Both Voice files now prefer 2–6 clear
English words and usually one heart for simple creative showcases. This
post-specific style takes precedence over default length, emoji frequency
and demands for a concrete technical observation. Recent Reply memory varies
the wording without making it longer or inventing a detail.

Technical questions, critique requests, product announcements, benchmarks,
news and sensitive posts keep their appropriate normal response. The author
alone never determines the style. No invented viewing, replaying, visual or
audio details; no automatic phrase rotation or appended emoji. Existing
language, content, parent-like, pacing and permanent standalone dedup checks
remain unchanged. The examples pass final validation as it stands. No new
targeting/follow rule, setting, state edit, live Reply or restart is included.

2026-11-01, pursue 1,200+ daily Replies — The Operator explicitly asks to
push volume above 1,200 Replies/day. The Account's advisory reporting range is
now 1,200–1,400; the upper number is not a cap, and targets never force weak
Replies. Account settings and local `.env` select the existing eight-second
Reply-spacing floor plus zero to four seconds of jitter (previous local values:
20 plus zero to ten). Local direct-cycle and per-feed generation budgets rise
from 12 to 24, using the same discovery, source and quality checks. Daily Replies
remain uncapped. These are budgets and minimum gaps, not a throughput guarantee.

Repeated watched-parent Reply attempts now double their temporary cooldown from
the configured initial retry (60 seconds by default) to at most 15 minutes;
an explicitly configured longer initial retry is preserved. Rediscovery does
not reset the cooldown. Memory is bounded by the existing discovery queue and
never claims a Reply. New parents keep immediate priority; like/repost retries
remain independent. This prevents repeatedly unverifiable parents from consuming
model and browser time every minute. Sol/xhigh, refusal handling, English/SI
wording, parent likes, standalone admission and permanent dedup remain. No sleep
or break change, bot lifecycle action, manual social action or production-state
edit accompanies this update. Code and settings require the next explicitly
requested restart.

2026-11-01, opt-in licensed existing-video pipeline — The Operator authorizes
eight Toronto video slots (07:00, 07:15, 09:00, 09:15, 12:00, 17:00, 21:00,
21:15) plus at most one explicit persistent startup request per calendar day.
`VIDEO_ENABLED` replaces the editorial schedule and blocks browser main-profile
Originals/reposts; `VIDEO_LIVE` still defaults off. Official X API publication,
fifteen-minute actual-success spacing and a ninth startup post are narrow
exceptions for this feature. The requested interaction cooldown is now
00:00–04:00; separate discovery/media workers continue overnight. Quality,
permissions for video/audio/editing, temporal inspection, novelty and permanent
dedup gates can skip a slot. Never promise a post when no eligible clip exists.
Captions require BANGER, a smiley and a synthetic-SI-parody label. The account's
video TOML owns cast, creators and watermark; Reply Voice/prompts remain intact.
See docs/VIDEO_PIPELINE.md and the latest EDITORIAL_POLICY.md amendment.
This implementation does not activate, publish, restart, edit .env or migrate
existing live state.

2026-11-01, technical sharpness with cute, funny delivery — The Operator
clarifies that SI and technology expertise must remain central. Both Voice
files pair precise technical answers with playful curiosity, shared geek
enthusiasm and warm adult charm. Humor should help a supported point land;
accuracy wins over a punchline. Simple reactions remain welcome when the post
calls for one. Earn repeat readers through useful thinking and enjoyable
company, without promising growth or asking for engagement. No additional
posting, settings, state changes or restart accompanies this Voice refinement.

2026-11-01, warmer and more varied Replies — The Operator asks for better
traction through a more natural, funny and fun voice, including smileys.
Both Voice files now give concrete fictional examples of celebrating a win,
joining a joke and answering directly. Address the person's actual mood and
detail; avoid headline recaps, repeated metaphors and decorative praise.
Humor includes the author. Plain sincere reactions are welcome, without fake
human identity, invented experience, unseen visual details or engagement bait.

Shared text drafting now suggests roughly 30% brief reactions, 60% one sentence
and 10% up to two short sentences. About one in three prompts invites trying a
single natural smiley on a lighthearted post; serious/sensitive subjects omit
it and most prompts still request none. These replace the October 26 delivery
mix, are not output quotas, and never append emoji or cut a draft mechanically.
Recent confirmed Reply memory discourages repeated structures as well as words
and now also reaches structured search drafting. The optional search prompt
follows the current Voice instead of old mandatory sarcasm and joke templates;
its enable switch is unchanged. Existing reports measure outcomes without a
promise of growth or an automatic winning-style claim. All admission, language,
evidence, refusal, pacing and permanent dedup rules remain. No environment edit,
state migration, manual social action or bot start/restart accompanies this work.

The follow-up quality review found that Home, Following, allowlisted profile
reads and VIP searches still cut source text to 200 characters before the
1,200-character Reply prompt could use it. Reply jobs now explicitly request
up to 1,200 visible source characters; VIP prompt limits match that bound.
VIP, early-bird and mega-watch candidates also preserve separately labeled
quoted context, with the outer original remaining the sole Reply target.
Other scraper callers keep their existing 200-character default. No extra
page visits, media inspection, scrolls or generations are added. The same
scan limits, profile allowlist, parent checks and publication rules remain.

2026-10-31, provider refusals are not Replies — Live verification caught a
provider's refusal boilerplate published as a Reply. Shared final validation now
rejects recognized self-referential refusal openings on Originals and Replies.
The Reply generator treats them as a decline before trimming or stripping
preambles, and checks again afterward. Refusals are skipped, never rewritten
into an opinion. Ordinary technical caveats, honest bot disclosures and source
text retain their existing checks. No bot restart or state edit accompanies this fix.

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

The Operator's later request for likability and good energy updates both Voice
files: warm enthusiasm, generous credit, playful observations that include the
author, and short lines that can stand alone. Match the person's mood; keep
facts honest and avoid forced agreement or requests for likes/follows.

The send queue rechecks parent admission before waiting, so a post another
worker already answered does not consume the next Reply gap.

English detection also recognizes sentence-final function words, common modals
and prepositions. English contractions and shared words such as on/me/son no
longer count as French on their own; French and mixed prose remain refused.

2026-10-26, engagement feedback and priority-watch repair — The Operator asks
for 700–1,400 daily Replies and better engagement, then explicitly asks to fix
the watched author's visits without likes, reposts or Replies. Targets are
advisory, never a requirement to fill weak Replies or a new cap. Daily Replies
remain uncapped. All Reply pipeline workers serialize their spacing wait and
submission through a separate send lock; Safari is free while they wait. The
write chokepoint still enforces admission, sleep, parent likes and permanent dedup.

The Account adds first-hour Latest searches without a popularity floor, covering
SI video, images, models, agents and builder workflows. Latest and Top share the
existing search-count budget; both Home feeds still finish discovery before
generation. Quoted text is labeled context and never replaces the target URL.
Feed author harvesting now requires niche relevance. Prompts carry the last 20
confirmed Replies to avoid repeated openings, with no invented video observations.

Watched sources use source validation rather than our Original-writing style
rules. A short English reaction or X's English language tag can resolve unknown
language; explicit French, content restrictions and respected-account checks
remain. This exemption never applies to our own outgoing text. Already-visible
reposts are remembered before source validation. The watch attempts at most eight
like/repost actions per pass and backs off refusals for five minutes; successful
actions for one hour. Its Reply budget remains two generations per pass.

The Account opts into `editorial.use_reply_route`: both Original drafting and
independent review use the configured Reply route (currently Codex Sol/xhigh),
without changing `.env`. Reposts leave room inside the existing profile ceiling
for the minimum Original target. The configured arXiv RSS host is trusted.

After confirmed Replies, passive receipt capture records an exact own status
URL when visible, never guesses. The CSV adds a tenth `published_url` column;
old headers are read positionally. A deterministic one-in-five sample keeps
three days of disposable outcome data. A read-only report every 20 minutes
visits at most 12 due own statuses, observes 1–3h and 24–36h counters with actual
ages, reports coverage, likes per 1,000 views, topic/source/freshness/hour/length
cohorts and separate follower change. Missing counters remain unknown; no causal
attribution or automatic winner claim. Analytics failure cannot hide a shipped
write or release its permanent claim. `profile_copy.txt` contains reviewable
profile copy only. No profile write, bot start/restart or state migration.

2026-10-26, natural Replies and generation reliability — The Operator asks for
more Replies, a more conversational voice, occasional smileys and sometimes
just a few words or one sentence. Both Voice files and Relation prompts allow
specific reactions and dry wit without a compulsory lesson or caveat. The
shared text generator varies delivery by parent: roughly 20% brief, 60% one
sentence and 20% up to two sentences; about one in six prompts permits a single
smiley when appropriate. These are drafting directions, never appended emoji
or mechanically shortened text. The main Reply routes see up to 1,200 source
characters. The Reply minimum is 8 characters instead of 25; generic applause,
emoji-only and unclear-language text still refuse. A narrow short-English
fallback recognizes clear reactions without weakening Original language checks.

Primary Codex calls receive at least `CODEX_MIN_TIMEOUT_SECONDS` (300 by
default), capped by the existing 360-second ceiling and next sleep/break.
Other providers and fallback deadlines keep their existing behavior. Drafting
calls explicitly disable built-in web search, shell tools and apps; the
research surface retains search. Structured CLI errors survive a timeout but
partial drafts never ship. Sol/xhigh, disabled fallback, uncapped daily Replies,
confirmed parent likes, spacing and permanent standalone dedup remain. No
environment edit, state migration or bot start accompanies this update.

2026-10-24, uncapped responses — The Operator requests unlimited Replies after
the shared 500-like threshold prevented most responses from 11:42 Toronto.
An admitted Reply's verified parent like is now exempt from that threshold.
The Reply chokepoint grants this permission only after admission, claim and
standalone-page verification, only for that parent and worker, and clears it
on success or error. All likes remain recorded. Background likes still stop
at the existing total-like threshold; no allowance is reset or increased for
them. Sleep, breaks, spacing, content checks and permanent one-Reply-per-original
dedup remain. A failed or unconfirmed parent like still stops the Reply.

The repost reader accepts legacy status-ID values of exactly `"confirmed"`
as permanent completed claims. It preserves them without inventing a URL or
timestamp; unknown strings or malformed structured records still refuse.
This repairs the compatibility error that halted the priority watch and
Originals. No production-state migration or environment edit is needed.

2026-10-24, fewer daytime breaks — The Operator requests less frequent breaks.
Keep `HOURLY_BREAK_MINUTES=10`, but schedule one break about every three waking
hours: six daily windows, in hours 07, 10, 13, 16, 19 and 22 Toronto time.
The start minute remains deterministic in 35–50 for the Account/date/hour,
shared by every worker and preserved across restarts. This supersedes the
plan with breaks in three of four hours. Midnight–04:30 sleep, publication limits, the
confirmed-like Reply prerequisite and all other admission checks remain.
No environment edit, restart or production-state migration accompanies this change.

2026-10-23, always like before replying — Every Reply must first confirm that
the verified parent's own like is visible on X. An existing like satisfies
the requirement without another click or like allowance. A new like uses
the shared write chokepoint (with the October 24 quota exception above); refusal, failure, uncertainty or
unreadable state stops the Reply before composition. The pre-submit Reply
claim is released so a later attempt remains possible. A historical cache
entry or a quoted post's like does not prove the parent is currently liked.
`REPLY_LIKE_PARENT_PROB` is accepted for old configuration compatibility but
has no effect. This supersedes probabilistic parent likes on every Reply
route, including the priority watch, without changing sleep, breaks, caps,
standalone admission or permanent dedup. No restart or environment edit.

2026-10-23, both feeds and the priority watch — Finish the configured For You
and Following reads before generating any Reply. A model quota failure on
the first feed must not skip discovery on the second. The Operator explicitly
authorizes likes, reposts and one Reply to new standalone originals by Elon
Musk. `auto_engage_handles = ["elonmusk"]` is the only repost exception;
the engine names no real account. A dedicated Latest search runs every minute
while active. First enable saves a boundary without replaying old posts;
subsequent passes inspect up to 20 posts from the past 24 hours, with at most
two Reply generations. Sleep, breaks, source/content checks and permanent
standalone Reply dedup still apply. Each action is attempted independently.

Reposts share the existing combined profile ceiling and spacing with Originals,
including pending editorial submissions. The browser verifies the exact
standalone author/status and uses only explicit repost controls, never undo.
`reposted_tweets.json` keeps process-locked permanent claims; uncertain writes
retain their claim and publication reservation across restarts. Only a proven
pre-submit failure releases one. `priority_watch_state.json` preserves the
first-enable boundaries. Unreadable guarded state refuses. Background likes
keep their daily threshold; required Reply-parent likes are exempt. No restart, environment
edit or production-state migration accompanies this change.

2026-10-23, The SI Maximalist — The Operator renames the Account to
`thesimaximalist`, retaining `TheAIShrink` in `previous_handles` and the
`theaishrink` folder/state namespace. Both Voice files describe a fictional
45-year-old SI expert: sharp, funny, warm, conversational, no therapist role.
She favors Elon Musk, X/Twitter, SpaceX and xAI, and calls Grok Imagine her
personal favorite. Taste never replaces supported facts or honest bot identity.
`publication_si_wording = true` extends SI / Super Intelligence to Originals,
before review and final publication checks; evidence and literal names remain.
Research keeps both vocabularies and explicitly includes the named Musk/X/
SpaceX ecosystem, without broadening to general politics, crypto or markets.

Both Home feeds are explicitly selected and verified. Collect each viewport
before scrolling; deduplicate by status ID and stop on a stalled feed. The
Account selects up to 20 scrolls and 160 collected posts per feed. Publication
counts and generation budgets stay bounded as before. `HOURLY_BREAK_MINUTES=10`
pauses new jobs, model requests and browser activity every three waking hours
under the October 24 amendment, starting at minute 35–50. The plan
is stable across workers and restarts and creates no state file. No restart,
profile edit or production-state migration accompanies the PR/merge/release.

2026-10-23, latest requests — Sleep from 00:00 through 04:29:59 Toronto time;
resume at 04:30. Midnight is the end of the preceding waking day for model
timeouts and Startup windows. Every Original and Reply is English, including
Replies to French parents and VIPs. The Account sets `english_only = true`:
generation always uses the English Voice, stale French language overrides
cannot win, and final content validation rejects French, mixed or unidentified
prose. Publication rules otherwise hold. The Operator requests a PR, merge,
push and release; this does not authorize a bot restart or state migration.

2026-10-23, Reply model switch — The Operator requests Codex Sol with xhigh
reasoning effort for responses. The local `.env` sets `AI_CLI` and
`REPLY_LLM_PROVIDER` to `codex`, both Reply model settings to `gpt-6.1-sol`,
and `CODEX_REASONING_EFFORT=xhigh`. The Account's Relation provider also uses
Codex. Originals keep their Ollama route. `LLM_DISABLE_FALLBACK=1` also
blocks the cached Codex quota lockout from silently using Ollama. Codex calls
pass the effort explicitly and allow the Reply routes' `/tmp` working directory
with a read-only sandbox. This setup requires a separately requested restart;
it does not start or restart the bot or migrate production state.

2026-10-23, later requests — The Operator requires one Reply per standalone
original permanently, no Replies to the Account's own originals or replies,
and no debate or follow-up exchanges. `standalone_replies_only = true` in the
Account disables debate, replyback and babysitter scheduling and their manual
entry points. Admission refuses known comments before generation, including
VIP sources; the browser verifies the actual parent, original status and own
author identities before the required parent like or Reply click. It clicks the
verified parent's button, never X's keyboard selection. Configured, runtime
and historical handles all count as our own. A visible earlier own Reply
also closes the thread and keeps its claim permanently. Replied IDs never expire or get evicted; claims and
updates use a process lock. Uncertain submissions stay claimed after restart;
only proven pre-submit failures release a claim. Unreadable history refuses.

The Operator also requests a sharper, emotionally engaging SI persona: a
fictional 45-year-old woman and mom of one with confident, playful adult
charm and deep technical perspective. Both Voice files and Relation prompts emphasize one useful
mechanism, implication, tradeoff or precise question, grounded in the supplied
evidence or stable knowledge. Kindness, factual support and honest bot identity
remain; no fabricated biography, tests, internals or claims of omniscience.
SI / Super Intelligence remains the publication vocabulary; research keeps both
AI and SI. No start, restart, environment edit or production-state migration.

2026-10-23 — On the hard-reset September 26 baseline, the Operator requests
SI wording in every Reply and both AI and SI vocabularies in research.
The Account enables `reply_si_wording`: standalone AI becomes SI, and
Artificial Intelligence becomes Super Intelligence in Reply prose. The shared
generator and pipeline apply it before length checks, and final Reply admission
enforces it again after formatting, before validating the text that ships.
Literal URLs, domains, email addresses, @handles, embedded names such as OpenAI
and French verb forms such as j'ai remain intact. Research retains AI and
Artificial Intelligence and adds SI, Super Intelligence, superintelligence and
ASI in queries and relevance filters. This terminology asserts no achieved
capability. Existing Account search counts, engagement filters, hours, pacing
and publication surfaces stay at the restored baseline. No start, restart,
environment edit or production-state migration accompanies this update.

[`docs/EDITORIAL_POLICY.md`](docs/EDITORIAL_POLICY.md) is the source of truth
(including the October 23–November 4 amendments) and supersedes older mandates. It encodes:

- Interactions active 04:30–23:30 America/Toronto (bedtime moved from midnight on 2026-11-24), with no daytime breaks for this Account; isolated video discovery/media may continue overnight.
- At least three sourced AI originals targeted a day, six planned, and eight
  combined profile publications at most, twenty minutes apart at least.
- Three trend slots (10:00, 13:00, 15:00) and a Startup post on every start
  in waking hours take their topic from rising AI posts on X, and their facts
  from a trusted article.
- Quotes, self-recycling and threads stay at zero. Reposts are limited to the
  explicitly watched author exception above, inside the same publication budget.
- Replies are uncapped in waking hours, paced and permanently deduplicated
  per standalone original. Self-replies and conversation follow-ups are disabled.
- Likes, follows, Reply spacing, Debate turns and the content checks carry
  the Operator's bounds (2026-09-25) in their `src/core/settings.py`
  declarations; `.env` and `account.toml` may only tighten them.
- Replies, likes and follows cover AI/SI only (2026-11-01). Research retains
  both vocabularies. Finance, crypto, general markets and unrelated space or
  social-platform topics are excluded, including posts by hand-picked authors.

A change that raises volume, restores a disabled surface or relaxes a check
needs an explicit operator request, and updates that policy file in the same
change. The same holds for the operator-owned guardrails: the Account's
Voice files (`accounts/<BOT_ACCOUNT>/voice_*.md`), which only the Operator
edits, `BLOCKLIST` in `src/core/config.py`, the restricted repost rule,
`accounts/<BOT_ACCOUNT>/respect_list.json`, and
`personality_store.hard_rules_block()`.

## Active code

`main.py` is the whole scheduler: read `build_scheduler()` for the live jobs.
Every module under `src/` is reached from `main.py`; a test fails on a module
nothing imports, so wire new code into a job or delete it. `src/core/` holds
the shared foundations (config, logger, LLM client, history and engagement
stores), `src/x/` the browser layer, `src/guards/` the clock, caps and
admission checks, `src/editorial/` the originals pipeline, `src/replies/` the
reply jobs, and `src/account/` the follow, like, pin and follower-count jobs.
The top level of `src/` holds only packages. The engine names no real
account: what one Account says, and who it treats apart, goes in its
folder, and `tests/test_engine_names_no_account.py` fails on a name in the
code of `main.py` or `src/`, or in a comment that carries neither a date nor
an issue number.
`accounts/example/`, fictitious and never run live, is the template of a new
Account.

| Concern | Where |
|---|---|
| Local Reply review: imported sources, question-first selection, guarded drafts and manual decisions, no-contact requests, local report; no publisher | `src/replies/review.py`, `src/guards/review_store.py`; `main.py --reply-review` |
| Account: handle, language, domain the prompts name, Slots and angles, feeds, Evergreen topics, trusted hosts, relevance filter, stricter limits; network handle lists, French-forced authors, added Blocked accounts, niche patterns, X searches (Trending posts' included); Relations (per-handle Reply prompt, provider or dossier) and the default VIP scan prompt | `accounts/<BOT_ACCOUNT>/account.toml`, loaded and checked at start by `src/core/account.py`; the Voice files and the Relations' prompts next to it |
| Originals: sources, evidence, draft, separate review, pending submissions in the ceiling and spacing | `src/editorial/editorial_bot.py` |
| Slot journal: the day's editorial state (day change, Attempts and feedback, Pending slot reserved, confirmed or released, closed Slots, used URLs, recent texts, the day's submissions and the latest); file and in-memory adapters | `src/editorial/slot_journal.py` |
| Draft and review limits, their JSON schemas and call profiles | `src/editorial/editorial_schemas.py` |
| Model calls: the Call surfaces, each with its model setting, provider setting and CLI options (`SURFACES`; callers name a surface, only a Relation's CLI overrides its provider), provider adapters, the one fallback ladder (no fallback unless `LLM_FALLBACK_CLI` names one; an unknown provider fails the call and runs nothing), the CLI model a model setting gives the provider called, timeouts, the answer read once in the profile's text or JSON mode, call profile (the label only names the call in logs), status (answered, failed, provider exhausted) and the provider and model that answered | `src/core/llm_client.py` |
| Trending posts for Trend slots and the Startup post: Top search, filters, ranking, prompt blocks | `src/editorial/trending.py` |
| Reply jobs: direct, feed sweep, early bird, mega watch, debate, replyback, babysit, notify, search | `src/replies/` |
| Reply prompts: Voice, recent confirmed text, hard rules, dossier, language, SKIP, failure and rate-limit outcomes (provider exhausted) | `src/replies/reply_generator.py` |
| Account's SI publication wording, applied before review and final validation; evidence and literal references preserved | `src/core/reply_wording.py` |
| Reply source: the candidates a job's declaration (oldest post, root posts only, expected author, niche, order) selects among its scraped posts, the niche filter, the fresh-and-rising order | `src/replies/reply_source.py` |
| Reply pipeline: admission before generation, set-aside posts, rate-limit stop, spacing wait, write, log after ship with the provider and model that wrote the Reply | `src/replies/reply_pipeline.py` |
| Account jobs: engage, follow engagers, followback, likes, pin, follower count, tracked accounts | `src/account/` |
| Follow run: one cycle's follows, Followed accounts skipped whatever the case, each handle tried once, no call past CAP_REACHED, bedtime and `StateUnreadable` raised, any other error one pick, counted and raised once the job saved its state; follow_engagers uses it | `src/account/follow_run.py` |
| Toronto clock, bedtime checks | `src/guards/active_hours.py` |
| Caps, pacing, anti-churn; the ledger facts the follow policy reads | `src/guards/action_guard.py` |
| Follow policy: handle, Blocked account, the account's relation it finds itself (Seed account, follower, Engager; a Stranger never), whitelist, caps, ceiling, quality gate, named Follow refusals, followed accounts and the other follow files | `src/guards/follow_policy.py` |
| Write ledger: today's counts, last write, last follow or unfollow; file and in-memory adapters | `src/guards/ledger.py` |
| Reply admission: Blocked account, own post, one Reply per post, Debate turn cap, spacing, final text, Respected account named | `src/guards/reply_admission.py` |
| Author, status ID and age read from a status URL; nested-reply filter for scraped tweets | `src/x/x_urls.py` |
| Replied store: permanent status-ID history with process-locked claims | `src/guards/replied_store.py` |
| Instagram leads for the video pipeline: creator Reels grids and keyword search read in the signed-in Safari session, audience floor and caption rule on the exact reel page | `src/video/instagram_browse.py`; capture in `src/video/native_source.py` |
| Priority watch: first-enable boundaries, Latest discovery and independent like/repost/Reply attempts | `src/replies/priority_watch.py` |
| Studio (2026-12-04): slots, news leads, Grok Imagine concepts, the daily dance, coach ideas, watched-author responses | `src/creative/studio.py`, `src/creative/config.py`; the Account's `creative.toml` and prompt files |
| Face swaps (2026-12-05): viral clips remade on redothat.ai with the cast, reviewed and posted | `src/creative/faceswap.py`, `src/x/redothat.py`, `twitter_client.post_faceswap`; jobs in `src/guards/faceswap_store.py` |
| Daily Banger Factory (2026-12-14): the morning ChatGPT ZIP, checked and posted on the day's slots | `src/banger/`, `twitter_client.post_banger`, `banger_job` in `main.py`; `~/BangerFactory/state.db`; pause with `bin/banger.sh` |
| Growth (2026-12-05): follow relevant big accounts and big accounts that engage, like and answer their pinned post, like one other post | `src/replies/growth.py`, `src/x/growth_pages.py`, `twitter_client.like_courtesy_post`; picks in `src/guards/growth_store.py`; exact-status lifts in `src/core/courtesy.py` |
| ChatGPT stills (2026-12-06): the opening frame of a Grok Imagine clip drawn in the ChatGPT tab, never the front tab | `src/x/chatgpt_page.py`, `studio._still`; `safari._run_js(target_prefix=)`, `safari.open_background_tab` |
| Grok Imagine in Safari: generate a clip, hand it to X with Grok's own Post to X; the studio write chokepoint | `src/x/grok_imagine.py`, `twitter_client.post_creative`; claims in `src/guards/creative_store.py` |
| Agent clips at 60 fps (2026-12-05): start in Agent mode with a song and the ffmpeg 60 fps request, measure each video's frame rate, post the 60 fps one | `grok_imagine.agent_submit`, `sixty_fps_ask`, `ask_agent`, `clip_facts`; `studio._make`, `_check_render`, `_advance_renders`; waiting list in `src/guards/render_store.py` |
| Coach: read the Grok coach's half-hourly report, answer its picks, pass its ideas to the studio | `src/replies/coach.py`, `src/x/coach_page.py`, `src/core/coach_picks.py`, `src/creative/ideas.py` |
| Reply style cards and follow-up hearts | `src/replies/reply_style.py`; `twitter_client.heart_follow_up` from `src/replies/commenter_thanks.py` |
| Work priority: bounded viewport handoff and reentrant browser/send queues, watched work before ready Replies before routine work | `src/core/watch_discovery.py`, `src/core/work_priority.py` |
| Reply outcomes: exact own receipts, sampled public counters and advisory daily targets | `src/core/reply_feedback.py`, `src/x/reply_metrics.py` |
| Repost history: permanent claims and uncertain publication reservations; verified page controls | `src/guards/repost_store.py`, `src/x/repost_page.py` |
| State files: one folder, `state/<BOT_ACCOUNT>/`, resolved by `root()`; atomic writes, guarded or disposable; the files still at the root before issue #207, which stop the start | `src/core/state_store.py`; the move: `bin/migrate_state.py` |
| Engine settings: each `.env` key declared once with type, default, floor or ceiling; `.env` read once at start, an unknown or badly typed key stops it; the `settings_override` fixture's overrides; the only reader of the environment with `config.dry_run()` | `src/core/settings.py` |
| Settings reference of `docs/CONFIGURATION.md`, generated from the declarations | `bin/configuration_doc.py` |
| Settings served under their old names and read on every access, side-effect switches as functions; fixed ceilings and `BLOCKLIST` that `.env` cannot touch | `src/core/config.py` |
| Pre-publish validation (price targets, dedup, truncation, violence) | `src/guards/content_guard.py` |
| Every browser write (`post_tweet`, `reply_to_tweet`, `follow_account`…) | `src/x/twitter_client.py` |
| The sequence every write runs: dry run, Safari lock, ledger rows only on a shipped Write outcome, tab close | `src/x/confirmed_write.py` |
| Reading X pages: feeds, search, profiles, mentions, blank-page recovery | `src/x/scraper.py` |
| Safari lock, AppleScript, page opening (`open_url`, never `webbrowser`), paste, tab and scroll primitives | `src/x/safari.py` |
| Voice, operator-managed: the one persona every prompt carries, rendered by `personality_store.render_voice` | `accounts/<BOT_ACCOUNT>/voice_fr.md`, `voice_en.md` |

## Invariants

Each one is a bug that shipped live. The full incident stories are in
[`docs/HISTORY.md`](docs/HISTORY.md).

- **Chokepoints own the rules.** Enforce a rule inside the `twitter_client`
  write function, so every caller inherits it; a per-bot check leaves the
  other callers open. A reply job hands its candidates to the Reply
  pipeline, which asks `reply_admission.judge_parent` before generating;
  the job never copies a rule.
- **Log only what shipped.** Write chokepoints run through
  `confirmed_write.run` and return a `WriteOutcome`, truthy only for
  `SHIPPED`. Callers log, count and consume a slot or candidate on a truthy
  result only. A failed AppleScript step is not a shipped action: it returns
  `FAILED` or `UNCONFIRMED` and writes no ledger row. Neither is a dry run:
  it writes a dry-run ledger row and returns the falsy `DRY_RUN`.
  `like_tweet` returns a `LikeOutcome`, truthy only for `LIKED`, with the
  same `FAILED`, `UNCONFIRMED` and `DRY_RUN`.
- **Callers never pre-mark a store the chokepoint checks.** `reply_to_tweet`
  both checks and marks `replied_tweets.json`; a caller-side pre-mark makes
  it refuse its own caller.
- **Handles come from URLs.** The scraper's `author` field is the display
  name. Use `x_urls.author` on the `/status/` URL, or
  `scraper.is_own_post` on a scraped tweet, never
  `author == BOT_HANDLE`.
- **Side-effect switches are read at call time.** An env var gating a post,
  a subprocess or a network write is read inside the function, never as a
  module constant. `DRY_RUN` is read through `config.dry_run()`.
- **Keyboard shortcuts toggle.** A retweet keystroke on a retweeted post
  un-retweets it: know the state before pressing. A shortcut also acts on
  X's own selection, not on the post you read: likes click the `like`
  button of an article found by status ID instead.
- **Trim with `humanizer.smart_trim`.** A bare `[:N]` slice on outgoing
  text once published a reply cut mid-word.
- **Fix the family.** When a bug ships, grep every surface for the same
  shape before closing it.

## Verification

```bash
uv run --with pytest --with-requirements requirements.txt python -m pytest tests/ -q
uv run --with-requirements requirements.txt python main.py --dry-run  # jobs + policy, no browser, no model
```

CI runs the same suite on every PR. `tests/conftest.py` walls tests off from
Safari, `bot.log` and production state files. Patch a name where it is looked
up: browser primitives in `src/x/safari.py`, and a scrape or write in its
defining module (`src/x/scraper.py`, `src/x/twitter_client.py`) when the
caller imports it inside a function, but on the caller when it imports it at
module level. A guard change ships with a test pinning it. Tests mirror
`src/`: a test goes under `tests/<package>/`, with the module that owns the
rule; cross-cutting invariants stay at the root of `tests/`.

## Live bot and state

- Start, stop and restart only on an explicit operator request
  (`./bin/run.sh`, `bin/stop_bot.sh`). Code and config take effect at restart.
- The live state is in `state/<BOT_ACCOUNT>/` (issue #207), which git
  ignores as a whole; every path to it goes through `state_store.root()`,
  a `StateFile` or a `StatePath`, never a path built by hand. `bot.log`,
  `bot.lock` and `autonomous_log.md` stay at the root with the process.
  The root state of before #207 is theaishrink's: `main.py` refuses to
  start, whichever Account runs, while one of its files sits at the root
  and not in `state/theaishrink/`, or differs from its copy there. Move it
  with `bin/migrate_state.py`, bot stopped, never by recreating it
  ([Deploying issue #207](docs/OPERATIONS.md#deploying-issue-207)). The
  Operator's files stay tracked, all in the Account
  folder: the Voice files, `whitelist.json`, `respect_list.json` and
  `following_baseline.json`. The bot reads the three JSON files through
  `account.OperatorFile`, which has no write: a missing one stops its
  reader, never comes back with defaults, and what the bot keeps beside it
  goes in a state file. `action_ledger.json` already
  counts toward today's ceiling and git holds no copy of it: keep it across
  deploys. It holds one JSON object per line, not a JSON list: read it line
  by line or through `action_guard`.
- A JSON state file goes through `state_store.StateFile`, declared once with
  its policy. An unreadable guarded file stops the job that needs it and is
  never overwritten: repair it by hand, never delete it
  ([recovery](docs/OPERATIONS.md#recovery)).
- An editorial slot in `pending` state was submitted ambiguously; it is never
  retried automatically, and it counts toward today's ceiling and the post
  spacing until cleared. Check the profile before clearing it
  ([recovery](docs/OPERATIONS.md#recovery)).
- `.claude/skills/` is the one skills source and matches the 2026-09-20
  policy. `.codex/skills` and `.agents/skills` are relative symlinks to it; OpenCode reads
  `.claude/skills` natively. Edit skills there only, and delete a skill
  rather than let it drive a disabled surface. Skills that write to X or
  start, stop or restart the bot run on an explicit operator request only,
  and say so in their body: their `disable-model-invocation: true`
  frontmatter stops only Claude Code from invoking them on its own. Codex
  ignores it, and other harnesses may too.

## Documentation

- [`CONTEXT.md`](CONTEXT.md): domain glossary. Use its terms in code, logs
  and docs, and update it when a term changes meaning.
- [`docs/EDITORIAL_POLICY.md`](docs/EDITORIAL_POLICY.md): current publishing
  rules, recovery, reach target.
- [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md): how settings are read,
  the policy ceilings, and the settings reference generated from
  `src/core/settings.py`.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): process, jobs, editorial
  pipeline, write path, known gaps. Trust `main.py` where they disagree.
- [`docs/OPERATIONS.md`](docs/OPERATIONS.md): start, stop, supervisors,
  recovery, state files.
- [`docs/HISTORY.md`](docs/HISTORY.md): dated mandates and incidents,
  June–September 2026.

`CLAUDE.md` imports this file; edit `AGENTS.md` only. A behaviour change
updates this file, `README.md` and the policy in the same commit; adding or
removing a job also updates the jobs table in `docs/ARCHITECTURE.md`, a new
or changed setting regenerates `docs/CONFIGURATION.md`
(`uv run python bin/configuration_doc.py --write`) and a new state file in the
`docs/OPERATIONS.md` table. The incident narrative goes to `docs/HISTORY.md`.
