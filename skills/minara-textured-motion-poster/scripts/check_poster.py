"""Measure whether a poster is bold enough to ship. Exits 1 when a gate fails.

Usage: python3 check_poster.py poster.html [--loop 8]        full check (text + picture + motion)
       python3 check_poster.py --image still.png             picture only, e.g. to judge a reference
A pass is a floor, not a verdict: still look at the stills.
"""
import argparse, asyncio, io, os, sys
import numpy as np
from PIL import Image, ImageFilter

TILE = 96
JS = r'''()=>{const out=[];for(const w of [document.body]){const it=document.createTreeWalker(w,NodeFilter.SHOW_TEXT);let n;
while(n=it.nextNode()){const s=n.textContent.trim(),e=n.parentElement;if(!s||!e||e.closest('script,style,defs'))continue;
const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect(),c=getComputedStyle(e);
if(!b.width||c.visibility=='hidden'||+c.opacity==0)continue;let k=1;if(e.getScreenCTM){const m=e.getScreenCTM();k=Math.hypot(m.a,m.b);}
out.push({s,px:parseFloat(c.fontSize)*k,w:b.width,x:b.left,y:b.top,svg:!!e.getScreenCTM,up:c.textTransform=='uppercase'||(s.length>6&&s==s.toUpperCase()&&/[A-Z]{4}/.test(s)),ls:parseFloat(c.letterSpacing)||0});}}return out;}'''


def flat(im):
    """Share of the canvas made of tiles with nothing in them (grain is blurred away first)."""
    g = np.asarray(im.convert('RGB').resize((1920, round(1920 * im.height / im.width))).filter(ImageFilter.GaussianBlur(3)), np.float32)
    t = [g[y:y + TILE, x:x + TILE].reshape(-1, 3).std(0).max() for y in range(0, g.shape[0] - TILE // 2, TILE) for x in range(0, 1920, TILE)]
    return float((np.array(t) < 5).mean())


async def page(a):
    from playwright.async_api import async_playwright
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if os.path.exists(p)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        g = await b.new_page(viewport={'width': 1920, 'height': 1080}); miss = []
        g.on('requestfailed', lambda r: miss.append(r.url.split('/')[-1]))
        await g.goto('file://' + os.path.abspath(a.html)); await g.wait_for_timeout(900)
        await g.evaluate('window.__manual=true')
        shots = []
        for i in range(9):
            await g.evaluate(f'render({a.loop * i / 8})'); await g.wait_for_timeout(50)
            if i == 0: txt = await g.evaluate(JS)
            shots.append(Image.open(io.BytesIO(await g.screenshot())).convert('RGB'))
        await b.close()
    return txt, shots, miss


def main():
    p = argparse.ArgumentParser(); p.add_argument('html', nargs='?'); p.add_argument('--loop', type=float, default=8); p.add_argument('--image')
    a = p.parse_args(); bad = []
    def gate(ok, name, got, want):
        print(('PASS ' if ok else 'FAIL ') + f'{name}: {got}  (want {want})'); ok or bad.append(name)
    if a.image:
        f = flat(Image.open(a.image)); gate(f <= .25, 'empty canvas', f'{f:.0%}', '<= 25%'); sys.exit(bool(bad))
    txt, shots, miss = asyncio.run(page(a))
    gate(not miss, 'assets load', miss or 'all', 'no missing files')
    f = flat(shots[0]); gate(f <= .25, 'empty canvas', f'{f:.0%}', '<= 25%')
    html = [t for t in txt if not t['svg']]; big = max((t['px'] for t in html), default=0)
    gate(big >= 132, 'headline size', f'{big:.0f}px', '>= 132px at 1920 wide')
    groups = [t for t in html if t['px'] < big * .8]
    gate(len(groups) <= 4, 'other text lines outside the art', len(groups), '<= 4')
    small = [t['s'] for t in txt if t['px'] < 24 and len(t['s']) > 6]
    gate(len(small) <= 2, 'unreadable small text', small or 'none', '<= 2 decorative strings under 24px')
    caps = [t['s'] for t in html if t['up'] and t['ls'] > .5]
    gate(not caps, 'tracked capitals', caps or 'none', 'none')
    d = [np.abs(np.asarray(s, np.int16) - np.asarray(shots[0], np.int16)).max(2) for s in shots]
    mv = max(float((x > 40).mean()) for x in d[1:8]); gate(mv >= .06, 'motion event', f'{mv:.1%} of pixels change', '>= 6% at the peak')
    lp = float((d[8] > 40).mean()); gate(lp < .002, 'seamless loop', f'{lp:.2%} differs', '< 0.2%')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
