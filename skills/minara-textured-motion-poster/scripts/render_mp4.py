"""Render a poster page (which exposes window.render(t)) to a seamless-loop MP4, plus stills.

The page must: set window.__manual=true to stop its own rAF loop, and draw frame t (seconds)
deterministically when window.render(t) is called (everything periodic in the loop length).

Usage:
  python3 render_mp4.py poster.html out.mp4 --seconds 6 [--fps 60] [--size 1920,1080]
  python3 render_mp4.py poster.html --stills 0,3          # only PNG stills (check before encoding)
Needs: playwright (python) with a Chromium, ffmpeg.
"""
import argparse, asyncio, os, shutil, subprocess
from playwright.async_api import async_playwright

def chrome():
    for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'):
        if os.path.exists(p): return p
    return None

async def run(a):
    W, H = map(int, a.size.split(','))
    async with async_playwright() as p:
        exe = chrome()
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        pg = await b.new_page(viewport={'width': W, 'height': H})
        await pg.goto('file://' + os.path.abspath(a.html)); await pg.wait_for_timeout(900)
        await pg.evaluate('window.__manual=true')
        if a.stills:
            for t in a.stills.split(','):
                await pg.evaluate(f'render({float(t)})'); await pg.wait_for_timeout(60)
                out = f'still_{t}.png'; await pg.screenshot(path=out); print('still', out)
        if a.out:
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(a.fps),
                                   '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                                   '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
            n = int(round(a.fps * a.seconds))
            for i in range(n):  # frame n would equal frame 0, so the loop is seamless
                await pg.evaluate(f'render({i / a.fps})')
                ff.stdin.write(await pg.screenshot(type='jpeg', quality=94))
            ff.stdin.close(); ff.wait(); print('wrote', a.out, n, 'frames')
        await b.close()

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('html'); ap.add_argument('out', nargs='?')
    ap.add_argument('--seconds', type=float, default=6); ap.add_argument('--fps', type=int, default=60)
    ap.add_argument('--size', default='1920,1080'); ap.add_argument('--stills', default='')
    asyncio.run(run(ap.parse_args()))
