# STATUS (film2, line B) — handoff 17.12.2026

Line B of Levi's channel the.dan.studio: Blender-from-Python 3D explainer shorts in Hebrew, rendered on GitHub Actions in THIS repo only
(never touch levimtrenk-jpg/bunker3d = line A). All rules: the levi-video skill (anthropic-skills:levi-video) + the pre-send gate
/mnt/project-files/research/צ'קליסט-לפני-שליחה-ללוי.md (Claude Duet project folder). Reply to Levi in Hebrew only.

## Rules that decide what to work on (Levi's words)
- Approval ladder: script -> stills (one per scene + one combined sheet) -> 10 s sample (narration, captions, SFX, follow card) -> full video. Never the next stage without his explicit yes.
- TWO videos per line at a time (17.12 08:55, repeated correction): one in its full render, the next in prep (script/stills/sample). The next one starts only when the first is rendering. Never 3+ in progress.
- One full render per line at a time. Pre-approval renders <= 30 min; tell him at once when a render slips or fails.
- Nothing is uploaded without his word. Uploads are done by the Claude Duet uploads thread, not by this line.
- Token saving (17.12): post to Levi only when he is needed (approval, finished video, failure). Batch shell steps; use tools/stage.sh.
- Fix every flaw you see in stills/samples before showing him; never re-ask a decided item.
- No toy-smooth / glossy surfaces: real micro-detail everywhere (17.12). Light from the side and above, nothing self-lit, no blown-out or dark parts.

## Queue
1. ACNE (acne/): split into two parts (Levi 17.12, his idea; 89 s was too long). Both 10 s samples approved, full render approved ("לרנדר את שניהם").
   - Part 1 (PART=1, 44.5 s): hook "לבן! שחור! אדום! קטנטן... ועמוק." -> pore, bacteria, pus, "don't squeeze", patch, salicylic, then cliffhanger
     "ומה עם השאר? ולמה זה קורה דווקא לכם? תעקבו. חלק ב' כבר בפרופיל." over scene 16; follow card "חלק ב' כבר בפרופיל" at the end.
   - Part 2 (PART=2, 54.3 s): "חלק ב' של הפצעונים. הלבן כבר נמס, ונשארו שלושה." (title card "חלק ב'"), red/benzoyl, tiny/retinol, deep/dermatologist,
     normal follow card, why it happens (puberty hormones -> more oil; genes) THEN habits (gentle wash 2x/day, hands off, no squeezing, pillowcase + phone), end, whisper.
     Science rule: never say dirt or poor washing causes acne.
   - Upload: part 2 first, part 1 a few minutes later. One copy per network (no duplicate Trial Reels). Texts: /mnt/project-files/acne/תיאורים-ותגובה-נעוצה.md.
   - STATE: see "Acne final" below.
2. VEST (vest/, "איך בד עוצר כדור?", 34 s): script, hook, sample approved earlier; Levi 17.12: must read as a bulletproof vest on a range-style target dummy
   with target rings and show the hit; after that fix he approves full render + upload. Dummy stills approved 17.12 08:59. NEXT: full render
   (vest-frames res 70 smp 20, starts 0..500 step 10; vest-compose dur=60 branch vest-final), cover (common/cover.py), texts, hand to uploads thread.
3. FISH breathing (fish/): FULL RENDER DONE 18.12 (frames 50277445061, compose 50285514957 branch fish-final, 49.4 s, -16.0 LUFS, TP -1.7, delivery in fish/delivery/, sent to main chat for Buffer upload, NOT Metricool). Levi 18.12: after fish do NOT start any new video until the Monster-cans video (line A) is ready. (older) ACTIVE 17.12 evening (Levi: wants it up Fri 18.12 early afternoon, he keeps Shabbat; schedule on Metricool myself after final approval: IG reel + IG TRIAL_REEL + TikTok + YT short). Stills round 5 approved 17.12 ('מקובל ככה'). fish/mux.py rebuilt from vest template (labels, SFX, title 'דג יכול לטבוע?'). NEXT: 10 s sample, then full. (old note:) PARKED by the 2-videos rule. Script approved (adapted from Professor Of How, 69M), hook 2. Round 4 stills sent and approved 17.12
   (real overlapping scales, scale_tex()). Known weak: wide tank shots fish pale through glass, dolphin/shark skin smooth, gill macro plain red comb.
   fish/mux.py is still the XL copy: needs fish labels, SFX, hook title before the 10 s sample. Voice fish/voice_v1.mp3 (56.16 s).
