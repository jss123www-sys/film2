# Object library (film2) — reuse as a STARTING POINT, always upgrade
Levi's rule (11.12.2026): every object we build is kept here so the next video starts from it, but the next video must make it
more detailed and better-looking (more parts, finer textures, better shape). Never reuse an object as-is.

| Object | Where the code is | Notes / what to upgrade next time |
|---|---|---|
| Microwave (case, enamel cavity, door with perforated mesh + glass, control panel with display and buttons, turntable on roller ring, magnetron with fins + antenna, waveguide + mica cover, transformer, capacitor, fan, wires, vents, feet, cord) | micro/scenes.py `microwave()` | cutaway via `open_side`/`slide`; `cage_glow` lights walls + mesh. Next: real hinges, latch hooks, door choke groove, printed labels |
| Fork (flat stainless, 4 tines) | micro/scenes.py `fork(L)` | next: slight bend up of the tines, tapered tine tips, engraved pattern |
| Spoon (bowl + flattened handle) | micro/scenes.py `spoon(L)` | origin = handle end, bowl at +0.82 L along +X |
| Crumpled foil ball | micro/scenes.py `crumple_ball()` | Voronoi + clouds displacement, edge bump |
| Electric arc / spark | micro/scenes.py `bolt()`, `bolt_fan()` | core emission 70 + violet halo, glow added in post |
| Wave ribbon (microwaves as amber light) | micro/scenes.py `wave_ribbon()`, `wave_tube()` | sine along any polyline, plane normal sets the wiggle plane |
| Water molecule | micro/scenes.py `molecule()` | red O, white H, 104.5-ish angle |
| Perforated metal shader | micro/scenes.py `perforated()` | real holes via alpha; APPLY the plane scale first or the holes are huge |
| Mashed potato plate with peas + carrots | micro/scenes.py `plate_with_food()` | |
| Bread slice, mould colony, toaster, cutting board, knife, towel, plate | bread/scenes.py | |
| Phone, toilet, jeans leg, bacteria | phone/scenes.py | |
| Bar magnet, iron filings, maglev train + guideway | maglev/scenes_t.py | |


## Library rules (Levi, 14.12.2026)
1. Every part has a quality score 1-10 and a "what's missing" line, scored against real reference photos.
2. The library is a starting point, never the result: every video that uses a part must improve it, and the improved part is saved back here as v2, v3...
3. A part scored below 7 never goes into a video as is. Improve it first, then re-score.
4. Every Friday before Shabbat: improve the 3 weakest parts among the most used ones.
Scores below (14.12.2026) were given by eye against what the real object looks like; the ones marked * get a side-by-side check with reference photos before their next use.

