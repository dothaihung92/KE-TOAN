import json, os, subprocess, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import server

# Nút "Điền dữ liệu GPKD" — TẠM NGỪNG: 2 ngày + lý do. Dữ liệu lấy đúng từ static/index.html. CHƯA có ảnh khối này trên cổng thật:
# trang giả dùng 2 kiểu tên ô khả dĩ; (a) vào khối qua menu, (b) người dùng đã mở sẵn đúng trang.
LOG = []
MENU = '<div id=menu><a href="/ov">Thông tin về hồ sơ</a> <a href="/tn">Tạm ngừng kinh doanh</a> <a href="/uq">Thông tin Ủy quyền</a></div>'
PAGES = {"/ov": MENU + "<table><tr><td>Hình thức đăng ký:</td><td>Tạm ngừng kinh doanh</td></tr></table>" + "x" * 100,
         "/tn": MENU + """<table><tr><td>Tạm ngừng từ ngày*:</td><td><input id=a></td></tr><tr><td>Đến hết ngày*:</td><td><input id=b></td></tr>
<tr><td>Lý do tạm ngừng:</td><td><textarea id=c></textarea></td></tr></table><input type=button id=luu value="Lưu">""",
         "/khac": """<div><h3>Thông tin khác</h3></div><table><tr><td>Từ ngày*:</td><td><input id=a></td></tr><tr><td>Đến ngày*:</td><td><input id=b></td></tr>
<tr><td>Lý do:</td><td><input id=c></td></tr></table>""" + "x" * 100}


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        LOG.append(self.path)
        b = ("<meta charset=utf-8>" + PAGES.get(urllib.parse.urlparse(self.path).path, PAGES["/ov"])).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a):
        pass


srv = HTTPServer(("127.0.0.1", 0), H); cong = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
LAY = r"""
const fs=require('fs');const src=fs.readFileSync(process.env.INDEX,'utf8');
const lay=(ten)=>{const i=src.indexOf('function '+ten+'(');let d=0,j=src.indexOf('{',i);for(let k=j;k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'){d--;if(d===0)return src.slice(i,k+1)}}};
const code=['ssNgayVn','ssKhoiDienCoSan','ssTaoDuLieuDien'].map(lay).join('\n');
const f=new Function('du',`const window={};const SS_KHOI_DIEN={};const SS_KHOI_DIEN_CN={};const ssCheDoCn=false;const ssNganh={them:[],bo:[],sua:[]};const ssThuThap=()=>du;const ssNhomThanhVien=()=>{},ssNhomCshhl=()=>{},ssNhomCapNhat=()=>{};${code};return ssTaoDuLieuDien()`);
console.log(JSON.stringify(f({loai:['tam_ngung'],tam_ngung:{tu_ngay:'07/01/2027',den_ngay:'04/04/2027',ly_do:'Hoạt động không tốt'}})));
"""
f = os.path.join(tempfile.mkdtemp(), "lay.js"); open(f, "w", encoding="utf-8").write(LAY)
DL = json.loads(subprocess.run(["node", f], capture_output=True, text=True, env=dict(os.environ, INDEX=os.path.join(_REPO_ROOT, "static", "index.html")), check=True).stdout)
assert [x["gia_tri"] for x in DL["nhom"][0]["truong"]] == ["07/01/2027", "04/04/2027", "Hoạt động không tốt"], DL
js = urllib.parse.unquote(server.dkkd_bookmarklet_dien()[len("javascript:"):])
RUN = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  for (const [trang, khung] of [['/ov', true], ['/khac', false]]) {
    const pg = await (await b.newContext()).newPage();
    pg.on('dialog', async d => { console.log('DIALOG ' + d.message()); await d.dismiss(); });
    await pg.goto('http://127.0.0.1:' + process.env.PORT + trang);
    await pg.evaluate(d => { Object.defineProperty(navigator, 'clipboard', { value: { readText: async () => d }, configurable: true }); }, process.env.DL);
    pg.evaluate(process.env.JS).catch(() => {});
    const w = khung ? (await (await pg.waitForSelector('#__dkkdKhung iframe', { timeout: 60000 })).contentFrame()) : pg;
    await w.waitForSelector('#__dkkdHoan', { timeout: 60000 });
    console.log('@@' + JSON.stringify([await w.inputValue('#a'), await w.inputValue('#b'), await w.inputValue('#c')]));
  }
  await b.close();
})();
"""
f = os.path.join(tempfile.mkdtemp(), "t.js"); open(f, "w", encoding="utf-8").write(RUN)
env = dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules", DL=json.dumps(DL), JS=js, PORT=str(cong))
if os.path.exists("/opt/pw-browsers/chromium"):
    env["CHROME"] = "/opt/pw-browsers/chromium"
p = subprocess.run(["node", f], capture_output=True, text=True, env=env, timeout=200)
dong = [json.loads(x[2:]) for x in p.stdout.splitlines() if x.startswith("@@")]
assert dong == [["07/01/2027", "04/04/2027", "Hoạt động không tốt"]] * 2, p.stdout + p.stderr
assert "/tn" in LOG and not any("luu" in x for x in LOG), LOG
print("PASS: nút bookmark điền 2 ngày + lý do tạm ngừng (qua menu và trên trang đang mở); không bấm Lưu.")
