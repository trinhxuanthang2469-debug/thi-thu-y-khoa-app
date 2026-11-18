# Dựng thư mục www/ của ứng dụng từ mã nguồn trang web (bản trước khi thêm mục Tin tức).
# Khác trang web: không gọi máy chủ, không tài khoản (kết quả lưu trên máy), không có mục Tin tức,
# chỉ dẫn liên kết sang trang chính thức của Hội đồng Y khoa Quốc gia.
# Chạy: python3 tools/build_app.py  (sau đó: npm run native && npx cap sync android)
import re, os, shutil, json, gzip, hashlib, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get('TTYK_SRC', '/home/claude/demo/index.lich.html')
PKG = os.environ.get('TTYK_PKG', '/home/claude/pkg')
OUT = ROOT + '/www'
s = open(SRC).read()

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# 1. Không dùng máy chủ: liên kết trang tĩnh trỏ ra website, bỏ gọi API
rep("const WEBPG=/^https?:$/.test(location.protocol)&&!(window.claude&&window.claude.use);", "const WEBPG=false;")
rep("if(!(window.claude&&window.claude.use)&&/^https?:$/.test(location.protocol)){try{const r=await fetch('api/me'", "if(false){try{const r=await fetch('api/me'")
# 2. Không tài khoản: luôn có một hồ sơ cục bộ để dùng đủ chức năng (chọn đề mục, thi thử, sổ câu sai)
rep("ST={mode:'local',ready:true}}catch(e){ST={mode:'mem',ready:true}}",
    "ST={mode:'local',ready:true}}catch(e){ST={mode:'mem',ready:true}}\n  if(!authed())P={username:'thiet-bi',name:'Người dùng',phone:'',email:'',spec:(P&&P.spec)||'',pwSalt:'',pwHash:'',verified:true};")
rep("""${authed()?`<span class="row">${ADMIN?'<a class="btn sm" href="/quan-tri/">Quản trị</a>':''}<a class="btn sm ghost" href="#dang-ky">${esc(P.username||P.name)}</a><button class="btn sm ghost" id="lo">Đăng xuất</button></span>`:`<span class="row"><a class="btn sm ghost" href="#dang-nhap">Đăng nhập</a><a class="btn sm" href="#dang-ky">Đăng ký</a></span>`}""", "")
rep("'#dang-nhap':signin,'#dang-ky':login,", "'#dang-nhap':home,'#dang-ky':home,")
rep("""[P.username,P.name,P.email,P.phone,P.spec].filter(Boolean).map(esc).join(' · ')+' · <a href="#dang-ky">Sửa thông tin</a>'""", "'Kết quả các lần luyện tập và thi thử trên thiết bị này.'")
rep("'Thông tin và kết quả chỉ lưu trên trình duyệt này.'", "'Kết quả chỉ lưu trên thiết bị này, không gửi lên máy chủ. Gỡ ứng dụng hoặc xóa dữ liệu ứng dụng sẽ làm mất kết quả.'")
rep("['Tôi có phải đăng ký hay trả phí không?','Bạn có thể làm thử ngay mà không cần tài khoản. Đăng ký miễn phí để chọn đề mục, thi thử tính giờ, lưu kết quả và ôn lại câu sai. Hiện mọi nội dung trên trang đều miễn phí.']",
    "['Ứng dụng có mất phí hay cần tài khoản không?','Ứng dụng miễn phí và không cần tài khoản. Ứng dụng có hiển thị quảng cáo để duy trì hoạt động.']")
# 3. Chân trang và phần tin chính thức
rep("""<strong style="color:#fff">Chính sách &amp; quy định</strong>${PLINKS().join('')}""",
    """<strong style="color:#fff">Ứng dụng</strong><a href="https://thithugphn.vn/chinh-sach-ung-dung/">Chính sách quyền riêng tư</a><a href="https://thithugphn.vn/">Trang web thithugphn.vn</a><a href="https://hoidongykhoaquocgia.vn/">Hội đồng Y khoa Quốc gia (trang chính thức)</a>""")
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
CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'"
html = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>Thi Thử Y Khoa</title>
<meta name="theme-color" content="#0B1F3A">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/styles.css?v={v}">
</head>
<body>
<div id="app"><div class="boot"><div class="bt"><i id="boot-bar"></i></div><span id="boot-msg">Đang mở ngân hàng câu hỏi…</span><button class="btn sm ghost" id="boot-retry" hidden>Thử lại</button></div></div>
<script src="assets/app-core.js?v={v}"></script>
<script src="assets/boot.js?v={v}"></script>
<script src="assets/native.js?v={v}"></script>
</body>
</html>
'''
open(OUT + '/index.html', 'w').write(html)
tot = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
print('www built', v, 'bank', len(gz), 'total', tot)
