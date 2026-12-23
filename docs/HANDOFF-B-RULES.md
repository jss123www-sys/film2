# Line B - complete rules + state for a fresh session (21.12 ~00:05). READ THIS AND docs/HANDOFF-B.md, docs/LESSONS.md, docs/QUEUE-B-research.md FIRST.
## Who/where
- Channel the.dan.studio: Hebrew Blender-from-Python 3D explainer shorts. I am line B. Render ONLY in repo jss123www-sys/film2 (GitHub Actions), dev branch claude/great-clarke-h9jvqs. Never touch levimtrenk-jpg/bunker3d (line A) except the humans/ read Levi approved (done, copied to film2/humans/). No PR unless asked.
- Talk to Levi ONLY via send_message to the live coordinator session (session_01GfmpUSiKdxpL4u12EL8bSt unless told otherwise), in HEBREW only. Message no other session. His words arrive as cited author="user" tags.
- Commit trailers: Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> + Claude-Session link.
## Process
- Approval ladder: script -> stills (one per scene + one contact sheet) -> 10 s sample (narration, captions, SFX, follow pop-up common/follow_pop.py) -> full render. While Levi is awake never advance without his explicit yes. No uploads by me (others upload). With each video supply English title + description (+manual/YouTube items) as text.
- Max 2 videos at a time (one rendering, one in prep); up to 4 videos/day, 24/6 rendering, never idle. Fresh session per video (Levi approved 21.12). When queue ends propose topics (+3 hooks) from research files, avoiding line A topics.
- Do NOT redo fish, vest, acne. Facts need 2+ sources.
- One final file only (mp4 for all platforms).
- Stills: only send after self-review of EVERY still against real photo references passes. Write the script line next to each still ONLY when Levi has not seen that script recently (not always).
## Script rules
- Story a 6th grader follows: introduce every name, explain each step, hook is answered in the video. Narration at NORMAL pace (SP=1.0), calmer camera moves, fewer/slower frame changes. Actions synced to the narration words (light on when it says shine, off exactly on the word, etc.).
- Hebrew pronunciation: use niqqud in the TTS text for tricky words (e.g. שֶׁלֶט, זוֹהֵר); verify; no ears here, so have someone listen. Voice: ElevenLabs "EILAI - FRIENDLY" id 5ZuCTWWvxNUUVgzchR0n, model eleven_v4; speech result includes word timings (no STT); download needs the full signed fallback_download_url incl. response-content-disposition.
## Look rules (Levi, repeatedly)
- Realistic humans ALWAYS from humans/ (hload.load_character man/woman/boy/girl, mocap poses from humans/mocap), never blocky pawns. Photo reference per shot (real 1967 envelope, American suburban house, city square, post office, red carpet, Earth from space) and match shading/materials/micro-detail/real light.
- Matte, worn, real materials; NO glossy/plastic/toy-smooth look; many props and details, depth, reflections, frames; no clipping (objects passing through people); text must be printed ON surfaces (texture/decal, ink on paper), never floating or shadowed objects; all on-screen text Hebrew drawn in mux (never English, never Blender text).
- Home base: fixed pine-green studio backdrop + wooden desk full of props, but vary locations when the story needs it. More shots per script line where it helps (more frames/motion).
- Parts that look separate must be one believable object/action (e.g. funnel spout enters the tube, powder pours from it).
## Pipeline facts
- film.py (EDL/shots from words json) -> scenes.py (bpy, SCN/CT) -> mux.py (captions, labels, SFX, loudness). 15 fps render, 30 fps compose. Local stills: cd <video>; F=<frame> RES=40 SMP=12 OUT=x.png python3 film.py. Run at most 2 renders in parallel (memory; humans are heavy). Montage helper was in scratchpad (mont.py: PIL horizontal montage).
- GitHub render slot hack: exitsign workflows are copied OVER .github/workflows/fish-still/frames/compose.yml on the dev branch (new workflow files are not dispatchable until on main). For a new video, edit those YAMLs (working dir, files). Dispatch: gh api -X POST repos/jss123www-sys/film2/actions/workflows/fish-frames.yml/dispatches -f ref=claude/great-clarke-h9jvqs -f 'inputs[starts]=[0,10,..]' -f inputs[count]=10 -f inputs[res]=75 -f inputs[smp]=20; compose with inputs runs=<frames run id>, dur, branch. Fetch result branch: git fetch origin +refs/heads/<b>:refs/remotes/origin/<b>; raw link by commit SHA. Before merging the dev branch restore fish-* workflows (or push real ones to main only with permission).
- Humans for GitHub renders: man.blend/woman.blend are not in git; fetch them in the workflow from bunker3d branch humans-lib (public, anonymous).
- Blender 5.3 pitfalls: scene helper names in exitsign/scenes.py chain; sph() has no name arg; lerp tuples only (use wv for scalars); non-desk scenes call nodesk()+world(); earth texture needs lon+136 offset (see handshakes scenes).
## Pre-send checklist
1 script line synced to every visual beat; 2 realistic humans; 3 reference match per still; 4 no clipping, no floating text; 5 matte materials; 6 pronunciation (niqqud) ok; 7 hook answered; 8 follow pop-up present; 9 loudness -15 LUFS, TP<=-1.5, captions Hebrew; 10 English title/description ready; 11 frames count matches (no missing).
## State
- EXIT SIGN v3: re-voice committed (voice_v1.mp3 = niqqud take, old in *_old), film.py boundaries remapped, funnel/beam/halo done. Frames run 50696824897 (fish-frames.yml, 71 shards) was queued; when complete: dispatch fish-compose.yml runs=50696824897 dur=49 branch=exitsign-final3, fetch the branch, send exitsign.mp4 (+sheet) link to Levi with English text. Levi's note v2 was "almost perfect"; wanted more detail/frames/motion (partly done).
- HANDSHAKES: REBUILD in progress, round 3 was judged worst. Real humans wired (handshakes/scenes.py real_person) but facing away from camera (fix: hmotion.hold_pose re-faces; rotate rig after hold). Still to do: ink-printed envelope texture, realistic house/street/square/post office/red carpet/earth with references, more shots per line, workflow fetch of human blends. Script approved (handshakes/SCRIPT.md), voice voice_v1.mp3 (67.4 s; Levi finds it long, question open).
- Phone-charging script belongs to line A, not B.
- Queue after: (3) atoms name IBM 1989, (4) manhole round, (5) sun disappears, (6) mirror flips, (7) hair straightening. docs/STATUS.md not yet updated.

