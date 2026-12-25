---
name: minara-textured-motion-poster
description: Make bold Minara campaign motion posters (seamless looping MP4 + 4K still for X) in the "textured print" style - a big Minara 2D character or hero object, layered paper-cut scene, halftone ink, huge Geist headline, and one real motion event such as AI trading tools flying out of a gift sack. Use for Minara event, holiday or recruitment posters, and for "动效海报", "节日海报", "圣诞海报", "纸张质感海报", "复古印刷风动效海报", "riso 风格", "活动动效海报".
---

# Minara textured motion poster

| Christmas leap | Christmas gift sack |
|---|---|
| ![Minara leaping with a red sack, AI tools flying out](preview/christmas-leap.gif) | ![Minara presenting AI tools that fly out of a gift sack](preview/christmas-gift-sack.gif) |
| [MP4](preview/christmas-leap.mp4) | [MP4](preview/christmas-gift-sack.mp4) |

The first frame is the finished poster; the loop is seamless. It must stop a thumb on a phone:
**one huge picture, one huge headline, one thing that really happens.**

## 0. Start here, every time

**Copy a finished example and change it. Do not design from a blank page** - posters written from
scratch from this text came out flat and ordinary.

| Brief | Copy |
|---|---|
| Character in mid-air or running, holding something | `examples/christmas-leap.html` |
| Character standing or presenting, open hand, container on the ground | `examples/christmas-gift-sack.html` |
| The user explicitly asks for a quiet, minimal, object-only poster | `examples/new-year-letter.html`, `examples/seed-user-tree.html` |

The two quiet examples fail the gates below on purpose. Never use them as the default look.

Then work in this order: picture -> layout -> headline -> scene layers -> motion -> check -> encode.

## 1. Gates (a poster that misses one is not finished)

`python3 scripts/check_poster.py poster.html --loop 8` measures the first six.

1. **Headline >= 132 px** at 1920 wide (references: 154 and 166), weight 650+, one or two lines, spanning about 35-42% of the width.
2. **At most 25% empty canvas** (references: 15-18%). Flat colour with grain on it counts as empty.
3. **Copy: logo + headline.** Nothing else unless the user supplied it. Never invent a kicker, slogan, subtitle, edition name, date line or footer. If a campaign needs rules or dates, at most 4 short lines, 32 px+.
4. **No text under 24 px** except tiny details drawn into the art. No tracked capitals.
5. **Motion event**: at the peak at least 6% of pixels have changed. Floating and twinkling alone fails.
6. **Seamless loop**, and every asset loads.
7. **Hero is 85-100% of the canvas height**, or cropped by the bottom edge. Together, hero and tools fill the right 55-60%.
8. **At least five depth layers** (section 3), with real overlaps between them.

## 2. The hero

Use the picture the user gives you **as it is**. Never redraw, restyle or re-proportion the character.

**Needs a picture first?** Write the user an image prompt: edit an approved full-body Minara picture and
change only outfit and background, so face and proportions survive. Ask for flat `#00B140` green, or
flat `#0047FF` blue when the outfit has green in it. Never white: white fur and collars cannot be cut out.
Ask for the pose to do something (leap, present, pull, throw), hands clearly holding or open, the
container's mouth wide open and **empty** - the tools are drawn here, so labels stay sharp and can move.

**Cut it out into two layers:**

```bash
python3 scripts/cutout.py fig.png assets/characters/minara-x --grid 230,390,570,620   # read coordinates off this
python3 scripts/cutout.py fig.png assets/characters/minara-x --mouth "286,492 310,510 ..."
python3 scripts/cutout.py fig.jpg assets/characters/minara-x --key blue               # flat colour background
```

`minara-x.webp` is the whole figure. `minara-x-front.webp` is the figure without the inside and back rim
of the container. Stack: whole figure -> tools -> front layer. That sandwich is what makes a tool come
**out of** the sack instead of sliding over it, and lets tools pass behind her.

**Place it by its pose:**
- In the air: whole body visible, shadow ellipse on the ground that shrinks as she rises.
- Standing with a container: enlarge until the bottom edge crops the legs, and let a foreground drift
  cover the base so the container sits on something. Never leave a container floating beside her.
- An open palm gets a tool resting above it. A pointing or waving hand gets clear space.

## 3. Scene layers, back to front

1. Coloured paper: `scripts/make_paper.py "#143d2d" green.jpg`.
2. Broken paper rays or a similar large shape behind the hero, one step lighter than the paper.
3. A big disc / window (radius 430-500), two or three steps lighter, with **halftone dots that grow** toward one side. Not a faint even dot pattern.
4. Horizon: split-tone pines, buildings, hills - at different sizes, and also **under the headline**, so the left half is a place too.
5. Ground in two overlapping tones.
6. The hero and tools, each with the same hard offset shadow (`drop-shadow(9px 9px 0 ...)`), like stacked paper.
7. A foreground shape that crosses the hero's base, and something along the top edge (string lights, garland, bunting).
8. Snow / confetti / stars, kept **behind** the hero and away from the text: a dot beside a word reads as punctuation, a white dot on red reads as a hole.
9. The cream paper texture over everything, `multiply`, opacity ~.3.

