# Saltglass

An original hidden-object mystery for iPhone (installable web app, offline, no accounts, ads, energy or waiting). Case 1: *Cold Glass*.

## Run
```
npm install
npm run dev        # local
npm run build      # type check, build to dist/, write the offline service worker
npm test           # case logic: 5,000 generated cases, each with exactly one culprit
```
Browser playthrough (needs Playwright): `npx vite preview --port 4173`, then `PART=case|replay|modes node tests/play.cjs <folder for screenshots>`.

`docs/` at the root of the repository is a copy of `dist/`, ready for GitHub Pages; refresh it after a build with `rm -rf ../docs && cp -r dist ../docs && touch ../docs/.nojekyll`.

## Where things are
| Path | Content |
|---|---|
| `src/text/en/` | every word in the game; a translation is a second folder with the same keys |
| `src/logic.ts` | culprit, traits and evidence for each playthrough |
| `src/search.ts`, `src/stage.ts` | hidden-object play, zoom, taps on the object mask |
| `src/labs/labs.ts` | the six lab examinations |
| `art/` | all pictures, modelled in Python with Blender (`bpy`) and rendered with Cycles |

## Pictures
Everything is modelled in code; no outside images. `pip install bpy pillow numpy scipy scikit-image shapely`, then in order:
```
python art/build_scene.py place <scene> <a|b>   # repeats until every object is large and visible enough
sh art/render_all.sh python; sh art/render_extra.sh python; sh art/render_portraits.sh python
python art/pack.py --sil                        # to public/
python art/verify.py                            # independent check: each object >= 24 px on its short side at max zoom, >= 35 % visible
```
Object sizes are real sizes in metres (`REAL` in `art/items.py`), with one scale per scene.

## Fonts
Federo, Alegreya Sans, Caveat (SIL Open Font License 1.1) and Special Elite (Apache License 2.0), subset to Latin.
