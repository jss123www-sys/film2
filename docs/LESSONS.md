# LESSONS (film2) — added 11.12.2026, bread-mold + phone-in-toilet films
- Multi-angle coverage: camera() wrapper splits shots of 3 s or more into ~1.6 s segments with 2-4 setups (bread/film.py SETUPS). Check new angles on stills first.
- Flicker: no 1.5 s jump punch-ins. Use one slow continuous push-in, plus 2-3 frame averaging on fine-hair shots. Verify with the frame-diff alternation test.
- Toaster black band: the slot plate was wider than the slice. Inserts = object size + ~0.08 per side, and thin.
- Crumb shader: noise-warped SMOOTH_F1 Voronoi + fine noise bump; spores icosphere subdivision 2 or more.
- Ceramic albedo ~0.5. Phone screen far shots: colony dots (smudges rejected). Plume: green droplets.
- Micro world: capsule rods with ~110 pili, staph clusters of 4-8, strep chains, pixel-floor glow fading with distance.
- Jeans side view: belt radius outside the hip; fold displacement ~0.55 so seams stay on the surface.
- Narration: one ElevenLabs take; the generation result already has word times; EDL and captions from those times.
- Follow card: (OLD, replaced 12.12.2026 — no arrow now) see the follow-card rule below.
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
- rice/lib.py box() runs transform_apply with location baked in: never move or rotate a box() object afterwards (the fan blades flew out of the microwave and floated in the sky). Create it at (0,0,0), then set location/rotation.
- Strict review found what a quick look missed: dark sticks floating above the table (the blades), a towel whose checker was at world scale 6 (read as a glowing white sheet), a cell pattern on the foil (voronoi displace), burnt white plate/floor in the lit cavity, a burnt spark core hiding the fork tines. Always look at full-size frames region by region, and ray-cast from the camera to identify any stray object.
- Close-ups of sparks: halo radius x2.6 and emission ~2, core ~38; charges 0.05 and emission 4.5. Bigger values turn arcs into white worms.
- micro-still join force-pushed one branch, so two parallel still runs overwrote each other. Each run now pushes micro-still-<run_number>.
- The first compose hung 18 min in apt with no output: use DEBIAN_FRONTEND=noninteractive, timeout around apt, and a job timeout.
- Post-mortem, microwave fork (line B, autonomous): 7.5 h end to end (script pick 13:47 to final 20:12 UTC). Biggest losses: sample v1 (1 h) rendered before the strict still review, and the first narration take (412 credits) made before counting words. Order next time: count words -> one take; all 12 stills at full res + strict review -> sample -> full.
- Caption grouping: keep spoken numbers together ("שתים עשרה") and never show a caption for words that belong to the follow card window.

## Motion law (Levi, 12.12.2026, after the microwave-fork video)
- Feedback: too much "still picture with words", needs much more animation and movement. Standing rule for every video.
- Every shot needs real object/character animation that tells the beat (fork sliding into the food, plate turning, panel lifting, charge flowing along the fork, foil being crumpled, wave hitting the mesh and bouncing back, door closing). Camera drift, glow flicker, wave phase or captions alone do not count.
- Before building: an animation list per shot (what moves, from where to where, when).
- Self-review: per shot compare 3 frames (start/middle/end); near-identical frames = fail. Stills cannot show motion, so this check happens on the sample and the full video.
- Why my review missed it: I checked single stills and single sample frames for looks and defects only.