4. Done and handed to uploads: XL energy drink (xl/), caffeine, 5sec, dig, fingerprint, goosebumps and older.

## How a video is built here
- <film>/scenes.py (bpy scenes, SCN + CT/U env), film.py (EDL + shot list; LIST=1 python3 film.py prints shots/frames), mux.py (captions, labels, SFX, follow card, loudness),
  build_voice.py when several takes. Workflows <film>-still / -frames / -compose; fetch-voice (inputs url=fallback storage.googleapis.com URL, dest).
- tools/stage.sh: `still FILM 'JSON'`, `frames FILM FROM TO k=v`, `compose FILM 'RUNS' BRANCH k=v`, `wait RUN`. Later runs overwrite earlier frames in compose.
- Settings: render 15 fps, compose 30 fps. Stills/samples RES 60 smp 16; finals RES 70 smp 20 (LITE). ~30 s/frame at sample settings for acne.
- Voice: ElevenLabs "EILAI - FRIENDLY" (5ZuCTWWvxNUUVgzchR0n), eleven_v4, one take; signed URLs expire ~2 h -> fetch-voice the same hour; STT-check every take.
  Flows: acne ZXABel7BmaFIgX0Ca6Hc, fish CoFf7zknufTZPOckM1tc.
- FOLLOW POP-UP (Levi approved 17.12 night; REPLACES the old follow card in ALL videos incl. fish + the queue): common/follow_pop.py (PIL+raqm, Rubik Bold in common/fonts/Rubik.ttf).
  Once per video at ~55-65% in, at a sentence gap; narration keeps playing (no pause/freeze/blur, no inserted voice line), overlay on the running video. 1.5 s, centre (540,1080) on 1080x1920.
  Pill 400x112 (r=56), shadow black a100, 8 px down, blur 10, drawn at 3x + LANCZOS. Red #FE2C55, white "תעקבו" Rubik Bold 58, white plus 34 px stroke 9 LEFT of text, gap 22.
  From t=0.62: grey #3A3A3E, white "עוקב" + tick on the left. Scale 0->1 ease-out-back c=1.70158 over 0-0.30; tap 0.56-0.82 scale*=1-0.10*sin(k*pi); last 0.28 s smoothstep fade + shrink to 65%.
  No finger/confetti/house/avatar/arrow. SFX pop vol .55 at 0.00 and soft click vol .70 at 0.62 (follow_pop.SFX; ffmpeg adelay+amix normalize=0). Use: FP=FollowPop(); im=FP.apply(im,t-F0).
  Fish wired (fish/film.py POP_RAW=31.6 -> out 27.65 s; follow line removed from EDL, video 49.3 s). Vest/acne are already delivered: not changed.
- Artifacts can't be downloaded in the sandbox: still runs push branches; compose pushes the output branch; fetch with git fetch +refs/heads/B.
- Every finished video: cover שער.jpg, texts file (pinned comment + TikTok/IG/YT), copy to /mnt/project-files/<topic>/, report to Levi via the thread.

## Acne final (update as renders finish)
- PART 1 DONE: frames run 50006965507 (668/668, avg 58 s/frame, max 101), compose 50014283020 branch acne-p1-final: 44.6 s, 1336 out frames, 0 missing,
  -16.0 LUFS, TP -1.7. Saved /mnt/project-files/acne/פצעונים-חלק-א.mp4 + שער-חלק-א.jpg (from stills s03, title "איזה פצעון|יש לך?").
- PART 2 DONE: frames run 50006985517 (815/815), compose 50021726922 branch acne-p2-final: 54.4 s, 1630 out frames, 0 missing, -15.9 LUFS, TP -1.7.
  Saved /mnt/project-files/acne/פצעונים-חלק-ב.mp4 + שער-חלק-ב.jpg. Texts: /mnt/project-files/acne/תיאורים-ותגובה-נעוצה.md.
