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
