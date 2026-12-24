---
name: minara-textured-motion-poster
description: Make Minara campaign motion posters (looping MP4 for X) in the "textured print" style — paper grain, riso/halftone ink, one flat 2D hero object, Geist type, subtle natural loop. Use for Minara event, holiday or recruitment posters, and for "纸张质感海报", "复古印刷风动效海报", "riso 风格", "活动动效海报" or when asked for this poster style or its keywords.
---

# Minara textured motion poster

| New Year letter | Seed User tree |
|---|---|
| ![New Year letter poster](preview/new-year-letter.gif) | ![Seed User tree poster](preview/seed-user-tree.gif) |
| [MP4](preview/new-year-letter.mp4) | [MP4](preview/seed-user-tree.mp4) |

A 16:9 (or 4:5 / 9:16) poster whose first frame is the finished poster and which loops seamlessly
for 6 s. It looks printed, not generated: paper fibre, ink that wobbles and drops out, halftone
shading, a small set of flat colours, one illustrated hero object, and Minara's own type and logo.

Two finished references live in `examples/` (open them in a browser, they animate):
- `new-year-letter.html` — midnight-navy paper, cream envelope "To: You / From: Minara", Minara
  stamp + postmark, a letter that eases out; gold dust rising.
- `seed-user-tree.html` — cream paper, deep-green arch window, riso pine sapling in a red pot,
  gold "Seed User" role tag swinging on a cord; snow inside the arch.

Start a new poster by copying the closer example and replacing the hero, copy and palette.

## Style keywords (for briefs or image models)

EN: textured print poster, risograph, screen-print, halftone dot shading, hand-cut paper edges,
paper grain and fibres, mid-century modern holiday card, flat 2D illustration, limited palette
(4–5 inks), one hero object, generous negative space, editorial left-aligned typography, Geist
sans, warm and quiet, subtle looping motion, no 3D, no glossy gradients, no glow-heavy UI.

中文：纸张质感动效海报、孔版印刷（riso）、丝网印刷、半色调网点阴影、手工剪纸边缘、纸张颗粒和纤维、
复古中世纪现代节日卡片、扁平 2D 插画、4–5 个限定色、单一主体物、大量留白、左对齐编辑式排版、Geist 字体、
温暖克制、轻微循环动效、不要 3D、不要光滑渐变、不要发光感 UI。

## Look

**Paper (background).** `scripts/make_paper.py cream|navy|"#hex" out.jpg` makes the base texture
(grain + fibres + blotches + vignette; dark papers get a warm glow behind the hero). Lay the cream
texture over everything again with `mix-blend-mode: multiply` (light paper, opacity ~.35) or
`soft-light` (dark paper, ~.5) so text and art sit *in* the paper.

**Palettes that worked.**
- Cream paper `#f3ece0` · ink `#231f1a` · deep green `#24503b` · Christmas red `#b8352a` · mustard gold `#d9a23a`.
- Navy paper `#16223a` · cream `#f4ebdd` · envelope cream `#efe4cf` · gold `#e8b85a` · postmark red `#9b3a2e`.
Keep to 4–5 inks. One warm accent carries the eye (red or gold), used sparingly.

**Ink texture (SVG filters, copy from the examples).**
- `#rough`: `feTurbulence` (baseFrequency ≈ .03) → `feDisplacementMap` scale 3–5 for wobbly hand-cut
  edges, then a fine noise mask (`feComposite in`) for ink drop-out. Use it on large flat shapes
  (arch, flap, pot, stars).
- `#edge`: the displacement only, no drop-out. Use it on anything that must stay opaque or carries
  text (letter, envelope front, tags) — the drop-out mask makes shapes see-through.
- Halftone: `<pattern>` of dots rotated 30°, laid over the dark half of a shape for shading
  (tree's right half, pot's shadow side, a glow inside a window shape via a radial mask).
- Split-tone flat shading: light half + dark half of each shape (mid-century style), never gradients.

**Hero object.** One object, drawn flat, large enough to own the right half: envelope, sapling in a
pot, gift tag, etc. Ground it (shadow ellipse, ground line, snow mound). Few, deliberate details
(stamp perforations, postmark wave lines, zigzag band). Small accents: 4-point / 8-point starbursts,
snow dots, gold dust. No photographic or 3D rendering.