- Both reported to Levi in the line B thread (17.12 ~11:45 Israel); uploads thread posts part 2 first, then part 1. ACNE IS FINISHED on this line.
- VEST v2 (17.12 ~12:00): Levi chose new ending 'זה לא שריון מתכת. זה בד, ובכל זאת כדור נעצר בו.' One new take (vest/voice_v1.mp3 overwritten, STT exact, 211 credits), words_v1.json, film.py cuts retimed, new SCN 9 (steel plate slides off, hand folds cloth, bullet lands). Frames 50041382948 + shot-9 patch 50048758143, compose 50050645166 branch vest-final3: 34.6 s, 1036 frames, 0 missing, -16.1 LUFS, TP -1.8. APPROVED by Levi (17.12, 'מאשר'), including the end title card; Levi told THIS session to upload (17.12 ~18:20 IL): scheduled via Metricool brand 8772227 for 18.12 10:00 IL on Instagram Reel (post 473118661, cover + first comment = pinned text), IG Trial Reel 18.12 10:30 (473254050; Levi's new rule: every IG video as regular reel + Trial Reel), TikTok (473121243), YouTube Short (473120999). Pin the IG comment by hand. Media are Metricool copies of the vest/delivery files. Upload texts final in vest/delivery/תיאורים-ותגובה-נעוצה.md. Handoff to the uploads thread: video + cover + texts in vest/delivery/ (branch claude/great-clarke-h9jvqs); NOT uploaded by this line. Workflows run from branch claude/great-clarke-h9jvqs (stage.sh REF=...).
- (v1) VEST DONE (17.12): frames run 50024819907 (51/51 ok), compose 50031874133 branch vest-final: 33.9 s, 1016 out frames, 0 missing, -16.2 LUFS, TP -1.7. Files in vest/delivery/ (mp4, שער.jpg, texts). Waiting for Levi's OK to hand to uploads thread. FISH is next in prep (parked until now).
- (old) NEXT for the new session: VEST full render (Levi pre-approved after the dummy fix; dummy stills approved 17.12 08:59). Fish stays parked until vest renders.
- Then report both to Levi (thread) and hand to the uploads thread: part 2 first, part 1 a few minutes later.


# History (older line B notes)
## 11.12.2026 status
## Finished and delivered to Levi
- **Bread mold:** bread_ig.mp4 (branch bread-full), 50.6 s, 1,518 frames, multi-angle, EILAI narration, follow card. Frames came from friend runs 48558280507, 48575788763, 48585268815, 48610741740, 48614593483 and 48644509870, plus bunker3d branches bfr-*. Platform descriptions and the pinned comment were sent. Levi wants one version only.
- **Phone in the toilet:** phone_ig.mp4 and phone_tt.mp4 (branch phone-full), 48.3 s. Frames run 48618384254; compose phone/mux_s.py with typewriter follow card + quiet SFX. Descriptions and the pinned comment were sent.
## Open / next
- Nothing is half-finished. Possible polish later: animated bacteria and flagella in the phone zoom (now static); real toilet shape still simple.
- The bunker3d bfr-* branches can be deleted, but only after Levi approves.
- Next video: start from the approval ladder (script → stills → 10 s sample → full) and follow docs/LESSONS.md.
## 11.12.2026 line B: microwave fork video (micro/)
- Script A from doc "מחוץ לקופסה: 3 תסריטים לסרטון חדש (פס ב)" picked by Levi; words not yet confirmed final.
- 12 scenes in micro/scenes.py; stills workflow micro-still (branch micro-still). Next: 10 s sample after stills approval.
### Timing log (line B, microwave fork) — Levi asked for per-stage times to estimate videos per day
| Stage | Start (UTC) | End | Minutes | Notes |
|---|---|---|---|---|
| 3 scripts researched + doc | 13:43 | 13:46 | 4 | |
| Levi picks | 13:46 | 13:47 | 1 | approval wait |
| Build 12 scenes + 3 local draft rounds | 13:48 | 14:00 | 12 | local thumbnails RES 20-40 |
| Stills render on film2 (12 jobs parallel, RES 75 / 96 smp) | 14:00 | 14:12 | 12 | s01 inside the cavity = 10.6 min, others 2-4 min |
| Self review + fix round 2 (6 scenes re-render) | 14:12 | ~14:30 | ~18 | |
- film2 is PUBLIC -> GitHub Actions minutes are free and unlimited for standard runners; the limit is concurrency: 20 jobs at once on a free account (shared by everything in this account).

### Line B timing, microwave fork, autonomous run (11.12.2026, UTC)
| stage | start | end | note |
|---|---|---|---|
| narration (2 takes) | 14:23 | 14:26 | take 1 74.6 s too long, take 2 59.7 s; 739 credits |
| timeline + compose + workflows | 14:26 | 14:30 | film.py 15 fps content, mux.py |
| sample v1 (frames 0-149) | 14:30 | 15:28 | s1 ~6 min/frame, others ~1.5-2.5 min; discarded after strict review |
| strict review + fixes round 3 | 15:00 | 15:35 | 5 still runs, see LESSONS |
| sample v2 | 15:35 | 16:57 | compose hung in apt once (18 min), fixed with timeouts |
| sample v3 (frames 0-137 again) | 17:00 | 17:51 | hook spark + towel fixed; approved by me |
| full render (frames 150-898) | 17:52 | 19:53 | run 48840961949, 75 jobs, 0 failures, avg 157 s/frame, max 462 s (hook frames) |
| compose + full check | 19:57 | 20:12 | 2 caption fixes (number split, follow-line flash), recomposed; 60.0 s, -15.9 LUFS, TP -1.6 |

- 12.12.2026: channel name is "the.dan.studio" (hashtag #thedanstudio); replaces "מחוץ לקופסה" in all overlays and texts.


# Snapshot of the Claude Duet state file /mnt/project-files/state/line-b.md (17.12 ~11:10 Israel)

# Line B state (updated 17.12.2026 ~08:35 Israel)

Standing rules: skill levi-video (anthropic-skills:levi-video) + project memory. Approval ladder: script -> stills -> 10 s sample -> full video. One full render per line at a time. Captions, narration and SFX in every sample. No toy-smooth surfaces (Levi 17.12). Nothing uploaded without Levi's word; uploads/scheduling are done by the coordinator/uploads thread, not this line.
Token saving (Levi, 17.12): reply only when something needs Levi (stills/sample/video for approval, finished video, failure). Max 2 self-fix rounds per stage. One combined low-res contact sheet.

## WIP limit (Levi, 17.12 08:55, his words via coordinator) - TOP RULE
Each line works on ONLY 2 videos at a time, in loops of 2: one in its full render, the next in prep (script/stills/10 s sample). Only when the first is in full render does the next video start. Never 3+ in progress.
Line B now: 1) ACNE (first), 2) VEST (second). FISH is PARKED as is (round 4 stills, film2 67230db): no more work until acne or vest is finished.