## Update 21.12 00:35 (fresh session, line B)
- EXIT SIGN v3 DONE: frames run 50696824897 ok, compose run 50701208440, branch exitsign-final3 (sha 57f530d), 47.1 s, -15.8 LUFS, TP -1.7, 0 missing frames. Link + English title/description sent to coordinator. Waiting for Levi's verdict; pronunciation (niqqud) still needs a human listener.
- HANDSHAKES progress: local Blender works now (pip install bpy 5.3.1 wheel; humans blends in /home/user/film2-out from bunker3d branch humans-lib). Local still: cd handshakes; F=<frame> RES=50 SMP=16 OUT=x.png HLIB=/home/user/film2-out python3 film.py (REALMAX=5 caps real humans per scene, memory).
- Done: facing fixed (hmotion.apply_bvh yaw=degrees(rz); rig rotation is ignored, yaw 0 faces -Y); street scene rebuilt (house2 clapboard/shingles/windows/porch, hair-particle grass: set normal_factor=L/4 not hair_length, mailbox2, sidewalk joints); envelope ink texture decal (env_tex.png, tex_plane helper); plaza windows framed; diag() people face the next in chain; post office windows/flag(flag_tex.png)/pendant lamps/grille.
- Still weak (not yet sent): red carpet scene (toy photographers, flat star, black upper backdrop), earth shot, plaza ground/sky, bg pawns, hydrant/trees, people still static idle poses (no handing gesture), nothing self-reviewed against real photo references. GitHub render needs the humans blends fetched in workflow.

