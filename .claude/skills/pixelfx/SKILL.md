---
name: pixelfx
description: Pixel art effects and sprite animations for this pico2d game, from the pixelfx library (244 ready-made effects in fire, explosions, water, ice, lightning, sci-fi, melee, impacts, projectiles, spawn and death, arcane, holy, shadow, status, nature, weather, UI, pickups, transitions, critters, moves), pinned to a fixed commit. Find, recolor, bake to a sprite sheet (PNG+JSON in resource/fx) and play it in the game with fx_sheet.FxPlayer, or draft new effects with a render, look, refine loop. Use whenever the work needs VFX, game juice, a hit/landing/pickup/explosion effect, a sprite sheet animation, or better-looking pixel effects.
license: MIT
compatibility: Python 3 with pico2d, git, network on first setup (Node 22.12.0 is fetched into .tools/ if no Node 18+ is on PATH). ffmpeg optional (GIF/MP4 previews).
---

# pixelfx in this game

Adapted from the pixelfx skill (https://github.com/patch-gg/pixelfx, MIT, Copyright (c) 2026 Patch, Copyright (c) 2026 Hugo Duprez)
for this repository. The game is Python + pico2d, so effects reach the game as **baked sprite sheets**, never as JS.

Each pixelfx effect is one JS file, `src/fx/<category>/<name>.js`, drawing into a **color** buffer and a **light** buffer.
The method is Hugo Duprez's ([How to make (good) pixel art effects with Claude](https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude)):
code is clay, trust your eyes. Drafts you render, look at and refine make good effects; one-shot prompts don't.

## Rules for this repo

- **Pinned version only.** pixelfx lives in `.tools/pixelfx` (git-ignored) at the commit in `tools/pixelfx/pin.json`. Never
  `git clone` pixelfx elsewhere, never `npm i` it, never move the pin unless the user asks. Bump = edit `pin.json`, run setup, rebake.
- **Always go through `python tools/pixelfx/fx.py`** (run from the repo root). It sets up the checkout and Node on first use.
- **No Patch Pixel font.** `gallery/fonts/PatchPixel-Regular.woff2` is not MIT; setup deletes it. Don't restore it, don't run
  `build-gallery.mjs` or `serve.mjs`, don't copy any font from pixelfx into `resource/`.
- **Credits** are in `THIRD_PARTY_NOTICES.md`. If an effect file you bake or copy says at the top it adapts someone else's work
  (Hugo Duprez / Sprite Fusion, Hollow Crown) that is already covered; any *other* named source must be added there.
- No Patch publishing: the upstream skill's "Publish it on Patch" step is for browser games and doesn't apply here.
- Never recreate a specific existing game's sprites, characters or logos.

## Commands

```
python tools/pixelfx/fx.py setup                         # pinned checkout + Node (idempotent)
python tools/pixelfx/fx.py list frost                    # search ids, names, tags, descriptions
python tools/pixelfx/fx.py preview fire/torch [--opts JSON] [--seed N]
                                                         # -> .tools/pixelfx-out/<id>/contact.png  (open it with Read)
python tools/pixelfx/fx.py bake impacts/heavy-landing [--name NAME] [--opts JSON] [--seed N] [--fps N] [--shrink N] [--tint '#rrggbb' --tint-k K]
                                                         # -> resource/fx/<name>.png + .json  (commit these)
python tools/pixelfx/fx.py baked                         # what is already in resource/fx
python tools/pixelfx/fx.py new impacts/my-hit [--loop]   # new draft -> tools/pixelfx/custom/impacts/my-hit.js
python tools/pixelfx/fx.py tool check.mjs impacts/my-hit # any pixelfx node tool: render.mjs (--gif --mp4 --all), act.mjs, check.mjs, list.mjs
python tools/pixelfx/fx.py menu                          # numbered menu for humans
```

`bake` writes the options it used into `meta.pixelfx.source` of the JSON, so a sheet can always be rebaked identically.
Full catalog: `.tools/pixelfx/docs/CATALOG.md`. Authoring contract: `.tools/pixelfx/docs/AUTHORING.md`.
The untouched upstream skill is at `.tools/pixelfx/skills/pixelfx/SKILL.md` if you need its details.

## 1. Look for an existing effect first

`fx.py list <words>`, preview the candidates and **look at every contact sheet** before choosing. Most requests are an
existing effect with different options (`--opts` JSON):

- `palette`: main ramp, dark to bright, hex strings. `PAL` ramps in `.tools/pixelfx/src/core/color.js`: fire ember lava smoke
  dust ice water electric volt poison holy heal arcane shadow blood earth stone gold leaf wood metal bone neon cyber matrix
  candy night, or your own.
- `seed` for a different take, `flip` to face left, `angle` to rotate, `light` (0..1+) glow strength, plus the effect's own
  `meta.options` (read the top of its file).

**pixelfx is for effects only.** Characters, buildings and hazards are images in `resource/` (PixelLab art, see
`planning/pixellab/`); never draw them with pixelfx or with code. **This game is bright daytime pixel art** (blue sky, red
brick buildings, grey asphalt road `#7a7580`). **Match the 2px grid** of the box and boss art: play effects at scale 2
(`config.FX_SCALE`). If an effect is too big, bake it with `--shrink 2` (halves the sheet, keeping the most opaque pixel of
each 2x2 so thin rings survive) and still play at 2 — half the size, pixels still on the grid. Effects that act on a body
(`act.onBody`, e.g. `status/rage`) bake the pixelfx stand-in figure into the sheet: bake with `--no-actor`, and if the
effect draws a body itself (rage does), copy it into `tools/pixelfx/custom/` without the body (see `status/boss-rage`).
pixelfx defaults are tuned for dark scenes and glow is
baked as color with alpha, so on this background: prefer mid-to-light ramps (`stone`, `smoke`, `gold`, `holy`, `heal`, or
greys matched to the road), lower `light`, and avoid near-black ramp steps that read as dirt.
Smoke and dust particles (`P.SMOKE`, `st.dust` from the `stone` option) keep dark shading made for night scenes whatever
the palette; if they still read as dark smoke in the game, bake with `--tint '#d9c9ac' --tint-k 0.5` (mixes every
pixel toward that colour after baking, alpha unchanged, recorded in `meta.pixelfx.source.tint`).
The landing dust in the game (`config.LANDING_FX_SCALE = 2`):
`fx.py bake impacts/heavy-landing --shrink 2 --opts '{"palette":["#3a3740","#4f4b55","#65616c","#7a7580","#938e98","#b3aeb6","#d6d2d8"],"stone":"#5f5a64"}'`.

## 2. Put it in the game (pico2d)

`project/fx_sheet.py` plays a baked sheet. Coordinates are pico2d's (y up); `(x, y)` is where the effect's pivot
(`meta.pixelfx.pivot`, e.g. the feet) lands. World x by default (follows `camera`), `world=False` for screen/HUD effects.

```python
from fx_sheet import FxPlayer
game_world.add_object(FxPlayer('heavy-landing', box.x, box.y, scale=config.LANDING_FX_SCALE), game_world.LAYER_FX)
```

- In the box, use `box.spawn_fx(name, x, y)` (scale `config.FX_SCALE` = 2, faces the box, off when `config.EFFECTS` is False).
  Effects in the game now (`resource/fx/`, source and options in each JSON's `meta.pixelfx.source`):

  | name | from | when (`project/box.py`) |
  |---|---|---|
  | `jump-puff` | custom `impacts/jump-puff` | `Jump.enter` on a real jump (in a puddle: `puddle-splash`) |
  | `land-puff` | custom `impacts/land-puff` | `landing_fx`: landing faster than `LAND_FX_MIN_VY` |
  | `heavy-landing` | `impacts/heavy-landing`, shrink 2 | `landing_fx`: faster than `LANDING_FX_VY` |
  | `puddle-splash` | `water/splash`, shrink 2, blue, `stone: false` | landing on / jumping out of a puddle |
  | `puddle-ripples` | `water/ripples`, shrink 2, blue (loop) | `update_ripples`: follows the box while `in_puddle`, drawn under the box (`layer=LAYER_ITEM`) |
  | `feather-burst` | `holy/feather-burst`, shrink 2, pigeon greys | dashing pigeon hits (`hit()` returned True) |
  | `window-hit` | `impacts/blunt-hit`, shrink 2 | open window hits; boss attack hits the box; `hud.lose_life` (screen, scale 2) |
  | `sweep-dust` | custom `melee/boss-sweep` (no shrink, `--tint '#d9c9ac' --tint-k 0.5`): a gust bursting up in front of the body and curling over the head to the back, covering `SWEEP_ZONES` | boss sweep attack, at the boss's feet (`flip` when facing left) |
  | `slam-impact` | custom `impacts/boss-slam` (same tint): dust column covering `SLAM_ZONE` | boss slam strike, at the strike spot |
  | `slam-gust` | custom `impacts/boss-gust` (same tint): low wind racing one way along the floor, `SLAM_WIND_H` high | slam strike, played twice (one flipped) from the strike spot |
  | `slam-gust-left` / `slam-gust-right` | custom `impacts/boss-gust-wall` with `--opts '{"w":190,"h":140,"wall":-1}'` / `'{"w":40,"h":105,"wall":1}'` (same tint) | slam strike, at the left edges of `SLAM_WIND_WALLS` |
  | `pull-dust` | custom `impacts/pull-dust` (loop) | in front of the dustpan mouth while it pulls |
  | `boss-hit` | `impacts/crit-hit`, shrink 2, gold | box body slam lands on the boss (`box.py`) |
  | `boss-angry` | custom `status/boss-rage` (loop, `--no-actor`, rage without body/eyes/floor), `{"light": 0.4}` | boss `angry` at `ROAD_Y + BOSS_ANGRY_FX_DY` (removed when it ends) |
  | `boss-down` | `spawn/poof`, shrink 2, greys | boss HP reaches 0 |
  | `tape-sparkle` | `pickups/collect-burst`, shrink 2, tape gold palette, `light` 0.5 | `tape.py` `TapePickupFx`: tape reaches the head (screen coords, `TAPE_SPARKLE_DY`) |
  | `dizzy-stars` | `status/stunned` (loop, `--no-actor`), `light` 0.4 | `box.py` `DizzyFx`: stars + birds over the box while `Recover` (`DIZZY_FX_DY`) |

  Custom effects live in `tools/pixelfx/custom/` (played at scale 2, no shrink).
- One-shots remove themselves from `game_world` when done; loops play until you `game_world.remove_object` them.
- Pixel scale: play at 2 so effect pixels match the art (box is 106x84 on screen, 1 art px = 2 screen px); use
  `--shrink 2` at bake time for effects that would be too big. Keep the scale in `config.py` with the other numbers, as every tunable in this project lives there.
- `flip=True` mirrors directional effects (they face right).
- Sheets are cached per name (`fx_sheet.get_sheet`), loaded on first use.
- Hits with a body: an effect with an `act` has `meta.pixelfx.act` in its JSON (`windup`, `hits` with `t` and `freeze`).
  Play the game's own attack/landing pose `windup` seconds before, and at each hit pause updates for `freeze` seconds.
  The stock pixelfx character is **not** in baked sheets (they hold the effect alone).
- Add new tunables to `config.py`; follow the project's style (Korean comments, small classes with update/draw/get_bb/handle_collision).

**Verify in the game, not just the sheet**: run the game (`python project/main.py` from the repo root) or a short
script that calls `play_mode.init()`, triggers the effect, and captures the renderer (SDL_RenderReadPixels +
IMG_SavePNG) — then look at the screenshot.

## 3. Make a new one

Read `.tools/pixelfx/docs/AUTHORING.md` first (meta, `draw(p, t, o)` or `create(o)`, local coordinates, seamless loops,
ending empty, the painter API, the quality bar). Then:

1. **Say it in one line** with art direction: what, how it moves, palette, timing.
2. **Find references**: `fx.py list <words>`, read the 2–3 closest effect files in `.tools/pixelfx/src/fx/` and borrow
   techniques (`Particles`/`Bits` in `src/core/sim.js`, `p.disc` for translucent volumes, `cycle` for seamless loops).
3. **Draft** with `fx.py new <category>/<name>` (use an existing category). **Edit only the copy in
   `tools/pixelfx/custom/`** — it is synced into the checkout before every command; the checkout is git-ignored and
   throwaway. When the direction is open, make 3–5 different drafts and compare their contact sheets.
4. **Look, judge, fix**: `fx.py preview <id>` and open the contact sheet. Fix the worst thing, render again. Three rounds
   minimum. `fx.py tool render.mjs <id> --all` shows every frame; `--gif`/`--mp4` need ffmpeg.
5. **Check**: `fx.py tool check.mjs <id>` until it passes clean, then `fx.py bake <id>` and verify in the game.

| you see | fix |
|---|---|
| mush at 1x | fewer colors, a clear silhouette, one focal point, bigger shapes |
| speckle inside shapes | threshold noise less, quantize with `at()`, no noise on small shapes |
| floaty, no punch | fast in, slow out (`ease.outQuart`/`outExpo`), a 1–2 frame white hero frame, shorter total |
| stiff | vary every particle (size, speed, delay, life), add secondary motion |
| washed out | less glow (k 0.2–0.5), darker edge steps, white only for the hottest core |
| flat | light from one side: brighter top-left, darker bottom-right |
| checkerboard smoke | `SMOKE`/`VAPOUR`/`DUST` particles or `p.disc` |
| seam when a loop wraps | `cycle`, `loopNoise(phase)`, whole-cell `tileNoise` scrolls |
| a one-shot that pops off | shrink, dither out or fall away before t = duration |

Directional effects face right, ground effects stand on y = 0, nothing uses `Math.random`.

## 4. When a sheet isn't enough

If an effect must follow a moving target or recolor per instance at runtime, port it to Python: pure effects are a
function of time; simulated ones step particles like `src/core/sim.js`. Keep the color/light buffers, the 4x4 Bayer
threshold for dithered alpha and the palette ramp lookups, and compare your port against the JS render side by side.
