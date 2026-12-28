"""Tiện ích Chrome + Shopee GIẢ: chưa đăng nhập -> Shopee chuyển ngay sang accounts.shopee.vn (mất dấu #ketoan trên địa chỉ)
-> tiện ích tự điền tài khoản đã lưu, bấm Đăng nhập, quay về đơn hàng và chạy xuất. Chưa thử trên Shopee thật."""
import json, os, subprocess, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
goc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOI = []


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.urlparse(self.path)
        if q.path == "/api/san-tmdt/tk-mot-lan":
            ma = urllib.parse.parse_qs(q.query)["t"][0]
            if ma in DOI:                       # mã chỉ dùng 1 lần
                self.send_response(404); self.end_headers(); return
            DOI.append(ma)
            b = json.dumps({"san": "shopee", "user": "0900000000", "pass": "mk-thu", "ten_shop": ""}).encode()
        else:
            b = b"{}"
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)

    do_POST = do_GET

    def log_message(self, *a):
        pass


srv = HTTPServer(("127.0.0.1", 0), H); cong = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

JS = r"""
const { chromium } = require('playwright'), os = require('os'), fs = require('fs'), path = require('path');
const ORDER = 'https://banhang.shopee.vn/portal/sale/order';
const DON = cho => `<meta charset=utf-8><script>if(!/dn=1/.test(document.cookie))setTimeout(()=>location.replace('https://accounts.shopee.vn/seller/login?next='+encodeURIComponent('${ORDER}')),${cho})</script><h1>Đơn hàng</h1>`;
const DN = cham => `<meta charset=utf-8><div id=f></div><script>setTimeout(()=>{ f.innerHTML='<input type=text placeholder="Email/Số điện thoại/Tên đăng nhập" id=u><input type=password placeholder="Mật khẩu" id=p><button id=b>ĐĂNG NHẬP</button>';
  b.onclick=()=>{localStorage.setItem('gui',u.value+'|'+p.value);document.cookie='dn=1;domain=.shopee.vn;path=/';location.href='${ORDER}?is_from_login=true'} }, ${cham})</script>`;
(async () => {
  const kq = [];
  // [lệnh thêm vào địa chỉ, sàn đợi bao lâu mới chuyển sang trang đăng nhập, ô mật khẩu hiện sau bao lâu]
  for (const [them, choDon, chamDn] of [['&kt=ma0', 0, 3500], ['&kt=ma1&gd=1', 0, 3500], ['&kt=ma2&gd=1', 2500, 200], ['', 0, 0], ['', 2500, 0]]) {
    const ctx = await chromium.launchPersistentContext(fs.mkdtempSync(path.join(os.tmpdir(), 'ti-')), { channel: 'chromium', args: ['--disable-extensions-except=' + process.env.TI, '--load-extension=' + process.env.TI] });
    if (!ctx.serviceWorkers().length) await ctx.waitForEvent('serviceworker');
    await ctx.route(/^https:\/\/(banhang|accounts)\.shopee\.vn\//, r => r.fulfill({ contentType: 'text/html; charset=utf-8', body: r.request().url().includes('accounts.') ? DN(chamDn) : DON(choDon) }));
    const pg = await ctx.newPage();
    await pg.goto(ORDER + '#ketoan-xuat' + them + '&p=' + process.env.PORT);
    if (!them) {      // tài khoản chưa lưu mật khẩu: người dùng tự đăng nhập (chậm một lúc)
      await pg.waitForSelector('#u', { timeout: 30000 });
      await pg.waitForTimeout(2500);
      await pg.fill('#u', '0900000000'); await pg.fill('#p', 'mk-thu'); await pg.click('#b');
    }
    let bao = '';
    try {
      await pg.waitForFunction(() => location.host === 'banhang.shopee.vn' && /nhận lệnh xuất đơn|nút Xuất|Xuất/.test((document.getElementById('ketoan-bao') || {}).textContent || ''), null, { timeout: 40000 });
    } catch (e) { }
    bao = await pg.evaluate(() => (document.getElementById('ketoan-bao') || {}).textContent || '');
    const url = pg.url();
    await pg.goto('https://accounts.shopee.vn/seller/login');
    kq.push({ url, bao, gui: await pg.evaluate(() => localStorage.getItem('gui')) });
    await ctx.close();
  }
  console.log('@@' + JSON.stringify(kq));
})();
"""
f = os.path.join(tempfile.mkdtemp(), "t.js"); open(f, "w", encoding="utf-8").write(JS)
env = dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules", PORT=str(cong), TI=os.path.join(goc, "tien_ich_chrome", "xuat_don_tmdt"))
p = subprocess.run(["node", f], capture_output=True, text=True, env=env, timeout=420)
dd = [x for x in p.stdout.splitlines() if x.startswith("@@")]
assert dd, p.stdout + p.stderr
for x in json.loads(dd[0][2:]):
    assert x["url"].startswith("https://banhang.shopee.vn/portal/sale/order?is_from_login=true") and x["gui"] == "0900000000|mk-thu" and "Xuất" in x["bao"] and "không có lệnh" not in x["bao"], x      # đã thực sự chạy xuất đơn
assert DOI == ["ma0", "ma1", "ma2"], DOI
print("PASS: sàn đòi đăng nhập ở địa chỉ khác -> tiện ích tự đăng nhập bằng tài khoản đã lưu rồi chạy tiếp (cả hồ sơ Chrome riêng, sàn chuyển trang chậm, hoặc tự đăng nhập tay).")
