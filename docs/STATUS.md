# STATUS (film2) — 11.12.2026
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
