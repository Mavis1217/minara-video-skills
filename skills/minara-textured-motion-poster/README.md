# minara-textured-motion-poster

| Christmas leap | Christmas gift sack |
|---|---|
| ![Christmas leap poster](preview/christmas-leap.gif) | ![Christmas gift sack poster](preview/christmas-gift-sack.gif) |
| [MP4](preview/christmas-leap.mp4) · [source](examples/christmas-leap.html) | [MP4](preview/christmas-gift-sack.mp4) · [source](examples/christmas-gift-sack.html) |

Bold looping campaign posters: a big Minara 2D character, a layered paper-cut scene, a huge Geist headline,
and AI trading tools that really fly out of her sack. The first frame is the finished poster.

Quiet, object-only variants (on request): [New Year letter](preview/new-year-letter.mp4) · [Seed User tree](preview/seed-user-tree.mp4).

- `scripts/cutout.py`: background removal + the front layer that lets props come out of a container
- `scripts/check_poster.py`: measures headline size, empty canvas, text, motion and loop
- `scripts/check_smooth.py`: tracks her face in the MP4 and fails on stutter
- `scripts/render_mp4.py`, `scripts/make_paper.py`, `scripts/inline_assets.py`

The logo and character art are not committed: see [assets/brand](assets/brand/README.md) and
[assets/characters](assets/characters/README.md).

Instructions for Claude / Codex: [SKILL.md](SKILL.md).
