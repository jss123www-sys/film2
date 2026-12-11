# LESSONS (film2) — added 11.12.2026, bread-mold + phone-in-toilet films
- Multi-angle coverage: camera() wrapper splits shots of 3 s or more into ~1.6 s segments with 2-4 setups (bread/film.py SETUPS). Check new angles on stills first.
- Flicker: no 1.5 s jump punch-ins. Use one slow continuous push-in, plus 2-3 frame averaging on fine-hair shots. Verify with the frame-diff alternation test.
- Toaster black band: the slot plate was wider than the slice. Inserts = object size + ~0.08 per side, and thin.
- Crumb shader: noise-warped SMOOTH_F1 Voronoi + fine noise bump; spores icosphere subdivision 2 or more.
- Ceramic albedo ~0.5. Phone screen far shots: colony dots (smudges rejected). Plume: green droplets.
- Micro world: capsule rods with ~110 pili, staph clusters of 4-8, strep chains, pixel-floor glow fading with distance.
- Jeans side view: belt radius outside the hip; fold displacement ~0.55 so seams stay on the surface.
- Narration: one ElevenLabs take; the generation result already has word times; EDL and captions from those times.
- Follow card: darken + typewriter card + curved arrow to the real follow button; captions hidden meanwhile. One export only (ig arrow).
- Render: measure heavy frames before full renders; render only the frames used; never cancel runs with jobs in progress (work lost); max-parallel 17 to keep compose free.
- Two accounts: film2 (friend) by default; Levi's bunker3d only when he says. bunker3d batches go to branches bfr-<start>, which bread-compose collects.
- Compose: retry apt-get; page artifact downloads; run input = space-separated run ids.
# LESSONS (film2) — 11.12.2026, process changes Levi approved (both production lines)
- Two lines: line A renders only on bunker3d (popcorn video), line B only on film2 (microwave fork video). One video at a time per account.
- Ladder per video: scripts (doc) -> stills (one per scene + contact sheet) -> 10 s sample with narration + captions -> full video. After each stage I review it myself, fix, and only then send it in ONE notifying reply.
- Batch scripts: once a day 4-6 scripts at once from the ranked ideas doc "מחוץ לקופסה: 20 רעיונות לסרטונים מדורגים"; line A takes ideas 1,3,5,..., line B 2,4,6,...
- Narration (ElevenLabs EILAI, one take) is generated right after the script words are approved, in parallel with the stills.
- Object library: library/README.md. Start from it, always upgrade the object (quality only goes up).
- micro film: stage pencil is moved away in micro/scenes.py (it ran under the microwave). Area lights must be invisible to the camera (visible_camera False) or they show as white discs on enamel walls.
- spoon(): the bowl and handle must overlap (handle starts at 0.71 L, bowl rear edge at 0.68 L) - first version had a gap.

## Line B, microwave fork (11.12.2026)
- Count words before generating narration: EILAI FRIENDLY on eleven_v4 speaks ~2 words per second including pauses. 150 words came out 74.6 s and cost a second take (412 + 327 credits). For 55-60 s keep the script at ~110-115 words.
- The sandbox cannot download Actions artifacts (blob storage host is blocked). Every output I need to look at must come back through a pushed branch (micro-still, micro-out).
- Content rendered at 15 fps and held x2 in compose, with the 2D push computed at 30 fps, halves render time while the camera motion stays smooth; sparks re-seeded per render frame flicker naturally.
- loudnorm single pass + limiter landed at -16.7 LUFS; a measured second pass (linear) gets -15 with TP <= -1.8.