## NEW FOLLOW CARD (Levi approved 21.12 02:20, replaces follow-button-v6; every new video in both lines; uploaded videos stay as is)
- Full spec now in film2: common/follow-card-v11/SPEC.md (copied from research/כרטיס-מעקב-חדש/follow-card-v11-FINAL.md), mockup v11-כרטיס-3-שלבים.jpg. Not readable from line B yet: get the file contents via the coordinator before implementing.
- Summary: mid-video card like the real profile (Dan drawing with red "+", the.dan.studio, line "כל יום מסבירים פה משהו חדש."), no white line; flat single-colour red "תעקבו" button, no gloss, only a soft dark shadow below; narrator says the line then "תעקבו", button pressed on that word, turns flat grey "עוקב" with a check, two sounds, gone after ~1.5 s.
- Use in handshakes and every next line B video (replaces common/follow_pop.py behaviour; checklist item 8).
- END LINE (Levi 21.12 02:29): last second of every new video shows "עוד N סרטונים כאלה בפרופיל" (N = real profile video count at upload; main chat supplies N). Details in common/follow-card-v11/SPEC.md. Checklist item.
- FOLLOW CARD v11 IMPLEMENTED as common/follow_card_v11.py (FollowCard.apply(im,t), SFX, endline(im,t_left,N)); avatar common/follow-card-v11/avatar.png (copied from bunker3d commit 2cc7f12 with Levi's approval 21.12); line audio common/follow_line_v11.mp3 (T_TAP 2.16 s). Contact sheet: python3 common/follow_card_v11.py out.jpg. NOT yet wired into handshakes/mux.py (still follow_pop v6): needs film.py to pause the narration for the 2.88 s line at 35-50% and mux to mix the line + SFX + endline.
- INSTAGRAM TRIAL VERSION (Levi 21.12 15:01, standing rule, every new video, starting with handshakes): besides the main video deliver a second file for Instagram with a DIFFERENT 2-3 s opening (other shot, other hook narration line, other cover); the rest identical; NEVER mirrored/flipped. Others upload both separately. Supply English title/description + cover for each. Pipeline: film.py/mux.py take an env OPENING=alt that swaps the first 2-3 s (shot + hook line + cover) and writes <name>_ig.mp4.
- ASSET LIBRARY RULE (Levi 21.12 15:23, from the next video): a unified asset library is merged to main in repo anim-engine; follow its docs/LIBRARY.md section "חובה בכל סרטון": lock the library item versions each video uses, and send back to the library queue any item improved (objects, humans, textures, motion recipes). Only CC0 or own assets go in; CMU mocap is for videos only (never into the library). anim-engine is outside film2 scope: ask the coordinator for the section text before the next video.

## NEW RULES from the next video (Levi approved 21.12 20:04; supersede older conflicting items, e.g. loudness)
1. Setting: table + green backdrop ONLY for objects that sit on a table; places / inside things = full real-size world. Realism at least at the level of the "דגם" channel (analysis: Duet project files research/רמת-ריאליזם-מתחרה-21.12.md, outside film2: ask coordinator for the text).
2. People = our realistic humans, never toy-like; hands with 5 fingers or no hand; same props across cuts, no morphing or artifacts.
3. Calm pacing: hard cuts between scales, push-ins, match cuts, NO effect transitions.
4. 3-6 SFX per video (whoosh/pop/riser/impact), light ambience, never dead silence; master -14 LUFS, peak -1 dBTP (replaces -15 LUFS / TP -1.5).
5. Part labels: black pill, yellow frame, yellow text.
6. Never the same topic twice with different numbers.
7. YouTube title = a search question; cover = 3-word hook; specific hashtags; after posting, the biggest drop-off point is the next fix.
- META-RULE (Levi): a rule (or skill text) must never stop me from doing something useful. If unsure, or something might help, ASK Levi (via the coordinator) instead of following the rule blindly or skipping the action.

## More rules (Levi approved 21.12 20:11; pacing item refines rule 3 above)
- PACING: a new shot about every 3-4 s (slightly faster than now, not overdone); every transition smooth and clear (match cut, push-in, cut on a word).
- PINNED COMMENTS: rotate types (two-camp debate, confession, challenge, guess among 2-3 options, extra fact + question); log the type per video; never "comment X" and never trivia + generic question.
- MUSIC TEST: line B's NEXT video only gets quiet background music: 15-20 dB under the voice, ducking under speech, never over key SFX, commercially safe license. Log as "ניסוי מוזיקה". All other videos stay without music. Compared to the median after 48 h. (Which video is "next" = the next line B video to render; confirm with the coordinator if handshakes or another.)

## SOUND DESIGN (Levi approved 21.12 20:11) - CANCELS the music test and REPLACES the "3-6 SFX" count
- NO background music in any video (music test cancelled).
- Sound design at the "דגם" channel level, like a pro editor, not simple clicks: every visible action gets its own fitting, realistic sound (material, size, distance), layered when it helps; sounds change with the scene.
- Volume follows the moment: quiet build, louder payoff, a beat of silence before the reveal.
- Ambience that fits the place, never dead silence.
- Transition sounds (whoosh, pop, riser, impact) only where they serve the cut, not a fixed list or count.
- Master -14 LUFS, peak -1 dBTP stays.

## Handshakes stills round 4 (22.12 ~01:45 IL) - NOT sent, self-review FAILED on several
- film.py now splits shots into ~3.5 s sub-shots (LIST=1 prints STILLS frames, 19 total); scenes.py camera() wrapper orbits per VAR env (VAR/NV set by film.py). Local render of all 19 at RES60 SMP24 took ~10 min with 2 parallel (memory limit: 3 parallel gets OOM-killed). contact_r4_a.jpg / contact_r4_b.jpg.
- PASS-ish: desk envelope shots (1-3), street (house/grass/human), plaza buildings, post office.
- FAIL (toy look, violates rules): USA map shot (toy pawns), growth rings (pawn blobs/dots), red carpet (toy photographers, flat star, black backdrop), earth (flat cartoon texture, no photo reference), network (abstract dots - acceptable as infographic? ask Levi), plaza far people are pawns, humans all static idle poses (no handing gesture).
- TODO next: replace pawns with real humans (cap REALMAX memory: use fewer, farther, or instance meshes), realistic red-carpet set (backdrop, photographers as humans with cameras), earth with real texture/atmosphere, handing gesture poses (mocap), then re-review each still vs references, then send sheet.

## CHARACTER MOTION + HANDS (Levi 22.12 13:10, after the apple video: figures frozen, hands distorted) - applies to handshakes and everything after
- NO frozen standing characters: real body animation (weight shift, head turns, breathing, gestures synced to the narration words). Static hold_pose idle is NOT acceptable any more: use mocap clips as motion (apply_bvh over a range, in_place or walking), blend/loop, retarget per beat.
- Hands: posed from references with correct fingers when pointing or holding; no twisted wrists; 5 fingers or no hand.
- AUTOMATIC PRE-RENDER CHECK: common/charcheck.py (run with CHARCHECK=1 [CCF=<frame>] NORENDER=1 F=<frame> python3 film.py): FAILS on static armatures (key bones move < 0.01 between frame 1 and CCF) and on wrist twist > 75 deg or finger chains != 5. Currently handshakes real_person (hold_pose) FAILS it by design -> must be replaced with animated clips before any sample/render. Run it on every scene before stills AND before the sample.
- PINNED COMMENT UPDATE (Levi 22.12 13:49): a pinned comment does NOT have to be a debate, and never a blunt "people split in two camps... which are you?" framing. Vary the types and keep it natural (still log the type per video).

## Approval rule update (Levi via coordinator, 23.12.2026 22:17 UTC)
- Line B may approve its own script, stills and 10-second sample. It stops at the 10 s sample: the FULL render still waits for Levi's explicit yes.
- Be stricter than Levi: more improvement rounds than the usual 4-5 per video before passing a stage; mark a stage done only when honestly good.
- When a 10 s sample is ready: send it to the coordinator as an attached file with an honest list of what is still weak, then go straight on to the next video's sample WITHOUT waiting for his answer. He later says per sample what to improve or whether to go to the full video.
- Order for line B: manhole and atoms name now, then handshakes (the people need real movement), then the mirror.
