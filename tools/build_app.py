# Dựng thư mục www/ của ứng dụng từ mã nguồn trang web (bản trước khi thêm mục Tin tức).
# Khác trang web: không có mục Tin tức; tài khoản dùng chung với web qua API (token, không cookie);
# chỉ dẫn liên kết sang trang chính thức của Hội đồng Y khoa Quốc gia.
# Chạy: python3 tools/build_app.py  (sau đó: npm run native && npx cap sync android)
import re, os, shutil, json, gzip, hashlib, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get('TTYK_SRC', '/home/claude/demo/index.w3.html')
PKG = os.environ.get('TTYK_PKG', '/home/claude/pkg')
OUT = os.environ.get('TTYK_OUT', ROOT + '/www')
API = os.environ.get('TTYK_API', 'https://thithugphn.vn/')  # máy chủ tài khoản dùng chung với web
s = open(SRC).read()

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# 1. Liên kết tới các trang tĩnh (kỳ thi, đề thi thử…) trỏ ra website; tài khoản dùng chung với web qua API (xem demo/acct.py)
rep("const WEBPG=/^https?:$/.test(location.protocol)&&!(window.claude&&window.claude.use);", "const WEBPG=false;")
# 1b. iOS chạy ở capacitor://localhost (không phải http/https): vẫn phải dùng máy chủ tài khoản. Thiếu dòng này, bản iPhone rơi về chế độ lưu cục bộ và không đăng nhập được tài khoản thật (Apple từ chối 2.1, 23/11/2026).
rep("if(!(window.claude&&window.claude.use)&&/^https?:$/.test(location.protocol)){try{const r=await fetch(API+'api/me'", "if(!(window.claude&&window.claude.use)&&(APPM||/^https?:$/.test(location.protocol))){try{const r=await fetch(API+'api/me'")
# 2. Chân trang và phần tin chính thức (ứng dụng không có mục Tin tức)
rep("""<strong style="color:#fff">Chính sách &amp; quy định</strong>${PLINKS().join('')}""",
    """<strong style="color:#fff">Chính sách &amp; quy định</strong>${PLINKS().join('')}<a href="https://thithugphn.vn/chinh-sach-ung-dung/">Quyền riêng tư của ứng dụng</a>""")
rep("<section><h2>Câu hỏi thường gặp</h2>${FAQ()",
    """<section><h2>Tin chính thức về kỳ kiểm tra</h2><p class="sub">Ứng dụng không đăng tin tức. Thông báo, lịch và văn bản chính thức xem tại Cổng thông tin của Hội đồng Y khoa Quốc gia. Ứng dụng do ${esc(OWN)} phát triển, không thuộc và không đại diện cho Hội đồng Y khoa Quốc gia hay cơ quan nhà nước nào.</p><div class="row" style="justify-content:flex-start"><a class="btn ghost" href="https://hoidongykhoaquocgia.vn/tin-tuc">Mở hoidongykhoaquocgia.vn</a></div></section><section><h2>Câu hỏi thường gặp</h2>${FAQ()""")
assert 'NEWS' not in s and 'tin-tuc\'' not in s, 'bản nguồn phải là bản chưa có mục Tin tức'

css = re.search(r'<style>(.*?)</style>', s, re.S).group(1)
js = re.search(r'<script>(.*)</script>', s, re.S).group(1)
a = js.index('// GEM_START'); b = js.index('// GEM_END') + len('// GEM_END\n')
core, bank, ui = js[:a], js[a:b], js[b:]
data = {}; cur = None; tail = []
for ln in bank.split('\n'):
    m = re.match(r'const GEM_(\w+)=\[$', ln)
    if m: cur = m.group(1).lower(); data[cur] = []; continue
    if ln == '];': cur = None; continue
    if cur: data[cur].append(json.loads(ln.rstrip(','))); continue
    if ln.strip() and not ln.startswith('//'): tail.append(ln)
assert list(data) == ['yk', 'rh', 'ct', 'dp'] and all(len(v) > 600 for v in data.values())
assert len(tail) == 3 and tail[0].startswith('const mkg=')

shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/assets/fonts')
gz = gzip.compress(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)
open(OUT + '/assets/bank.bin', 'wb').write(gz)
bank_init = 'const GEM_YK=__BANK.yk,GEM_RH=__BANK.rh,GEM_CT=__BANK.ct,GEM_DP=__BANK.dp;\n' + '\n'.join(tail) + '\ndelete window.__BANK;\n'
F = PKG + '/node_modules/@fontsource-variable/inter/'
wcss = open(F + 'wght.css').read(); faces = []
for sub in ('vietnamese', 'latin-ext', 'latin'):
    m = re.search(r'/\* inter-%s-wght-normal \*/\s*(@font-face \{.*?\})' % sub, wcss, re.S).group(1)
    fn = 'inter-%s-wght-normal.woff2' % sub; shutil.copy(F + 'files/' + fn, OUT + '/assets/fonts/' + fn)
    faces.append(m.replace("'Inter Variable'", "'Inter'").replace('./files/', 'fonts/'))