| Part | Version | Score | What's missing | Code |
|---|---|---|---|---|
| Signature desk + lights + pine backdrop | v3 | 8 | wood grain repeats on wide shots; no small wear marks or scratches | knuckles/scenes.py `backdrop() desk() lights()`, caffeine wrapper |
| finish() anti-CG material pass | v1 | 8 | per-material presets (ceramic vs metal vs skin) instead of one pass | caffeine/scenes.py `finish()` |
| Human hand (rigged, skin, nails) | v4 | 7* | fingers a bit thick and toy-like; no veins or tendons on the back; fingerprint/palm lines missing | knuckles/scenes.py `hand() skin() nail_mat()` + assets/left.glb right.glb |
| X-ray hand | v1 | 7 | bones are simple tubes and spheres, no real carpal bones or bone shapes | knuckles SCN 13 |
| Joint cutaway (cartilage, fluid, gas bubble) | v2 | 6* | flat textures, no capsule fibres, bubble too clean; improve before reuse | knuckles/scenes.py `cutaway()` |
| Knit sleeve, ring, scratches | v1 | 6 | sleeve has no knit pattern up close; ring has no engraving | knuckles/scenes.py `sleeve() ring_on() scratches()` |
| Coffee mug (+ instancing) | v2 | 8 | no chips, no coffee rings or drips, all mugs same shape | caffeine/scenes.py `mug()` |
| Steam | v1 | 6 | thin and uniform; real steam curls and breaks up | caffeine/scenes.py `steam()` |
| Teaspoon with powder | v2 | 7 | powder heap too smooth, no loose grains on the table | caffeine/scenes.py `spoon() grains()` |
| Real heart (NIH CC0 mesh + region shader) | v3 | 8* | coronary vessels painted, not raised; no wet sheen variation; no pericardial fat volume | caffeine/scenes.py `heart_nih()`, assets/heart_nih_22787.stl |
| Stylised heart (metaball) | v1 | 4 | do not use; NIH heart replaces it | caffeine/scenes.py `heart()` |
| Heart monitor (ECG, BPM, flatline) | v2 | 7 | plain box, no buttons labels, cables or screen glare | caffeine/scenes.py `monitor()` |
| Protein shaker + kitchen counter | v1 | 6 | shaker lid and scale too simple, kitchen is a bare corner (few props) | caffeine/scenes.py `shaker() kitchen()` |
| Energy can (no brand) + bar gauge | v1 | 6 | can has no rim detail or condensation; gauge looks like a UI widget | caffeine/scenes.py `can()`, SCN 10 |
| Beans, sugar cubes | v1 | 7 | beans lack the centre crease | caffeine/scenes.py `beans() sugar()` |
| Gas hob, burner, knob, spark, flame | v3 | 7* | burner cap lacks soot and heat tint; flame lacks blue inner cone detail | igniter/scenes2.py |
| Piezo lighter cutaway | v1 | 6* | internal hammer and crystal are simplified boxes | igniter/scenes2.py `lighter()` |
| Solar heater (collector, tank, stand, pipes, roof) | v3 | 7* | static shots in the video; pipes lack insulation wrap and clamps | solar/scenes2.py |
| City, houses, trees (solar) | v1 | 5 | trees blobby, houses plain boxes; improve before reuse | solar/scenes.py |
| Escalator (steps, tracks, sprockets, drive, mall) | v3 | 7* | step cleats and comb plate simplified; mall background thin | escal/scenes2.py, escal/scenes.py |
| Microwave and its parts | v2 | 7* | real hinges, latch hooks, door choke groove, printed labels | micro/scenes.py |
| Fork, spoon (micro) | v1 | 6 | tine bend, tapered tips, engraving | micro/scenes.py |
| Bread, mould, toaster, board, knife | v1 | 6* | not checked since; score again before use | bread/scenes.py |
| Phone, toilet, jeans, bacteria | v1 | 5* | not checked since; score again before use | phone/scenes.py |
| Bar magnet, filings, maglev train | v2 | 7* | not checked since; score again before use | maglev/scenes_t.py |
| Kitchen floor (grey porcelain, 3 mm grout, veining, wear) + kitchen base cabinets, chair, bin | v1 | 7 | no skirting board, cabinets plain fronts | fivesec/scenes.py `floor_mat() kitchen_floor() cabinets()` |
| Bread slice v2 (loaf outline, crust ring, crumb pores, chocolate layer) | v2 | 7 | crumb texture flat from far, crust edge too even | fivesec/scenes.py `bread_slice()` |
| Bologna slice (flattened sphere, fat specks, red casing) | v1 | 7 | slightly glossy-plastic in close-up | fivesec/scenes.py `bologna()` |
| Germs v2 (rods, cocci chains, wriggle) | v2 | 6 | stylised, read as sprinkles from far; add slime film and size variation | fivesec/scenes.py `germ_lawn()` |
| Stopwatch with LCD digits | v1 | 6 | no buttons detail, no glass | fivesec/scenes.py `stopwatch()` |
| Lab bench, gloved hand holding a pipette (pinch_at) | v1 | 7 | glove has no wrinkles at the knuckles | fivesec/scenes.py `lab_bench() pipette() glove_mat() pinch_at()` |
| Carpet (hair particles) | v1 | 7 | one colour, no backing visible at the edge | fivesec/scenes.py `carpet()` |
| Desk calendar with flying pages | v1 | 6 | pages too thick and plain | fivesec/scenes.py SCN 7 |
| Cover image generator | v1 | 8 | no automatic best-frame pick | common/cover.py |

Weekly upgrade candidates (most used and weakest): steam, joint cutaway, kitchen/shaker.

## Added 14.12.2026 (line B videos: igniter, solar heater, escalator, knuckles, caffeine)
How to reuse: `exec` the source file up to its `# ---- scenes ----` marker (see caffeine/scenes.py line 1-10, which pulls in knuckles/scenes.py
that way), then call the function. Every material already passes the "no shiny CG" finish() rule unless named in GLOSS_OK.

