# Reference code — a working mini studio (Three.js + @react-three/fiber + Remotion, TypeScript)
Tested: installs, type-checks, passes the checkers and renders the example video.

## Run it
1. Install Node.js (LTS) from nodejs.org.
2. Mac: double-click `render.command` (installs once, runs the checks, asks LIGHT: Lite / Full / Both, renders to `out/`).
   Any OS: `npm install` → `npm run gates` → `npm run still` (one frame, Lite) / `npm run still:full` → `npm run preview` / `npm run preview:full`.
   Windows: set the light with `set REMOTION_LOOK=full` before the npx command.
3. Edit live: `npm run studio`.
Rendering happens on your own computer (fast). Don't render on a cloud machine.

## Make your own video
Copy `src/videos/01_example` to `src/videos/02_my_story`, then edit:
timeline.ts (words + shots; generated from your voice with `src/engine/tools/timeline.py`), stage.ts (who stands where),
takes.ts (camera), set.tsx (which sets/props), look.ts (story mood). Then run render.command and pick it.

| path | what |
|---|---|
| src/engine/chars/charparts.ts | 20 characters (LOOKS, SHAPES), body parts, faces, 16 expressions |
| src/engine/chars/rig.tsx | character rig: poses, walk, grips (cart handle), carrying, gaze, mouth |
| src/engine/kits/grocery/store.tsx | grocery interior + shop front + shopping cart + extras |
| src/engine/kits/downtown/* | 1930s street block (28 shops), cars, parking meters, street clock |
| src/engine/look/draw.ts | procedural textures (brick, tiles, wallpaper, signs, labels, coins, clock…) |
| src/engine/look/look.ts, premium.ts, ink.ts | Premium light + colour (Lite): sun shadows over the whole frame, grade, sunsets, AO (off on faces), outlines |
| src/engine/chars_full/* | Full light: sun-following ball face shading, brush line weight, wedge brows, black glasses (swapped in when REMOTION_LOOK=full) |
| src/engine/render/Video.tsx | Render: lights, post chain (AO > bloom > ink > lens > tone > colour > grade > grain), captions |
| src/engine/core/* | clock (shots/words → frames), staging (paths, cars, seats, auto-gaze) |
| src/engine/camera/* | framing solver + continuous camera "takes" |
| src/engine/check/* | logic checker, framing checker, hard gates |
| src/engine/tools/* | timeline.py (voice words → timeline), sheet.py (contact sheets), align.py, sbs.py |

Light tiers: see `../references/08_PREMIUM_LIGHT.md`.

## Kit kampung / SPBU (v2.1)
| path | what |
|---|---|
| src/engine/kits/spbu/spbu.tsx | KampungWorld, SpbuWorld, Pump, Scooter, PoliceCar, Can, Doc, Cable, GudangInside, Warung, Bengkel |
| src/engine/kits/spbu/spbuData.ts | layout (ZONES), solids for the checkers, SCOOTER footprint, seatOnScooter, fmtRp / fmtL, pumpShow |
| src/engine/tools/analyze_reference.py | measure a reference video: contact sheets, cuts, loudness, caption OCR (`npm run analyze -- video.mp4`) |
| src/videos/02_ojol_telat | fictional example in Indonesian (12 shots, ~47 s); `npm run gates:ojol` |
Note: the 3D kit was type-checked and the logic checker was run, but a full render needs your machine (GPU + `npm install`).

## Factory (v2.2)
| path | what |
|---|---|
| factory/factory.py | new / lint / build / check / render / report for many episodes (`npm run factory -- <command>`) |
| factory/episodes/*.json | one spec per episode (the only thing you edit); `_new.json` = skeleton |
| factory/styles.json, profiles.json, blocklist.json, ideas.json, registry.json | narration styles with beat skeletons, tempo per language, reference blocklist, idea seeds, built-episode registry |
| src/videos/02..06 | generated example episodes (kampung / pasar / spbu themes, 5 styles); 04-06 are drafts awaiting script approval |

## v2.3: 19 dimensi
| path | what |
|---|---|
| src/engine/tools/analyze_deep.py | measure a reference on 19 dimensions (cuts, camera per second, sharpness, colour, audio, captions, composition proxy) |
| src/engine/tools/profile_from_reference.py | build a numeric style profile (p10/median/p90) from analysed references |
| src/engine/tools/qa_render.py | quality gate for a finished render (1080x1920, sharpness, loudness, caption, rhythm) |
| factory/style_profiles.json | measured profiles hard_cut / mixed / continuous + `_mandatory` thresholds |
| Video.tsx extras | OVERLAYS (chip/callout/counter/bar), HILITE (yellow caption words), SFX, HD_STRICT, whip/flash transitions |
| public/sfx | synthetic starter SFX (whoosh, hit, pop, tick, riser, ding, stamp): replace with licensed SFX for release |
