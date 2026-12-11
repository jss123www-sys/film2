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