## 12.12.2026 (line B, solar + igniter)
- Levi's rule: while a full video renders, the line already prepares the next one (script, fact check, narration, then stills) so its render starts the moment the runners are free after his approval. Never sit idle during a render.
- Estimate full-render time from real job durations, not from one fast job: 10 frames at RES 75 / 64 samples took 17-40 min per job (avg ~27) on a runner, and only 20 jobs run at once on this account. Two ~850-frame films in parallel = ~4 h. Tell Levi the moment the estimate slips.
- References first: Israeli roofs use upright tanks (midrag poll: ~90% of installers prefer them); collectors are blue-black absorbers in silver aluminium frames, not orange.
- Blending blue->orange in RGB passes through purple. Blend through a warm white instead.
- lathe() does not set bpy.context.object: assign its return value.
- Remove the stage's loose scale props (pencil, coin, pins...) in every set, they read as stray objects.
- Close-up scenes: big stage pools + point lights near a white/translucent part burn it to pure white. Lower light energy and albedo for macro shots, and keep the electrode/ceramic white around 0.5.
- Gas flames: many small blue cones (outer + pale inner) leaning out and up from each port, not stretched spheres.
- Hinged lids that open toward the camera fill the frame with a blurred wall; lift the lid up and away out of frame instead.
- Channel name is now "the.dan.studio" exactly (lowercase, with dots; hashtag #thedanstudio), set by Levi 12.12.2026. The old name "מחוץ לקופסה" was spelled with ה, never "קופסא". Grep captions, title/follow cards, descriptions, pinned comments and scripts for "קופסא" before every delivery.
- Never promise "in the next video" / a named upcoming topic unless that exact video is finished and is the very next upload. End on a loop or a question instead.
- Narration is always ElevenLabs "EILAI - FRIENDLY" (voice_id 5ZuCTWWvxNUUVgzchR0n) on model eleven_v4, one take. Check both voice and model before generating, and read the model back from the flow (creative_get_flow shows model_id) before mixing.
- Before suggesting topics, check what the channel already made and what line A is making now (repo folders, coordinator, memory), so Levi never picks a repeat. Zipper (5.12) and fingerprint sensor (line A, 12.12) are taken.
- Follow card: no arrow. A follow button pops in under the card (grows past full size and settles, soft shadow), then a rounded check draws itself and the button turns grey. Card and button sit mid-frame (y ~1040-1440), out of the bottom UI band.
- Pre-delivery checklist, at every stage (script, stills, sample, full): facts in 2+ sources and in scope; no "next video" promise; channel the.dan.studio, spelling and grammar; voice EILAI - FRIENDLY + eleven_v4; transcribe the narration and compare word by word, screen for words that could sound rude; follow card = button only; all visual rules (realism, warm colours, proportions, motion in every shot, scene change every 5-10 s); SFX under the narration; ask "what will Levi say is wrong?" and fix it first. Report the checks in one line with each delivery.
- Topics can be anything, not only devices (like the elevator or the camera videos). Never two videos in a row on the same theme (two phone topics, two cooling topics, two food topics), and alternate build videos with how-it-works videos across both lines. Planned order from 13.12: escalator (B), speaker build (A), 5-second rule (B), fridge build (A), overnight 100% charging (B), AC build (A), Israeli tap water (B), microwave cold middle (A).

## Pace: one video at a time per line (Levi, 13.12.2026)
- Per line/account only ONE full video renders at a time, and only after everything is approved. Never start two full renders together again (solar + igniter ran together; that was the last time).
- While a full render runs, prepare only the NEXT single video: script, stills, 10-second sample. Its full render starts only when the line is free.
- Never work on several future videos at once (no script for video 5 while video 1 renders) unless Levi says so.
- Script principle (build and how-it-works): don't name the end result in the first line; open with a mystery or a relatable situation, give a reason for every step, reveal at the end.

## Research decisions (Levi, 13.12.2026)
1. Stills and 10-second samples render at 16 samples (+ adaptive 0.05, min 8). Final video stays at 32 samples until Levi says otherwise.
2. The 25%-resolution full-motion check only where it saves time overall (complex videos with many moving scenes). Never a mandatory extra step.
3. Opening with a common misconception, then breaking it: try on some videos, not all, and tell Levi which ones used it.
4. Highlight on screen exactly the part the narrator names (glow/outline at that moment): try on some videos, not all, and tell Levi which ones used it.
5. Keep one rule per topic: no "next video" teaser, follow card = button only (no arrow), pine-green table set, channel name the.dan.studio, voice EILAI - FRIENDLY on eleven_v4.

## Narration words are Levi's (13.12.2026)
- Never change a word of approved narration without asking him first. A mispronounced word is fixed by spelling it differently for the voice only (niqqud, a vowel letter, a hyphen); the on-screen caption keeps the original word.
- If no spelling works, ask him: keep the word as is, or a replacement word (give the options). Until he answers, keep both narration versions ready (audio + words.json); a narration swap needs only a new compose, no 3D re-render.
- Escalator, line 12: "מתקן שעשועים" was replaced with "אטרקציה" without asking. That broke this rule. A version with the original word is kept for him to choose.

## Escalator feedback (Levi, 13.12.2026) - applies to every video, both lines
- Hebrew must be correct everyday Hebrew: "מתקפלות" not "נקפלות". Check every hook/script word before voicing.
- Misconception hook #6 read as flat. Bring several hooks with a real curiosity gap; he picks.
- Whatever the narrator names is seen clearly at that moment: close, good angle, centred, obvious what we look at.
- Camera motion was poor (drifting lerps, subject sliding off-centre, braces in front). One eased move per shot, target locked on the named part, subject centred like Zack D. Films, 2-4 s shots, scale bridges by push-in.
- Zero effort for the viewer: clean/dark/blurred background, nothing to hunt for.
- No channel-name tag at the start of any video.
- Hebrew language check on EVERY line before voicing (Levi 13.12.2026): gender agreement ("מדרגות נעות עובדות", feminine plural), verb forms, word choice, everyday usage. Part of the pre-delivery checklist; report it in the checklist line.
- Endings (Levi 13.12.2026): the last line answers or calls back to the hook. Never end on an unrelated fact (solar ended on the 1980s law + 85%, igniter on Pierre Curie). Side facts go in the middle or out.
- Structure (Levi 13.12.2026): hook -> action -> end on the payoff of the same action (igniter: open on the click, end on the click), so the viewer feels he understood something and got something. A related striking fact can end a video if it fits the topic (solar: law + 85% kept as the ending, his choice). Unrelated trivia (Curie) never ends a video.
- Keep the narrator's address consistent: plural (בואו / תסתכלו / תשמעו) across the whole script.
- Lighting shows the details (Levi 13.12.2026): no blown-out bright areas (boxes washed white) and no dark hidden parts; check each still's histogram + full-size crop of the named part. Smooth eased camera; the things around the subject move too. In mechanism videos it must be obvious what each part does (motor turns the sprocket -> chain pulls steps -> steps flatten at the ends): show the motion clearly, slow enough to follow, with the moving part lit and centred.
- Kid-level words (Levi 13.12.2026): write so a 10-12 year old gets it with zero effort; much of the audience is young. Any term a kid may not know is replaced by a plain word, or named and shown on screen the instant it is said (label + highlight). Line B: קולט -> "הלוחות השחורים"; מוט קרמי -> "מקל לבן קטן"; מתח -> "חשמל חזק"; גביש -> "אבן קטנה מיוחדת" shown on screen; מסרק -> "החלק עם השיניים בסוף המדרגות".
- "Camera motion" means cinematography + editing (Levi 13.12.2026, 17:10). Wrong: one long shot that drifts slowly left, then right, then in, then out. Right: each shot has ONE purposeful eased move (track a moving part so it stays centred, push in on the part being named, pull out/crane to link cause to effect, orbit <=30 deg to show depth), and a real CUT to a new angle when new information needs it. Every shot and every cut gets a written reason (what it reveals). Cut rules (30-degree rule, Murch, motionarray): change angle >=30-45 deg or shot size about 2x, never a small change (reads as a jump cut); cut on action (on a moving part); keep screen direction (steps always rise to the right in side views); each cut only when it adds information. Plan a shot list with type, move, duration and reason per shot BEFORE stills; Levi sees it with the script.
- Pre-send gate (13.12.2026): every stills sheet / sample / final passes the 20-item checklist (/mnt/project-files/research/צ'קליסט-לפני-שליחה-ללוי.md) and a viewer test (fresh subagent, sheet + narration only, reports confusions) before Levi sees it. Fix every confusion. Recurring fixes: show the named part whole and alone (move it out from between other parts), glow + label it, show the action itself (sides flying off, hammer flash), thin jagged sparks not thick glowing tubes, give lone objects their context (bike wheel, stove around a knob), real blurred backgrounds (mall, kitchen, city roofs) never a flat colour.

## 13.12.2026 – always something moving + clear props
- While the narrator talks, something on screen always moves (camera move, glow pulse, light sweep, flow arrows). No frozen frame anywhere, including holds and the follow card.
- The hook line shows once: as the big title on top, never also as the bottom caption at the same moment.
- Props must read as what they are at a glance: a spark electrode is glossy porcelain with ridges, a steel nut and a bright steel tip bent to the burner; a plain white cylinder with a thin wire reads as a candle.

## 13.12.2026 – scene build time
- Profile before blaming the renderer: the solar city spent 87 s of a 115 s frame BUILDING the scene (1000+ bpy.ops primitives at ~60 ms each, slower as the scene grows). common/fastprims.py builds the same meshes with bmesh: 174 s -> 10 s per frame, identical image. Every scenes2.py now execs it right after the shared head.

## 13.12.2026 – one final file
- Since the follow card has no arrow, the TikTok and Instagram/YouTube renders are identical (video md5 equal). Compose makes ONE final file for every platform; never deliver two versions.

## Stale matrices after fast prims (14.12.2026)
- fastprims (bmesh) sets location only; matrix_world stays identity until a depsgraph update. Any code that measures o.matrix_world (bound boxes, "top of the step") right after building reads garbage. The escalator end shot aimed its camera at empty air and the full render showed only a shop shelf.
- Rule: call bpy.context.view_layer.update() before any matrix_world measurement, and after a speed-up change re-render one frame of EVERY shot locally and compare to the approved stills before a full render.

## No "still image + slow drift" shots (Levi, 14.12.2026)
- Solar heater was the example: same static picture while the narrator talks, camera creeps one way, maybe zooms, then a sudden cut. He called it unprofessional and boring.
- Every shot: something in the frame moves because of what is being said (part turns, water flows, arrow grows, cover opens), the camera follows that motion on purpose, and no stretch over 3 s without a new event. Shot list gets a "what moves in frame" column; a blank cell rejects the shot. Cuts land on motion (match cut), never a jump from a static frame.

## Exit sign stills rejected (20.12, Levi) — root causes and rules
- "Copy 1:1" = match what is ON SCREEN at each second of the original (same objects, actions, framing, cut points), rebuilt in OUR style (our desk, our backdrop) with much better graphics, shadows, depth, texture, small details and correct sizes. It does NOT mean "same idea, simplified".
- I wrote shots from a text paraphrase, never from frames of the original. RULE: before any scene code, get the original's frames (or a second-by-second shot list) and map every shot to its timestamp. If frames can't be had (YouTube blocked in the sandbox, VideoDB free uploads used up), ask for them; do not invent shots.
- Result was plastic-smooth props and bare rooms. RULE per prop: matte material with wear (scratches, dust, edge wear, fingerprints), real-world size and a lived-in set (clutter, cables, shelves, floor texture), never a lone object in an empty room.
- Macro scenes (atoms, electrons) were flat spheres. RULE: for any microscopic scene collect real reference imagery first, add depth layers, grain/crystal structure, caustics/glow falloff, shallow DOF.
- Process bug: a Python slice-by-marker edit duplicated code and silently used stale definitions, so fixes did nothing for 3 rounds. RULE: after any scripted edit, grep that each def/marker exists once; debug rendering locally (pip install bpy==5.3.0 works here) instead of cycling GitHub runs.

- (20.12, Levi, 2nd correction) "1:1" = keep the ORIGINAL'S IDEAS AND BEATS, not its literal look. Always use OUR fixed pine-green studio backdrop and OUR wooden desk full of props; never a new wall/table. I built a blue wall and a table of my own: a miss that checking against the skill's set rules before round 1 would have caught. Rule: first line of every scene file = our `backdrop()` + `desk()`; no new rooms.
- Text on screen must be Hebrew and drawn in mux (PIL/RAQM), never English and never Blender fonts ("YEAR 2" was a miss). Rule: grep every scene for any Latin text before the first still.
- Volume comes from light: tall soft rim strips beside glass, a back rim light, sun through blinds for shadows, exposure -1.0. Flat pastel = overlit.

## Exit sign: powder filled the tube (20.12, sample feedback)
- Mistake: I drew the phosphor as a solid orange column filling the tube. Root cause: I built from the paraphrased shot list instead of the physics. A tritium tube is a sealed glass tube with tritium gas and only a THIN phosphor film (zinc sulfide) on the inner wall; the glow comes from that film. The original also shows the powder falling inside and sticking to the wall.
- Rule: before modelling a scientific object, write 2 lines of how it really is built (what is solid, what is empty, what glows) and check the model against them. A thin film = patchy see-through coating, never a filled volume.
- Also: the first seconds must never be static. Split a long shot into a moving wide plus a close-up cut (pour2/lamp2 here); a push or orbit in every shot.

## Script rule: tell a story a 6th grader follows (Levi 20.12 22:13)
- Introduce every name, say what happened and WHY at each step, never leave a fact unexplained, and the hook must be answered inside the video. Visuals show each story step (object per step), not a lecture.

## Stills rule: write the script line next to each still (Levi 20.12 23:19)
- Every still sent for approval is captioned with the exact script line it belongs to (Hebrew, on the contact sheet), so he can judge without knowing the script.
- Levi's repeated complaint: scenes too basic/simple (plain window, circle moon, bare street). Every scene needs real detail and realism: frames, reflections, props, depth; people figures not toy pawns.
- Moving elements (lines on a globe) must be built to move in the render (comets along arcs driven by the frame parameter), not static strokes; make the key location (America) face the camera.

## 21.12 (line B) - Levi's quality complaints
- Handshakes round 3 judged worst: blocky figures, floating shadowed envelope text, simple house. Always use humans/ characters, photo references per shot, printed-on text, matte real materials, more shots. Full list in docs/HANDOFF-B-RULES.md.
