"""Inline every relative asset (fonts, jpg/png textures, logos) of a poster page as data: URIs,
so the page is one self-contained file that can be published as an artifact or sent anywhere.

Usage: python3 inline_assets.py poster.html poster.inline.html
"""
import base64, os, re, sys

MIME = {'.woff2': 'font/woff2', '.woff': 'font/woff', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
        '.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp'}

def main(src, dst):
    base = os.path.dirname(os.path.abspath(src)); html = open(src, encoding='utf-8').read()
    def data(path):
        p = os.path.normpath(os.path.join(base, path)); ext = os.path.splitext(p)[1].lower()
        return f'data:{MIME[ext]};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
    pat = r'(url\(|src="|href=")((?:\.\.?/)?[\w./-]+\.(?:woff2|woff|jpe?g|png|svg|webp))'
    html = re.sub(pat, lambda m: m.group(1) + data(m.group(2)), html)
    open(dst, 'w', encoding='utf-8').write(html); print('wrote', dst, len(html) // 1024, 'KB')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