| Object / part | Where the code is | Call / notes |
|---|---|---|
| **Signature desk + lights** (wood planks, pine-green backdrop, key/fill/rim) | knuckles/scenes.py `backdrop() desk() lights()`; caffeine/scenes.py wraps them (darker-safe bump, front fill) | `desk(); lights(0.9)` |
| **finish() pass** (rough, no coat, spec 0.28, colour/dirt noise, real displacement) | caffeine/scenes.py `finish()` + `GLOSS_OK` | call last, before render |
| **Human hand, rigged** (left/right GLB, skin with pores/creases, nails with lunula, poses per joint) | knuckles/scenes.py `hand() skin() nail_mat()`, assets left.glb/right.glb + joints.json (webxr-input-profiles licence in assets) | `hand(side, pose_dict, loc, rot)`; `sleeve()/arm_sleeve()` adds a knit sleeve, `ring_on()` a ring, `scratches()` small cuts |
| **X-ray hand** (bones through translucent skin, red crack) | knuckles/scenes.py SCN 13 | best cover frame so far |
| **Joint cutaway** (cartilage, synovial fluid, gas bubble, capsule) | knuckles/scenes.py `cutaway()` | half-lathe with cap |
| X-ray film images on a light box | knuckles/assets xray_*.png + `plane_img()` | |
| Pop burst / ring / check mark / wiggle | knuckles/scenes.py `pop_burst() pop_ring() check3d() wiggle()` | accents on a word |
| Desk props set (pencil, notebook, mug, plant…) | knuckles/scenes.py `desk_props(skip=...)` | |
| **Coffee mug** (glazed ceramic, coffee surface, random pastel colour per instance) | caffeine/scenes.py `mug()` via `_mug_template()` collection instance | 100s of mugs cheaply (pyramid 105, wall 200) |
| Steam (volume, rising) | caffeine/scenes.py `steam()` | |
| 3D digits / text | caffeine/scenes.py `digits()` | emissive option |
| Teaspoon with powder heap | caffeine/scenes.py `spoon(fill=)` + `grains()` | |
| **Real human heart** (NIH 3D 3DPX-022787, CC0) with region shader: muscle, fat in grooves, red arteries, cream vessels, blue SVC | caffeine/scenes.py `heart_nih()` + `heart_nih_mat()`, asset caffeine/assets/heart_nih_22787.stl | `heart_nih(loc,scale,beat)`; tissue backdrop `tissue_bg()` |
| Stylised heart (metaball) | caffeine/scenes.py `heart()` | fallback |
| Heart-rate monitor (ECG trace, BPM digits, flatline) | caffeine/scenes.py `monitor(loc,u)` | flat from u 0.745 |
| Protein shaker, kitchen counter, tub, dumbbells | caffeine/scenes.py `shaker() kitchen()` | |
| Energy can (no brand) + level gauge | caffeine/scenes.py `can()`, SCN 10 bar gauge | |
| Coffee beans, sugar cubes scatter | caffeine/scenes.py `beans() sugar()` | |
| Gas hob, burner, grate, knob, electrode spark, flame | igniter/scenes2.py `hob() burner() grate() knob() spark() flame()` | |
| Piezo lighter (cutaway), Curie bench | igniter/scenes2.py `lighter() curie_bench()` | |
| Solar water heater: collector, tank (cutaway, stratified water), stand, pipes, roof | solar/scenes2.py `collector() tank() stand() pipes() roof() heater()` | city/houses/trees in solar/scenes.py |
| Escalator: steps, tracks, sprockets, drive unit, mall | escal/scenes2.py `steps2() tracks2() drive_unit() build()`; mall in escal/scenes.py | |
| **Cover image** (1080x1920 title in the safe zone, channel style) | common/cover.py | `python3 common/cover.py still.jpg out.jpg "line1|line2" cy` |

## עדכון 14.12 (חוק 5 השניות, סרטון מלא)
| חלק | גרסה | ציון | מה חסר | קוד |
|---|---|---|---|---|
| חיידקים על משטח (germ_lawn) | v3 | 7 | צבע ירוק-פסטל עדיין אחיד; להוסיף גוונים וצל מגע | fivesec/scenes.py |
| צלילה עמוקה "Powers of Ten" (רצפה→גרגירים→חיידקים, בלי קאט) | v1 | 8 | השלב האמצעי (גרגירים) קצר; אפשר שכבת סדק באריח | fivesec/scenes.py, סצנה 4 (סקלת עולם M=D0/dist) |
| שעון עצר | v2 | 7 | ספרות בגופן מכני | fivesec/scenes.py |
| לוח שנה עם דפים עפים | v2 | 7 | דפים חוזרים קצת; לגוון זווית | fivesec/scenes.py |

## Street set (manhole video, 23.12.2026) — code in manhole/kit.py + manhole/scenes4.py
| Part | Version | Score | What's missing | Code / files |
|---|---|---|---|---|
| Cast-iron manhole lid, round/square/triangular, worn, embossed Hebrew text (RTL checked from above) | v1 | 6 | no real photo reference; text is DejaVu not cast lettering; rust is procedural | kit.py `cover_w() cover_sqw() ironW()` |
| Israeli apartment facade (balconies, shutters, AC, solar boiler) | v1 | 5 | flat plaster, no cornices or real window frames | kit.py `facade()` |
| Parked car | v2 | 4 | still toy-like; needs a real car model (none in Poly Haven) | kit.py `pcar()` |
| Street: asphalt/patches, curb, brick sidewalk, zebra, red curb paint | v2 | 6 | real textures from library, no puddles/oil stains | kit.py `street_bg()` |
| Library glTF import + textures helper | v1 | 7 | | kit.py `asset() imgtex() worldW()` |
| Poly Haven CC0 pack (hydrant, street lamps, bins, bench, shrubs, barriers, asphalt, pavements, plaster, rust, 8 HDRIs 1k) | v1 | - | trees too heavy (46-958 MB) so skipped | library/assets/street/ (MANIFEST.tsv, MANIFEST2.tsv), library/tools/fetch_polyhaven.py fetch_ph2.py |
| Shekel coin (gold ring, silver centre, rim, engraved sign) and vending machine | v1 | 5 | coin engraving simplified; machine front plain | scenes4.py SCN 30 |
| Hi-vis worker with manhole hook (mocap pick-up clip, Child-of hook) | v1 | 5 | clip is a generic pick-up, hook pose hand-placed | scenes4.py `worker_shot()` |
| Two carts, square vs round wheels (bounce computed) | v1 | 6 | simple boxes | scenes4.py SCN 31 |