app_css = ('.boot{display:flex;flex-direction:column;align-items:center;gap:14px;color:var(--muted);font-size:15px;padding:30vh 24px 60px;text-align:center}'
           '.boot .bt{width:min(320px,80vw);height:6px;border-radius:3px;background:var(--card);overflow:hidden}.boot .bt i{display:block;height:100%;width:0;background:var(--gold);transition:width .2s}'
           # chừa chỗ cho banner quảng cáo ở đáy màn hình
           'body{padding-bottom:var(--ad-h,0px)}.toast{bottom:calc(18px + var(--ad-h,0px))}'
           # trong ứng dụng không cho chọn bôi đen chữ ở nút bấm, bỏ viền chạm
           '*{-webkit-tap-highlight-color:transparent}')
open(OUT + '/assets/styles.css', 'w').write('\n'.join(faces) + '\n' + css.strip() + '\n' + app_css + '\n')
v = hashlib.sha256(js.encode() + css.encode()).hexdigest()[:10]
boot = '''// Tải ngân hàng câu hỏi có sẵn trong ứng dụng (JSON nén gzip), giải nén rồi khởi động.
(async()=>{
const V='%s',SIZE=%d,msg=document.getElementById('boot-msg'),bar=document.getElementById('boot-bar');
const say=t=>{if(msg)msg.textContent=t},pct=p=>{if(bar)bar.style.width=Math.min(100,Math.round(p*100))+'%%'};
const load=src=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=src+'?v='+V;s.onload=ok;s.onerror=()=>no(new Error(src));document.body.appendChild(s)});
try{
  const r=await fetch('assets/bank.bin?v='+V);if(!r.ok)throw new Error('HTTP '+r.status);
  const buf=new Uint8Array(await r.arrayBuffer());pct(1);let txt;
  if(buf[0]===0x1f&&buf[1]===0x8b){
    if('DecompressionStream' in window)txt=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    else{await load('assets/gunzip.js');txt=new TextDecoder().decode(fflate.gunzipSync(buf))}
  }else txt=new TextDecoder().decode(buf);
  window.__BANK=JSON.parse(txt);
  await load('assets/bank-init.js');await load('assets/app-ui.js');
}catch(e){say('Không mở được ngân hàng câu hỏi. Hãy đóng ứng dụng rồi mở lại.');const b=document.getElementById('boot-retry');if(b){b.hidden=false;b.onclick=()=>location.reload()}}
})();
''' % (v, len(gz))
for n, c in {'app-core.js': core, 'bank-init.js': bank_init, 'app-ui.js': ui, 'boot.js': boot}.items():
    open(OUT + '/assets/' + n, 'w').write(c.strip() + '\n')
    r = subprocess.run(['node', '--check', OUT + '/assets/' + n], capture_output=True, text=True); assert r.returncode == 0, (n, r.stderr[:300])
shutil.copy(PKG + '/node_modules/fflate/umd/index.js', OUT + '/assets/gunzip.js')
shutil.copy(PKG + '/brand/favicon.svg', OUT + '/favicon.svg')
# Nội dung chỉ nằm trong ứng dụng; cho phép script nội tuyến vì Capacitor chèn cầu nối gốc trên WebView cũ.
CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self' " + API.rstrip('/') + "; base-uri 'none'; form-action 'none'"
# Báo "đang online" cho trang quản trị: mã phiên ngẫu nhiên theo lần mở ứng dụng, 60 giây một lần khi đang mở
PING = r"""(function(){var k='ttyk-sid',s,last=0;try{s=sessionStorage.getItem(k)}catch(e){}
if(!s){var c='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789',a=new Uint8Array(24);crypto.getRandomValues(a);s='';for(var i=0;i<24;i++)s+=c[a[i]%c.length];try{sessionStorage.setItem(k,s)}catch(e){}}
function ping(){if(document.visibilityState==='hidden')return;var n=Date.now();if(n-last<45000)return;last=n;
var h={'Content-Type':'application/json','X-Requested-With':'ttyk'},t='';try{t=localStorage.getItem('ttyk-token')||''}catch(e){}if(t)h.Authorization='Bearer '+t;
fetch(String(window.TTYK_API||'').replace(/\/$/,'')+'/api/ping',{method:'POST',headers:h,body:JSON.stringify({s:s}),credentials:'omit'}).catch(function(){})}
setTimeout(ping,3000);setInterval(ping,60000);document.addEventListener('visibilitychange',ping)})();
"""
html = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" id="vp" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>/* Android: để hệ thống chừa chỗ cho thanh trạng thái, thanh điều hướng (tràn viền an toàn) */if(/Android/i.test(navigator.userAgent))document.getElementById('vp').setAttribute('content','width=device-width, initial-scale=1')</script>
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>Thi Thử Y Khoa</title>
<meta name="theme-color" content="#0B1F3A">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/styles.css?v={v}">
</head>
<body>
<div id="app"><div class="boot"><div class="bt"><i id="boot-bar"></i></div><span id="boot-msg">Đang mở ngân hàng câu hỏi…</span><button class="btn sm ghost" id="boot-retry" hidden>Thử lại</button></div></div>
<script src="assets/app-config.js?v={v}"></script>
<script src="assets/app-core.js?v={v}"></script>
<script src="assets/boot.js?v={v}"></script>
<script src="assets/native.js?v={v}"></script>
</body>
</html>
'''
open(OUT + '/index.html', 'w').write(html)
open(OUT + '/assets/app-config.js', 'w').write('// Cấu hình của ứng dụng di động\nwindow.TTYK_APP=true;\nwindow.TTYK_API=' + json.dumps(API) + ';\n' + PING)
tot = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
print('www built', v, 'bank', len(gz), 'total', tot)
