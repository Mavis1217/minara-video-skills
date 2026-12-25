"""Generate a 1920x1080 paper texture (grain + fibres + soft blotches + vignette).

Usage:
  python3 make_paper.py cream  out.jpg            # warm cream paper (light posters)
  python3 make_paper.py navy   out.jpg            # midnight navy paper (night posters)
  python3 make_paper.py "#24503b" out.jpg         # any base colour
  options: --glow X,Y  (warm glow centre behind the hero, default 1380,560)
           --size W,H  (default 1920,1080; use 1080,1350 for 4:5, 1080,1920 for 9:16)
"""
import sys, argparse
import numpy as np, cv2

PRESETS = {"cream": "#f6f1e7", "navy": "#16223a", "green": "#18402f", "red": "#7a1f1a"}

def hex2bgr(h):
    h = h.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return np.array([b, g, r], np.float32)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base'); ap.add_argument('out')
    ap.add_argument('--glow', default='1380,560'); ap.add_argument('--size', default='1920,1080')
    ap.add_argument('--seed', type=int, default=9)
    a = ap.parse_args()
    W, H = map(int, a.size.split(',')); gx, gy = map(float, a.glow.split(','))
    base = hex2bgr(PRESETS.get(a.base, a.base))
    dark = base.mean() < 128
    rng = np.random.default_rng(a.seed)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
    blot = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3), (W, H))
    fib = np.zeros((H, W), np.float32)
    for _ in range(int(W * H / 2600)):
        x, y = rng.integers(0, W), rng.integers(0, H); ang = rng.uniform(0, np.pi); l = rng.uniform(8, 38)
        cv2.line(fib, (int(x), int(y)), (int(x + np.cos(ang) * l), int(y + np.sin(ang) * l)),
                 float(rng.choice([-1, 1])) if not dark else 1.0, 1, cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = (xx / W - .5) ** 2 * 1.6 + (yy / H - .5) ** 2 * 2.0
    if dark:
        glow = np.exp(-(((xx - gx) / (W * .36)) ** 2 + ((yy - gy) / (H * .48)) ** 2))
        rgb = base * (1 + .05 * grain + .06 * blot)[..., None] + np.array([30, 22, 14], np.float32) * glow[..., None] \
              + fib[..., None] * np.array([18, 20, 22], np.float32)
        rgb *= (1 - .35 * vig)[..., None]
    else:
        lum = 1 + .018 * grain + .02 * blot + .03 * fib - .10 * vig
        rgb = base * lum[..., None]
    cv2.imwrite(a.out, np.clip(rgb, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('wrote', a.out, W, H)

if __name__ == '__main__':
    main()