## ACNE SPLIT (Levi 17.12 08:59, approved all stills; split 89 s into two parts)
- PART env (1/2; empty = old full cut) in build_voice.py, film.py, scenes.py, mux.py; files cast_pN.json, words_v1_pN.json, voice_v1_pN.mp3. Workflows acne-frames/acne-still take input part; acne-compose takes part + t0 (sample window start).
- Part 1 (668 fr, 44.5 s): hook .. salicylic "נמסת", then nar6 cliffhanger "ומה עם השאר? ולמה זה קורה דווקא לכם? תעקבו. חלק ב' כבר בפרופיל." over new SCN 16 (white melts, camera to red/tiny/deep); follow card ("חלק ב' כבר בפרופיל"/"תעקבו") at the very end, pressed on "תעקבו".
- Part 2 (815 fr, 54.3 s): nar6 "חלק ב' של הפצעונים. הלבן כבר נמס, ונשארו שלושה." over SCN 16, title card "חלק ב'"/"איזה פצעון יש לך?", then red/benz, tiny/ret, deep/derm, normal follow card after "לרופא עור.", reasons+habits, end, whisper.
- nar6 = ElevenLabs gen xBbeVrLXL0cDU107lCee (take 2), STT exact. Commit aa07af1.
- Upload note: post part 2 BEFORE part 1 (so "already on the profile" is true). Levi suggested trial reels for both parts too: duplicates on IG; advise against (skill: one copy per network).
- Samples DONE 07:45Z, sent to Levi: /mnt/project-files/acne/חלק-א-דוגמה-10-שניות.mp4 (T0=34.5, last 10 s) and חלק-ב-דוגמה-10-שניות.mp4 (first 10 s). Frame runs: P2 49997541069+49998740137+49999860754+50001729347; P1 49997544182+49998742971+49999864118+50001740793 (later overrides earlier). Old note: frames P2 run 49997541069 (fr 0-149), P1 run 49997544182 (fr 517-667, T0=34.5), still check SCN16 run 49997537689.

