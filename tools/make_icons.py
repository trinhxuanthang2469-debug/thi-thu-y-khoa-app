# Dựng biểu tượng và màn hình chờ của app từ chữ Y của bộ nhận diện (brand/favicon.svg).
import re, os, glob
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = ROOT + '/android/app/src/main/res'
svg = open(os.environ.get('TTYK_PKG', '/home/claude/pkg') + '/brand/favicon.svg').read()
PATH = re.search(r'<path[^>]* d="([^"]+)"', svg).group(1)
NAVY, GOLD = '#0B1F3A', '#FFC857'
def y(tx, ty, s): return f'<path transform="translate({tx} {ty}) scale({s})" fill="{GOLD}" fill-rule="evenodd" d="{PATH}"/>'
# tâm chữ Y trong toạ độ gốc: (20, 20)
fg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108">{y(54-20*1.15, 54-20*1.15, 1.15)}</svg>'
sq = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="{NAVY}"/>{y(12, 12, 1)}</svg>'
rd = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="{NAVY}"/>{y(32-20*0.9, 32-20*0.9, 0.9)}</svg>'
store = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{NAVY}"/>{y(12, 12, 1)}</svg>'
def splash(w, h):
    s = min(w, h) * 0.22 / 40
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{NAVY}"/>{y(w/2-20*s, h/2-20*s, s)}</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def render(svg_text, w, h, out, transparent=True):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg_text.replace("<svg ", f"<svg width={w} height={h} style=display:block ")}</body></html>')
        pg.screenshot(path=out, omit_background=transparent); pg.close()
    for d, n in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
        render(sq, n, n, f'{RES}/mipmap-{d}/ic_launcher.png'); render(rd, n, n, f'{RES}/mipmap-{d}/ic_launcher_round.png')
        f = n * 108 // 48; render(fg, f, f, f'{RES}/mipmap-{d}/ic_launcher_foreground.png')
    for f in glob.glob(RES + '/drawable*/splash.png'):
        w, h = Image.open(f).size; render(splash(w, h), w, h, f, transparent=False)
    os.makedirs(ROOT + '/store', exist_ok=True)
    render(store, 512, 512, ROOT + '/store/icon-512.png', transparent=False)
    b.close()
open(RES + '/values/ic_launcher_background.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0B1F3A</color>\n</resources>\n')
print('icons ok')
