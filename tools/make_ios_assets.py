# Dựng biểu tượng (1024×1024, không trong suốt) và màn hình chờ cho bản iOS từ chữ Y của bộ nhận diện.
import re, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AS = ROOT + '/ios/App/App/Assets.xcassets'
svg = open(os.environ.get('TTYK_PKG', '/home/claude/pkg') + '/brand/favicon.svg').read()
PATH = re.search(r'<path[^>]* d="([^"]+)"', svg).group(1)
NAVY, GOLD = '#0B1F3A', '#FFC857'
def y(tx, ty, s): return f'<path transform="translate({tx} {ty}) scale({s})" fill="{GOLD}" fill-rule="evenodd" d="{PATH}"/>'
icon = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{NAVY}"/>{y(12, 12, 1)}</svg>'
def splash(w, h):
    s = min(w, h) * 0.16 / 40
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{NAVY}"/>{y(w/2-20*s, h/2-20*s, s)}</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def render(svg_text, w, h, out):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.set_content(f'<html><body style="margin:0;background:{NAVY}">{svg_text.replace("<svg ", f"<svg width={w} height={h} style=display:block ")}</body></html>')
        pg.screenshot(path=out, omit_background=False); pg.close()
    render(icon, 1024, 1024, AS + '/AppIcon.appiconset/AppIcon-512@2x.png')
    for n in ('splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png'): render(splash(2732, 2732), 2732, 2732, AS + '/Splash.imageset/' + n)
    b.close()
from PIL import Image
im = Image.open(AS + '/AppIcon.appiconset/AppIcon-512@2x.png').convert('RGB'); im.save(AS + '/AppIcon.appiconset/AppIcon-512@2x.png'); print('ios assets ok', im.size, im.mode)
