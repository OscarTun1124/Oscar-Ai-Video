# Video template guide (`assets/template.html`)

The template is one HTML page sized 540×960 CSS px (rendered at 2× → 1080×1920).
It reads `timeline.js` (written by `voiceover.py`) and exposes `window.render(t)`, which
sets every element's state for time `t` deterministically. `render_video.js` calls it once
per frame and pipes screenshots into ffmpeg, so there are no CSS transitions — all motion
is computed from `t`.

## Look (pixel-game theme)
Dark navy background with a faint green grid, neon green `#7CFF6B` accents, cyan `#5CE1FF`,
yellow `#FFE14D`. Headings in Noto Sans SC 900; English labels in Press Start 2P (`.px`).
A HUD at the top shows `OSCAR` and a 4-segment level bar that fills as each level ends.
Subtitles sit at y≈812; the first keyword from `KW` found in a line is coloured green.

## Scenes
Each `<div class="scene" data-scene="ID">` matches an `id` in `script.json`. A scene is shown
from just before its first voice line until the next scene's first line.

Children with class `a` animate in. Times are written relative to the scene's voice lines:

| Expression | Meaning |
|---|---|
| `S` | scene start |
| `E` | scene end |
| `L2` | start of the scene's 2nd voice line |
| `L2+0.4`, `S-0.1` | offsets in seconds |

Attributes on `.a` elements:
- `data-in="L2"` — when it appears (required)
- `data-anim` — `pop` (stepped scale bounce), `fadeUp`, `slide`, `growX`, `xp` (floats up and fades, for "+100 XP")
- `data-pulse="1"` — blinks bigger/smaller after appearing (buttons)
- `data-press="L3+0.5"` — little pressed jiggle at that time

Other hooks:
- `data-ok="L2+0.9"` — element hidden until that time (terminal ✓ marks)
- `data-done="L3+0.4"` on `.chk` — checkbox turns green at that time
- Character: `<div class="char" data-pose="point" data-pose2="L3:thumbs" style="left:..;top:..;width:..">`
  swaps to the second pose at that time. Mouth opens/closes from `TL.mouth` automatically.

Poses available in `assets/character/`: `idle, confused, five, wave, point, cool` (sunglasses +
thumb), `think` (finger up, "remember"), `thumbs` (two thumbs), `winkthumb` (wink + thumb).

Ready-made widgets (CSS classes): `.banner` (LEVEL n label), `.pbox` (pixel box), `.slot`
(inventory slot with icon/EN/ZH), `.win` + `.bar3` + `.term` (terminal window), `.btn`
(green pixel button), `.chk` (checklist row), `.xp` (XP popup), `.toggle` (Chat/Code switch).

## Scene-specific JS at the bottom of `render()`
A few bits are hard-wired to the example's scene ids — keep them in sync if you rename scenes:
- LV1 Chat→Code toggle (`#codeT`, `#chatT`, `#lv1term`) uses `scenes.lv1`.
- Tip progress bars (`#sample`, `#fullfill`) use `scenes.tip`.
- `lvEnd` decides when each HUD segment fills (`lv1`…`lv4`). If a video has a different number
  of levels, edit `lvEnd`, the `.bar i` count in `#hud`, and the `LV n/4` text.
Delete these lines when you remove those scenes (they will throw if the scene is missing).

## Timing tips
- The voice is fast (~7 chars/s). Put "+100 XP" and similar end-of-scene beats at most ~0.5 s
  after the scene's last line starts, or they get cut by the next scene.
- Preview with `node scripts/render_video.js <dir> --preview 2,8,15` and look at the PNGs before
  a full render (~2–3 min for 40 s).