**Contrast comes first.** Hero and ground must be opposites: red outfit on deep green, black suit on gold
over red paper, white outfit on green. Avoid muted-on-muted (slate arch on navy).
Palettes: green `#143d2d` / `#2f7453` / cream `#f7efe0` / red `#c5281f` / gold `#eeb348`; or red paper
`#b2301f` / gold / cream / ink `#231f1a`. Navy `#16223a` needs a large gold or cream shape behind the hero.

## 4. Tools and props

- 5-6 tools, each with **its own silhouette and its own drawing**: gold speech bubble (Copilot), candlestick
  card (Charts), red card with nodes (Automation), bell with a badge (Price alert), folded newspaper (News),
  sliders (Strategy). Use the user's feature names if given.
- Never one card template repeated with a line icon and 01 / 02 / 03.
- One or two words per tool, 29 px+. Drawn detail, not icon-font glyphs.
- Different tilts (+-5 to 9 degrees) and sizes; vary the spacing; some overlap the disc's edge. None covers her face, her hands or the headline.
- Something always peeks out of the container (phone, winking robot), so it never looks empty.
- No invented prices, returns or performance numbers.

## 5. Type

Geist only. Headline left, optically centred on the free space, cream on dark. Logo top-left: circular
avatar (Santa-hat version in December) + official wordmark; never retype the wordmark. Brand files are not
in the public repo, see `assets/brand/README.md`. Between "tt" or other touching letters add
`-webkit-text-stroke:.8px` in the text colour, or a hairline gap shows at 4K.

## 6. Motion: one event per 8 s loop

1. 0-2.9 s: finished poster, tools hover (7-9 px).
2. 2.9-4.4 s: tools dive back into the container, one after another.
3. 4.75-7.3 s: they burst out one by one, 0.3 s apart: small to full size, on an arc, with overshoot, spin
   settling, a gold trail and sparks from the mouth.
4. Settled again before the loop point.

Rules:
- Everything is a pure function of `t`, periodic in the loop length. Expose `window.render(t)` and stop the page's own loop when `window.__manual` is true.
- **The character moves only as one rigid paper cut-out** (+-0.8 to 1.7 degrees, up to 17 px). Never bend, warp or puppet arms, hair or skirt: it looks broken. The front layer and anything peeking out share exactly her transform.
- **She must glide.** The figure rides one slow sine (4-8 s period) and nothing else. No recoil, squash or
  bounce when a tool pops: six impulses in two seconds read as stutter. Put the energy in the tools and sparks.
- **Subpixel movement:** the figure, the peeking items and each tool are separate elements with
  `will-change: transform`, moved by CSS transform with 3+ decimals. Without it Chrome snaps pictures to
  whole pixels and slow motion ticks. Keep SVG filters off anything repainted every frame (snow, stars, trails
  live in their own unfiltered `<svg>`), or the web version drops frames.
- Verify on the MP4: `python3 scripts/check_smooth.py out.mp4 --box x,y,w,h` with a box on her face.
- Other events that work: letter pulled from an envelope and unfolded, fireworks lighting the scene, a door opening. No 3D flips, no hard cuts.

## 7. Check, then deliver

```bash
python3 scripts/check_poster.py poster.html --loop 8
python3 scripts/render_mp4.py poster.html --stills 0,3.3,4.2,5.1,5.6,6.4
python3 scripts/render_mp4.py poster.html Minara_<Name>.mp4 --seconds 8
python3 scripts/inline_assets.py poster.html out/index.html     # single-file web version
```

**Look at the stills**, and at half size as on a phone:
- Is she the first thing you see and the headline the second?
- Do tools clearly come from inside the container, with nothing jumping in front of her face?
- Any see-through holes, coloured fringe on the hair, dots by the text, labels cut off?
- Next to the two previews above, does it look weaker? Then enlarge the hero, enlarge the headline and delete copy before adding any decoration.

Deliver the MP4 and a 3840x2160 still of frame 0. Other sizes: build the page at that size, do not crop.

## What made earlier attempts look ordinary

| Seen | Do instead |
|---|---|
| Flat navy background with a few stars | Paper + rays + disc + horizon + ground + foreground |
| Headline around 105 px, then kicker, subtitle, slogan, edition line and date | 154-166 px headline and no other copy |
| Three identical cream cards numbered 01-03 with line icons | Six different drawn objects |
| Cards parked beside an empty sack | Two-layer cut-out, tools burst from inside |
| Small copies of icons drifting over the cards | Each tool exists once |
| Muted arch close to the background colour | Disc clearly lighter, growing halftone |
| Limbs or hair animated separately | One rigid cut-out |
| Character jolts each time a tool pops out | One slow sine, no impulses, own GPU layer |
| Outfit in one flat red with black tights and boots | Two-colour outfit with fur, gold detail and coloured shoes |

## Ink texture recipes (in every example)

- `#rough`: turbulence displacement + fine drop-out mask. Large flat shapes only (disc, trees).
- `#edge`: displacement only. Anything that must stay opaque or carry text (tools, letters, snow ground).
- Split-tone shading: a light half and a dark half per shape, never a gradient.

Keywords - EN: textured print poster, risograph, halftone, hand-cut layered paper, limited palette, anime
character cut-out, bold headline, dynamic composition, seamless loop. 中文：纸张质感动效海报、孔版印刷、
半色调网点、手工剪纸层次、限定色、二次元人物主视觉、超大标题、动感构图、道具从袋中飞出、无缝循环。
