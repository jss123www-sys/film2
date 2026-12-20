# Handoff line B (20.12 ~23:55) - read first in a fresh session
Rules: Hebrew replies to Levi only via send_message to session_01GfmpUSiKdxpL4u12EL8bSt; never touch levimtrenk-jpg/bunker3d (line A) unless Levi explicitly allows reading humans/; no uploads; approval ladder script->stills->10s sample->full; dev branch claude/great-clarke-h9jvqs; commit trailers per session.
## Exit sign v3 (in flight)
- Commit pushed: re-voice (voice_v1.mp3/words_v1.json now = niqqud take A, old kept as *_old), film.py new boundaries, scenes: funnel spout enters tube, beam+spot on lamp shot, light-off at start of lamp2, halo.
- Frames run 50696824897 (fish-frames.yml slot, 71 shards x10, res75 smp20). When done: dispatch fish-compose.yml with runs=<id>, dur=49, branch=exitsign-final3 (look at last exitsign compose inputs), fetch branch, send exitsign.mp4 to Levi. Listen/verify pronunciation not possible (no audio); ask someone to listen.
## Handshakes (rebuild needed, Levi: round 3 = worst yet)
Levi 23:46: people look blocky, should be the approved human characters used in every video (repo levimtrenk-jpg/bunker3d humans/ per the other session's note - needs access); needs real photo references per shot; envelope text must be printed ink texture (decal), not floating; house/street/square/star scene far more detailed/realistic; more shots per line; self-review each still vs reference before sending.
State: handshakes/scenes.py (round 3, blocky people helper person()), earth texture ok (US centered via lon+136 offset, auto ZROT). contact_r3.jpg committed. Script in handshakes/SCRIPT.md. Voice voice_v1.mp3 done. No sample/render yet.

## Update 23:58 - Levi approved (via USiKdx) reading ONLY humans/ from bunker3d
- Copied to film2/humans/ (code, tex, 8 mocap clips: 82_08 idle, 16_15 walk, 13_27 wave, 13_26 wave, 40_10 wait, 79_69 happy, 18_08 talk, 80_14 teach). Nothing else touched in bunker3d.
- Character .blend files are NOT in git (too big): man.blend / woman.blend are in /home/user/film2-out/ (source: bunker3d branch humans-lib, `git show FETCH_HEAD:man.blend`; boy.blend, girl.blend also there). For GitHub renders the workflow must fetch them (public repo, anonymous) from branch humans-lib.
- Tested: hload.load_character("man", lib="/home/user/film2-out") + hload.hold(rig,"humans/mocap/82_08.bvh",30) renders a realistic man in a gray jacket (Cycles, 4 s at 360x640 16 spl).
- Next: rebuild handshakes scenes with real humans (person() -> hload), reference-driven houses/street/square/post office/red carpet/earth, envelope with ink-printed texture, then stills + captions. Send only when all pass.

## Update 00:10 - real humans wired into handshakes/scenes.py
- person() now calls real_person() (man/woman alternating, mocap idle poses, scale 0.8*s) when s>=0.9 and name not bg*/d*/sp*; REAL=0 env disables. HLIB env = dir with man.blend/woman.blend (default /home/user/film2-out).
- Verified stills: street (310), plaza chain (400): realistic humans render. Problems: humans face AWAY from camera (yaw sign: try rz+pi), star scene 920 OOM-killed when 5 renders ran in parallel (run <=2 at once, humans are 37-72 MB each), house/street/envelope are still the weak cartoon versions.
- TODO list: fix facing; envelope ink texture decal (image texture of handwritten name on paper material, no floating squiggle); house/street realism (siding texture, windows with reflections, roof shingles, lawn grass, real trees); more shots per line; references from web (Firecrawl) if downloads possible; GitHub render needs humans-lib blends fetched in the workflow.
- 00:15: tried yaw+180 in real_person: humans STILL face away from camera (hmotion.hold_pose probably re-faces automatically). Next: inspect hmotion.hold_pose facing/yaw handling, or rotate the rig after hold (rig.rotation_euler z) and check bone world matrices.
