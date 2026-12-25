"""Does the character glide, or stutter? Tracks points on her face through the MP4 and compares the path
with a smooth periodic curve. Exits 1 above 0.35 px.

Usage: python3 check_smooth.py out.mp4 --box x,y,w,h     # box on her face in frame 0, nothing else in it
Needs: numpy, opencv-python.
"""
import argparse, sys
import cv2, numpy as np

p = argparse.ArgumentParser(); p.add_argument('mp4'); p.add_argument('--box', required=True)
a = p.parse_args(); x, y, w, h = map(int, a.box.split(','))
cap = cv2.VideoCapture(a.mp4); first = None; path = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if first is None:
        first = g; m = np.zeros_like(g); m[y:y + h, x:x + w] = 255
        p0 = cv2.goodFeaturesToTrack(g, 40, .05, 6, mask=m)
        if p0 is None: raise SystemExit('nothing to track in that box')
        cur = p0.copy()
    cur, _, _ = cv2.calcOpticalFlowPyrLK(first, g, p0, cur.copy(), winSize=(17, 17), maxLevel=3,
                                         flags=cv2.OPTFLOW_USE_INITIAL_FLOW, criteria=(3, 60, .001))
    path.append(np.median((cur - p0)[:, 0], axis=0))
P = np.array(path); n = len(P); t = np.arange(n) * 2 * np.pi / n
B = np.stack([np.ones(n)] + [fn(k * t) for k in (1, 2, 3) for fn in (np.sin, np.cos)], 1)
off = np.abs(P - B @ np.linalg.lstsq(B, P, rcond=None)[0]).max()
print(('PASS' if off <= .35 else 'FAIL') + f' figure leaves its smooth path by {off:.2f} px at most (want <= 0.35)')
sys.exit(int(off > .35))
