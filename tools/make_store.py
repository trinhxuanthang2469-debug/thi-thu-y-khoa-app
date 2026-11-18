# Ảnh cho trang ứng dụng trên Google Play: ảnh nổi bật 1024x500 và ảnh chụp màn hình điện thoại 1080x1920.
# Cần phục vụ www/ ở http://localhost:8794 (python3 -m http.server 8794 trong www/).
import os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/store'
PKG = os.environ.get('TTYK_PKG', '/home/claude/pkg')
LOGO = open(PKG + '/brand/logo.svg').read().replace('<svg ', '<svg style="height:64px;width:auto;display:block;align-self:flex-start" ')
FONT = 'file://' + PKG + '/node_modules/@fontsource-variable/inter/files/inter-vietnamese-wght-normal.woff2'
FONT2 = 'file://' + PKG + '/node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2'
feature = f'''<html><head><style>
@font-face{{font-family:Inter;src:url({FONT}) format("woff2");font-weight:100 900;unicode-range:U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB}}
@font-face{{font-family:Inter;src:url({FONT2}) format("woff2");font-weight:100 900}}
body{{margin:0;width:1024px;height:500px;background:#0B1F3A;color:#fff;font-family:Inter,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 72px;box-sizing:border-box}}
.e{{color:#FFC857;font-weight:700;letter-spacing:.14em;font-size:17px;margin:28px 0 12px}}
h1{{font-size:50px;line-height:1.12;font-weight:800;margin:0 0 20px;max-width:820px}}
.s{{display:flex;gap:14px}} .s span{{background:#132C50;border:1px solid #27456F;border-radius:6px;padding:10px 16px;font-size:20px;font-weight:600}} .s b{{color:#FFC857}}
</style></head><body>{LOGO}<div class="e">VỮNG CHUYÊN MÔN TRƯỚC NGÀY CẤP PHÉP HÀNH NGHỀ</div><h1>Thi thử đánh giá năng lực hành nghề bác sĩ 2027</h1><div class="s"><span><b>2.879</b> câu có lời giải</span><span>Thi thử <b>140 câu</b> tính giờ</span><span><b>4</b> chức danh bác sĩ</span></div></body></html>'''
SEED = {'P': {'username': 'bs.nguyenan', 'name': 'Nguyễn An', 'email': 'an@example.com', 'phone': '', 'spec': 'Bác sĩ Y khoa', 'pwSalt': '', 'pwHash': '', 'verified': True}, 'H': [], 'W': {}, 'dirty': False}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1024, 'height': 500}); pg.set_content(feature); pg.wait_for_timeout(600); pg.screenshot(path=OUT + '/feature-1024x500.png'); pg.close()
    c = b.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    c.add_init_script("try{if(!localStorage.getItem('ttyk-app')){localStorage.setItem('ttyk-token','" + 'x' * 43 + "');localStorage.setItem('ttyk-app'," + json.dumps(json.dumps(SEED, ensure_ascii=False)) + ")}}catch(e){}")
    pg = c.new_page(); shot = lambda n: pg.screenshot(path=f'{OUT}/screens/{n}.png')
    pg.goto('http://localhost:8794/'); pg.wait_for_selector('#sq [data-sj]', timeout=30000); pg.wait_for_timeout(700); shot('1-trang-chu')
    pg.evaluate("location.hash='#luyen-tap'"); pg.wait_for_selector('#ptopic'); pg.wait_for_timeout(300); shot('2-luyen-nhanh')
    (pg.click('#pgo') if pg.locator('#pgo').count() else pg.locator('button.btn:has-text("Bắt đầu")').first.click()); pg.wait_for_selector('.opt')
    k = pg.evaluate('PR.qs[PR.i].k'); pg.locator('.opt').nth(k).click(); pg.wait_for_selector('#pexp'); pg.evaluate("window.scrollBy(0,document.querySelector('.opt').getBoundingClientRect().top-330)"); pg.wait_for_timeout(300); shot('3-loi-giai')
    pg.evaluate("PR=null;location.hash='#chon-de'"); pg.wait_for_selector('[data-ex]'); pg.wait_for_timeout(300); shot('4-chon-de')
    pg.locator('[data-ex="yk"]').click(); pg.wait_for_timeout(900); pg.evaluate("(()=>{for(let i=0;i<37;i++)S.ans[i]=i%5?Q[i].k:(Q[i].k+1)%4;S.cur=37})()"); pg.evaluate("route()"); pg.wait_for_timeout(500); shot('5-thi-thu')
    pg.evaluate("(()=>{for(let i=0;i<Q.length;i++)S.ans[i]=i%4?Q[i].k:(Q[i].k+1)%4})()"); pg.evaluate("submit()"); pg.wait_for_timeout(900); pg.evaluate("window.scrollTo(0,0)"); shot('6-ket-qua')
    b.close()
print('store images ok')