## ACNE FULL RENDER (Levi 08:07 IL+2 "לרנדר את שניהם")
- frames res70 smp20: P1 run 50006965507 (0..667), P2 run 50006985517 (0..814). Next: compose dur=60 part=N t0=0 branches acne-p1-final / acne-p2-final, cover, texts, hand to uploads thread (part 2 first, then part 1).
- Vest: Levi pre-approved full render after the dummy fix (stills approved 08:59): queue vest full (res70 smp20, starts 0..500) right after acne frames finish.

## Pipeline script (token saving, Levi 17.12)
- tools/stage.sh in film2: still / frames / compose / wait, one command each (see header).
- After acne approval: write film2 docs/STATUS.md handoff (queue vest next, fish parked; decisions; 2-videos rule; skill pointer; upload hand-off), push, stop new work, tell coordinator (line B moves to a Claude Code cloud session).

## Repo and tools
- Repo jss123www-sys/film2 ONLY (local clone /home/claude/film2). Never touch levimtrenk-jpg/bunker3d (line A).
- Per film: <film>/scenes.py (bpy), film.py (EDL + shot list; LIST=1 python3 film.py prints shots), mux.py (captions/labels/SFX), build_voice.py where several takes.
- Workflows: <film>-still.yml, <film>-frames.yml, <film>-compose.yml, fetch-voice.yml (inputs url=fallback storage.googleapis.com URL, dest).
  - acne-still / fish-still: scenes JSON "NN:frame". vest-still: "NN:SCN:CT" (runs scenes.py directly, CT = 0..1 inside the shot).
  - Still runs push branch <film>-still-N with contact.jpg + sNN.jpg. Fetch: git fetch origin +refs/heads/B:refs/remotes/origin/B; git archive origin/B | tar -x.
  - Artifacts can't be downloaded here (proxy); get full-res frames via the still workflow.
- Local test renders: F=n RES=18 SMP=6 OUT=x.png /home/claude/bv/bin/python film.py (low-res only; never render deliverables locally).
- Voice: ElevenLabs eleven_v4, voice EILAI 5ZuCTWWvxNUUVgzchR0n. Acne flow ZXABel7BmaFIgX0Ca6Hc, fish flow CoFf7zknufTZPOckM1tc. Signed URLs expire ~2 h: pull into the repo the same hour with fetch-voice. STT-check every take (creative_transcribe_audio, connect_from = generation node via creative_add_flow_asset_node).
- Working notes (history, details): /mnt/project-files/.task-notes/cmsg_01BCg92QScKxoW3b7BNoQLcFTjvaoTj78FUSpLTcRW52nL/working-notes.md

