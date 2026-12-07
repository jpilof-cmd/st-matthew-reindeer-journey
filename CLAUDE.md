# Project principles: St. Matthew: A Reindeer's Journey

## Student data: none, ever
This project has no desire to save student data of any kind. Collecting it is not the point of the game.

- The game must never send, store, log or track student information on any server, database, analytics service or third-party tool.
- Do not add accounts, sign-ins, cloud saves, analytics, telemetry, ad networks or tracking pixels.
- Students give a first name or nickname only, and only so they can label their own results code. Never ask for full names, emails, ages, school IDs, photos, voice or location.
- Progress stays on the student's own device (browser storage), and only for play.
- Classroom results travel as a code the student hands in through the school's own tools. The teacher dashboard reads codes only on the teacher's device.
- Any new feature that would touch student data must be rejected or redesigned so that no data leaves the device.

The project owner works in data governance and cyber defense. This "no student data" design is a deliberate commitment and a selling point for schools (it avoids COPPA and FERPA data-collection concerns). Keep the lesson guide's privacy section accurate whenever features change.

## Other standing decisions
- Real geography of St. Matthew Island, Alaska, built from OpenStreetMap coastline and real elevation data (the owner chose the fully real shape over the early map tracing); no predators, true to the real island. Wildlife is scenery only.
- The LORAN station appears staffed in 1945-46 and as ruins afterwards; its exact site is not published, so it is labelled approximate.
- Game modes: Steward (default; autumn rut grazing sets calving, rested lichen regrows faster, a careful player can carry the herd through the record 1963-64 winter) and History (follows the real boom, the 1963-64 crash and the dying out). Keep the simulated outcomes in README.md current after any balance change.
- Look (changed by the owner from watercolour): realistic colours seen as a 1960s-70s colour wildlife documentary on 16mm film: true-to-life tundra, sea and sky, film grain and flicker, TV scanlines, documentary title cards, dark 1970s TV-style menus (Jost/Futura-style type). Detail is "as high as the browser allows", with High/Medium/Low settings and an automatic step-down on slow devices. All film effects can be switched off in Settings.
- Audience: all ages, with a gentle/realistic setting; classroom mode for grades 3-8, aligned to NGSS; target devices are Chromebooks and tablets.
- Build: edit `src/game.template.html`, then run `python3 build.py` to produce `index.html`. Terrain data: `tools/fetch_sources.py` then `tools/terrain_real.py`.