## Type and layout

- **Font: Geist only** (Minara's official typeface; `assets/Geist-Variable.woff2`). No typewriter or
  serif fonts; no letter-jitter tricks.
- **Logo, top-left:** circular avatar (`assets/brand/minara-avatar-circle.png`, or the Santa-hat version
  for holidays) + official wordmark (`assets/brand/minara-wordmark-black.png` / `-white.png`). Never retype
  the wordmark. Brand files are not in the repo: copy them from `$BRAND_DIR/logo/` first (see
  `assets/brand/README.md`).
- **Left column, three anchors:** logo at top · headline group vertically centred on the hero · info
  block at the bottom, its baseline aligned with the hero's ground line.
- Headline: one or two lines, 84–110 px, weight ~650, tracking −3 to −4.5 px; one phrase may take
  the accent colour.
- Subtitle (the benefit / the hook): at most **two lines**, 38–46 px, break at a natural comma.
  Key phrases can get a gold highlighter underline (gradient band behind 60–90% of the line height).
- Info block (dates, seats, rules): visibly lighter — weight 400, muted colour, 32 px (still readable on
  a phone), each item on its own line with a small accent dot, separated from the subtitle by a thin
  rule + space. Never a long single row of "A · B · C".
- An optional small kicker above the headline in the accent colour.
- Keep copy minimal: logo + headline + one subtitle + ≤3 info lines. Long rules/prompts go in the
  post text, not the poster ("Prompt in the post below ↓").
- Small text never below ~30 px at 1920 wide.

## Motion (6 s seamless loop)

Write every movement as a function of `ph = t / L` (L = 6) so frame L equals frame 0:
- Sway / float: `a·sin(2πph) + b·sin(4πph + φ)` (two harmonics feel organic). Amplitudes small:
  1–1.5° rotation, 6–8 px float.
- Secondary motion lags: upper parts / hanging things trail the base by a phase offset. Build bends
  as nested `<g>` transforms (each tier rotates relative to its parent) so shapes stay connected.
- Hanging tags: 2D pendulum only (±5–6°), lagging the object they hang from. **No 3D flips/rotateY.**
- Sliding parts (letter out of envelope): eased `0.5 − 0.5·cos` so it starts and ends at rest.
- Particles (snow falling, dust rising): position `(y0 + range·k·ph) % range` with integer k,
  opacity `sin(π·p)` so they fade in/out instead of popping; clip to the hero's window if needed.
- Stars: gentle scale/opacity breathing; rotate only by one symmetry step per loop.
- Paper, text and logo never move. Nothing fast, no hard cuts, nothing flashing.

## Build and deliver

1. Put the brand files in `assets/brand/`. Copy an example into a working folder next to `assets/`
   (paths are `../assets/...`), edit copy,
   palette, hero and `render(t)`. The page must expose `window.render(t)` and stop its own loop when
   `window.__manual = true` (the examples already do).
2. Check stills before encoding: `python3 scripts/render_mp4.py poster.html --stills 0,3`. Look at them;
   fix overlaps, see-through shapes, text near the hero.
3. Encode: `python3 scripts/render_mp4.py poster.html Minara_<Name>.mp4 --seconds 6`
   (1920×1080, 60 fps, H.264, CRF 16). For 4:5 use `--size 1080,1350` and a page built at that size.
4. For a shareable web version, inline assets: `python3 scripts/inline_assets.py poster.html out/index.html`
   and publish that file.
5. Send the MP4; the first frame doubles as the cover.

## Lessons from review (avoid)

- "AI look": glossy gradients, glowing UI cards, perfectly even layouts, tracked dot-separated footer rows.
- 3D flips in a 2D illustration; mechanical constant-speed rotation.
- Too many lines in the subtitle; info text too small for phones; info styled the same weight as
  the subtitle (no hierarchy).
- A tag/label hanging in front of the hero can hide it — keep labels big enough to read (≥ 30 px text)
  and offer to hang them to the side.
- Speckle/drop-out filter on objects that must be opaque (they turn see-through).