## Queue and stage
1. XL energy drink: DONE, approved by Levi, handed to uploads thread (file /mnt/project-files/xl/).
2. ACNE (acne/): script approved in principle; Levi asked: add bacteria (done), prevention part with reasons FIRST (puberty hormones -> more oil; genes) THEN habits (gentle wash 2x/day, hands off face, don't squeeze, pillowcase + phone). Never say dirt/poor washing causes acne.
   - New take nar5 (STT exact). Voice 99.0 s, film 1337 frames = 89.1 s at 15 fps (long), follow card at 39 s (late) -> flag to Levi.
   - Stage: STILLS of the new reasons/habits part sent for approval (/mnt/project-files/acne/סטילס-סיבות-והרגלים/, bacteria stills in סטילס-חיידקים/). Next: 10 s sample after his OK, then full render.
3. FISH breathing (fish/): script approved, hook 2. Round 4 stills (real overlapping scales) at /mnt/project-files/fish/סטילס-סבב-4/. Stage: stills sent for approval. Known weak: wide tank shots fish pale through glass, dolphin/shark skin smooth, gill macro is a plain red comb. fish/mux.py is still the XL copy: needs fish labels + SFX before the 10 s sample.
4. VEST (vest/): Levi 17.12: must clearly read as a bulletproof vest on a range-style human target dummy with target rings, show the hit; after that fix he approves full render + upload. Done in code: dummy_vest() (rubber torso dummy on a post, vest with rings on the chest), new SCN 10 "hit" shot (bullet in the bullseye) at "ולא נותן לו להמשיך". Stage: stills rendering/sent. Next after his OK: full render (vest-frames + vest-compose), then uploads thread.
## Open items
- Skill fix: direct edit of levi-video SKILL.md was blocked by auto mode (toy-character wording in section 4 causes smooth plastic looks). Proposed text: /mnt/project-files/research/skill-fixes-17.12.md. Levi or the coordinator applies it.

## Handoff 17.12 ~08:36 Israel (end of old thread)
Waiting on Levi (stills sent, reply relayed by coordinator):
- ACNE reasons+habits stills: /mnt/project-files/acne/סטילס-סיבות-והרגלים-כל.jpg (frames in סטילס-סיבות-והרגלים/, labels 30-38 = film frames 953 993 1042 1078 1116 1162 1216 1239 1259). Bacteria stills: acne/סטילס-חיידקים-כל.jpg.
  Question open for Levi: video is ~89 s (voice 99 s at SP 1.12) and the follow card lands at 39 s. Trim or keep? Possible trims: drop "W6" whisper ending, shorten lineup/famous, or speed SP.
  Weak spots: none major; pore section backdrop plain; phone sub-shot has no pimple character.
- FISH round 4 stills: /mnt/project-files/fish/סטילס-סבב-4-כל-הסצנות.jpg (frames 20 55 100 145 175 230 280 350 420 480 560 600 630 710 770). Scales fixed (tileable overlapping-arc texture, scale_tex()). Weak: wide tank shots fish pale through glass; dolphin/shark skin smooth grey; gill macro (8/9) plain red comb on dark bg. Two self-fix rounds used for this stage.
- VEST dummy stills: /mnt/project-files/vest/סטילס-בובת-מטרה-כל.jpg (vest-still input format "NN:SCN:CT"; used 01:1:0.55 02:1:0.98 03:2:0.52 04:3:0.48 05:10:0.2 06:10:0.9). Weak: in SCN 3 (peel) the dummy is mostly hidden behind the floating panel; dummy surface fairly plain. Film now 9+1 shots (new "hit" SCN 10 at R(30.75)-R(32.4)), 508 frames.
Skill check result: the smooth/toy look comes from levi-video section 4 ("Characters = toys: plush/clay/felt, never realistic humans") and reference part A.1 "Characters = TOYS". Direct edit blocked by auto mode; proposed OLD->NEW text in /mnt/project-files/research/skill-fixes-17.12.md (needs Levi/coordinator to apply).
Running workflows: none. All code committed and pushed to film2 main (acne 27133c9, fish 67230db, vest a09bc4a).
Next on approval: acne + fish 10 s samples (fish/mux.py still the XL copy: needs fish labels/SFX/title first); vest full render (vest-frames then vest-compose), then hand to uploads thread.

## Checklist before every still/sample (Levi's lessons from a rejected line-A video, 18.12)
- A background character must not freeze or just shrink: it must move and exit properly.
- Smooth, polished motion; no objects passing through each other (interpenetration).
- Script must be coherent: no unrelated or unclear parts; every part serves the one question.

## Queue after FISH (Levi 18.12; do NOT start any until line A's Monster-cans video is ready; whole list must be done)
Order: 1 exit sign, 2 six handshakes, 3 name in atoms, 4 manhole covers, 5 sun disappears, 6 mirror flips, 7 HAIR SMOOTHING (new: Hebrew remake of a reel, 99 s: why smoothing lasts only until the shower vs ~3 months for the real treatment; WITHOUT the ad line at the end).
Reel remakes are made EXACTLY by the original text/script, with our own graphics (full transcript will be sent by the coordinator; do not invent the text).

## FISH "דג יכול לטבוע?" — upload package (19.12, Levi approved the upload)
- Video (public, 49.4 s, 48 MB): https://raw.githubusercontent.com/jss123www-sys/film2/aa06a6d967a46b80cc53b407014d3235f34ebd12/fish/delivery/%D7%93%D7%92-%D7%98%D7%95%D7%91%D7%A2.mp4
- Cover: https://raw.githubusercontent.com/jss123www-sys/film2/aa06a6d967a46b80cc53b407014d3235f34ebd12/fish/delivery/%D7%A9%D7%A2%D7%A8.jpg
- Same texts also in fish/delivery/תיאורים-ותגובה-נעוצה.md. One file for all platforms; IG regular reel + IG Trial Reel; do NOT use Metricool.
## תגובה לנעיצה (סקר)
דג יכול לטבוע, ודולפין חייב לעלות לנשום. מה מפתיע אתכם יותר? 1) כרישים שאם הם מפסיקים לשחות, המים מפסיקים לעבור בזימים. 2) דג מוציא מהמים יותר משמונים אחוז מהחמצן, ואנחנו רק בערך רבע מהאוויר.

