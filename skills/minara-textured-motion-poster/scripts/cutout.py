"""Turn a character picture into the two layers a poster needs.

  <out>.webp        the whole figure, background removed
  <out>-front.webp  the same figure minus the inside + back rim of a container she holds
                    (sack, box, bag). Tools drawn BETWEEN the two layers really come out of it.

Usage:
  python3 cutout.py figure.png  assets/characters/minara-sack            # picture with alpha
  python3 cutout.py figure.jpg  assets/characters/minara-sack --key blue # flat blue/green screen
  options: --mouth "x,y x,y ..."  polygon (source pixels) of everything to drop from the front
                                  layer: follow the INNER edge of the front lip, then go up and
                                  around the back rim. Keep hands and arms out of it.
           --grid x0,y0,x1,y1     only write <out>-grid.png, a 4x crop with coordinates, so the
                                  mouth polygon can be read off instead of guessed
           --crop x0,y0,x1,y1     crop first (mouth/grid coordinates stay in source pixels)
           --scale 1.6            Lanczos upscale + light sharpen, when the figure is shown large
Needs: pillow, numpy, opencv-python.
"""
import argparse
import cv2, numpy as np
from PIL import Image, ImageDraw


def matte(im, key):
    a = np.array(im.convert('RGBA')).astype(np.float32)
    if key == 'alpha':
        a[..., 3] = np.clip((a[..., 3] - 6) * 255 / 238, 0, 255)
        return a
    H, W = a.shape[:2]; f = a[..., :3]; k = {'green': 1, 'blue': 2}[key]
    other = np.maximum(f[..., (k + 1) % 3], f[..., (k + 2) % 3])
    d = f[..., k] - other                                  # how much of the screen colour is in here
    D = float(np.percentile(d[:8], 50)) * .68              # threshold from the picture's own top edge
    n, lab, st, _ = cv2.connectedComponentsWithStats((d > D).astype(np.uint8), connectivity=4)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 10])
    s = max(9, int(19 * W / 1440)) | 1
    near = cv2.dilate(keep.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s, s))) > 0
    al = np.where(near, np.clip(1 - (d - 28) / max(D - 28, 1), 0, 1), 1); al[keep] = 0
    m = cv2.blur(keep.astype(np.float32), (41, 41))        # un-mix the local screen colour from edges
    bg = cv2.blur(f * keep[..., None], (41, 41)) / np.maximum(m, 1e-3)[..., None]
    c = np.where(near[..., None], (f - (1 - al[..., None]) * bg) / np.maximum(al, .12)[..., None], f)
    c = np.clip(c, 0, 255)
    o2 = np.maximum(c[..., (k + 1) % 3], c[..., (k + 2) % 3]) + 8
    c[..., k] = np.where(near, np.minimum(c[..., k], o2), c[..., k])
    return np.dstack([c, np.clip((al - .08) / .92, 0, 1) * 255]).astype(np.float32)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('src'); p.add_argument('out')
    p.add_argument('--key', choices=['alpha', 'green', 'blue'], default='alpha')
    p.add_argument('--mouth'); p.add_argument('--grid'); p.add_argument('--crop')
    p.add_argument('--scale', type=float, default=1)
    a = p.parse_args()
    im = Image.open(a.src)
    if a.key == 'alpha' and 'A' not in im.getbands():
        raise SystemExit('no alpha channel: use --key green or --key blue (never key a white background)')
    px = matte(im, a.key)
    if a.grid:
        x0, y0, x1, y1 = map(int, a.grid.split(','))
        o = Image.fromarray(px.round().astype(np.uint8)).crop((x0, y0, x1, y1))
        b = Image.new('RGBA', o.size, (43, 106, 76, 255)); b.alpha_composite(o)
        b = b.resize((o.width * 4, o.height * 4), 3); d = ImageDraw.Draw(b)
        for x in range(-(-x0 // 20) * 20, x1, 20):
            d.line([((x - x0) * 4, 0), ((x - x0) * 4, b.height)], fill='yellow' if x % 100 == 0 else 'cyan'); d.text(((x - x0) * 4 + 2, 2), str(x), fill='yellow')
        for y in range(-(-y0 // 20) * 20, y1, 20):
            d.line([(0, (y - y0) * 4), (b.width, (y - y0) * 4)], fill='yellow' if y % 100 == 0 else 'cyan'); d.text((2, (y - y0) * 4 + 2), str(y), fill='yellow')
        b.convert('RGB').save(a.out + '-grid.png'); print('wrote', a.out + '-grid.png'); return
    cx = cy = 0
    if a.crop:
        cx, cy, x1, y1 = map(int, a.crop.split(',')); px = px[cy:y1, cx:x1]
    al = px[..., 3:]
    pm = np.dstack([px[..., :3] * al / 255, al]).astype(np.float32)
    if a.scale != 1: pm = cv2.resize(pm, None, fx=a.scale, fy=a.scale, interpolation=cv2.INTER_LANCZOS4)
    al = np.clip(pm[..., 3], 0, 255); rgb = np.clip(pm[..., :3] / np.maximum(al, 1)[..., None] * 255, 0, 255)
    if a.scale > 1: rgb = np.clip(rgb + (rgb - cv2.GaussianBlur(rgb, (0, 0), 1.3)) * .55, 0, 255)
    o = np.dstack([rgb, al]).round().astype(np.uint8)
    Image.fromarray(o).save(a.out + '.webp', quality=93); print('wrote', a.out + '.webp', o.shape[1], o.shape[0])
    if a.mouth:
        pts = [tuple(map(float, q.split(','))) for q in a.mouth.split()]
        m = Image.new('L', (o.shape[1], o.shape[0]), 255)
        ImageDraw.Draw(m).polygon([((x - cx) * a.scale, (y - cy) * a.scale) for x, y in pts], fill=0)
        o[..., 3] = (o[..., 3] * (cv2.GaussianBlur(np.array(m), (0, 0), 1.1) / 255.)).astype(np.uint8)
        Image.fromarray(o).save(a.out + '-front.webp', quality=93); print('wrote', a.out + '-front.webp')


if __name__ == '__main__':
    main()