## אינסטגרם (תיאור)
דג יכול לטבוע. בתוך המים 🐟
#thedanstudio

## טיקטוק (תיאור, שורה אחת)
דג יכול לטבוע? כן, בתוך המים. הנה איך זה קורה 🐟 #thedanstudio

## יוטיוב Shorts
כותרת: דג יכול לטבוע?
תיאור: איך דג נושם בתוך המים, ולמה יש כרישים שטובעים אם הם מפסיקים לשחות.
#thedanstudio #shorts


## Levi's feedback on FISH (19.12) for all FUTURE videos (no change to the fish video itself)
Fish looks good and much better than before; next time: more detail, a bit more polish, more realism, use more real references, better lighting.
Apply in every still/sample: gather references first, richer micro-detail, deliberate lighting (key + fill + rim, no flat or blown-out areas).

## HOOK MECHANISMS (Levi 19.12, both lines): docs/HOOK-MECHANISMS.md
Every new script must pass its 8-point hook checklist BEFORE it reaches Levi; the script message states in one line which mechanisms it uses. Copy the mechanism, not the surface form. Applies to the queue (exit sign ... hair smoothing); reel remakes still follow the original text exactly, so apply the checklist to the hook framing/title/pinned comment only.
- Clarification (Levi 19.12): do NOT redo anything already made or approved. The hook checklist applies ONLY to scripts not yet written (the queue), never to finished/approved videos.

## 20.12 line B resumed (Levi via coordinator): keep making videos now and HOLD them until upload time. Queue unblocked (Monster done). Do script + stills + 10 s sample per item with hook checklist, self-review first; NO full render and NO upload until Levi approves (coordinator may later say whether lines self-approve overnight).
- Item 1 EXIT SIGN: original transcript fetched, Hebrew script in exitsign/SCRIPT.md (one factual deviation flagged: glass stops the electrons, tube is sealed so the gas stays). NEXT: scenes.py/film.py/mux.py in exitsign/, voice take (one take, STT check), stills, 10 s sample.
- 20.12 ~02:00 IL: Levi approved the science fix on exit-sign line 6 (gas escapes, so the tube is sealed). Until he says he is going to sleep EVERY stage waits for his explicit approval (script -> stills -> sample -> full). Exit sign: script shown, waiting for his yes before scenes/stills.
