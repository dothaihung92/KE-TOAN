import json, os, subprocess, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import server

# Nút "Điền dữ liệu GPKD" — THÀNH LẬP CHI NHÁNH. Dữ liệu lấy đúng từ static/index.html. CHƯA có ảnh các khối này trên cổng thật:
# trang giả dùng tên mục/ô theo Mẫu số 17; ô chọn thuế và hạch toán theo ảnh cổng (radio, danh sách xổ xuống).
LOG = []
MENU = '<div id=menu><a href="/ten">Tên chi nhánh</a> <a href="/dc">Địa chỉ</a> <a href="/nd">Người đứng đầu chi nhánh</a> <a href="/thue">Thông tin về thuế</a></div>'
TRANG = {
    "/ten": "<table><tr><td>Tên chi nhánh viết bằng tiếng Việt*:</td><td><input id=ten></td></tr><tr><td>Tên chi nhánh viết tắt:</td><td><input id=vt></td></tr></table>",
    "/dc": "<table><tr><td>Tỉnh/Thành phố*:</td><td><select id=tinh><option value=''></option><option value=79>Thành phố Hồ Chí Minh</option></select></td></tr>"
           "<tr><td>Xã/Phường*:</td><td><select id=xa><option value=''></option><option value=1>Phường Bình Trưng</option></select></td></tr>"
           "<tr><td>Số nhà/đường:</td><td><input id=sonha></td></tr></table>",
    "/nd": "<table><tr><td>Họ và tên*:</td><td><input id=ht></td></tr><tr><td>Giới tính:</td><td><select id=gt><option></option><option>Nam</option><option>Nữ</option></select></td></tr>"
           "<tr><td>Ngày, tháng, năm sinh:</td><td><input id=ns></td></tr><tr><td>Số định danh cá nhân:</td><td><input id=cc></td></tr></table>",
    "/thue": "<table><tr><td>Hình thức hạch toán kế toán về kết quả kinh doanh:</td><td><select id=hach><option></option><option>Hạch toán độc lập</option><option>Hạch toán phụ thuộc</option></select></td></tr>"
             "<tr><td>Ngày bắt đầu năm tài chính:</td><td><input id=namtc></td></tr><tr><td>Tổng số lao động:</td><td><input id=ld></td></tr></table>"
             "<fieldset><legend>Phương pháp tính thuế</legend><input type=radio name=pp id=p1><label for=p1>Khấu trừ</label><br>"
             "<input type=radio name=pp id=p2><label for=p2>Trực tiếp trên GTGT</label><br><input type=radio name=pp id=p3><label for=p3>Trực tiếp trên doanh số</label></fieldset>",
}


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        LOG.append(self.path)
        p = urllib.parse.urlparse(self.path).path
        b = ("<meta charset=utf-8>" + MENU + TRANG.get(p, "<table><tr><td>Hình thức đăng ký:</td><td>Thành lập chi nhánh</td></tr></table>")
             + "<p>" + "x " * 60 + "</p><input type=button id=luu value='Lưu' onclick=\"fetch('/LUU')\">").encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a):
        pass


srv = HTTPServer(("127.0.0.1", 0), H); cong = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
LAY = r"""
const fs=require('fs');const src=fs.readFileSync(process.env.INDEX,'utf8');
const lay=(ten)=>{const i=src.indexOf('function '+ten+'(');let d=0,j=src.indexOf('{',i);for(let k=j;k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'){d--;if(d===0)return src.slice(i,k+1)}}};
const code=['ssNgayVn','ssTachDiaChiJs','ssKhoiDienCoSan','ssNhomLapCn','ssTaoDuLieuDien'].map(lay).join('\n');
const f=new Function('du',`const window={};const SS_KHOI_DIEN={};const SS_KHOI_DIEN_CN={};const ssCheDoCn=false;const ssNganh={them:[],bo:[],sua:[]};const ssThuThap=()=>du;${code};return ssTaoDuLieuDien()`);
console.log(JSON.stringify(f({loai:['lap_cn','ten'],ten:{viet:'Tên mới của công ty mẹ'},hien_tai:{dd_ho_ten:'Nguyễn Văn A'},
  lap_cn:{ten:'Chi nhánh Công ty TNHH Thử',ten_vt:'CN THỬ',so_nha:'A1',xa:'Phường Bình Trưng',tinh:'TP Hồ Chí Minh',nd_ngay_sinh:'1992-01-04',nd_gioi_tinh:'Nam',nd_cccd:'000000000001',
    nd_dia_chi:'99 Đường 5, Phường Ba, TP Hồ Chí Minh',hach_toan:'Phụ thuộc',lao_dong:'2',pp_gtgt:'Trực tiếp trên GTGT',bhxh:'Hàng tháng'},
  lap_cn_nganh:[{ma:'7730',ten:'Cho thuê',chinh:false},{ma:'6920',ten:'Kế toán',chinh:true}]})));
"""
f = os.path.join(tempfile.mkdtemp(), "lay.js"); open(f, "w", encoding="utf-8").write(LAY)
DL = json.loads(subprocess.run(["node", f], capture_output=True, text=True, env=dict(os.environ, INDEX=os.path.join(_REPO_ROOT, "static", "index.html")), check=True).stdout)
ten_nhom = [x["ten"] for x in DL["nhom"]]
assert ten_nhom == ["Tên chi nhánh", "Địa chỉ chi nhánh", "Ngành nghề kinh doanh (thêm 2)", "Người đứng đầu chi nhánh", "Thông tin về thuế"], ten_nhom      # mục "đổi tên" đang tick bị bỏ qua
assert DL["nhom"][2]["nganh"]["them"][1] == {"ma": "6920", "ten": "Kế toán", "chi_tiet": "", "chinh": True}
assert not any("Người đại diện theo pháp luật" in x["vao_khoi"] or x.get("xoa_cu") for x in DL["nhom"]), DL      # không đụng người đại diện, không xoá gì
assert any("ĐĂNG KÝ THÀNH LẬP CHI NHÁNH" in x for x in DL["nhac"])

js = urllib.parse.unquote(server.dkkd_bookmarklet_dien()[len("javascript:"):])
RUN = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const dl = JSON.parse(process.env.DL);
  const o = { '/ten': ['#ten', '#vt'], '/dc': ['#tinh', '#xa', '#sonha'], '/nd': ['#ht', '#gt', '#ns', '#cc'], '/thue': ['#hach', '#namtc', '#ld'] };
  const trang = ['/ten', '/dc', null, '/nd', '/thue'];
  for (let i = 0; i < trang.length; i++) {
    if (!trang[i]) continue;      // khối ngành nghề dùng chung mã đã kiểm ở test_gpkd_dien_cong_nganh
    const pg = await (await b.newContext()).newPage();
    pg.on('dialog', async d => { console.log('DIALOG ' + d.message()); await d.dismiss(); });
    await pg.goto('http://127.0.0.1:' + process.env.PORT + '/ov');
    await pg.evaluate(d => { Object.defineProperty(navigator, 'clipboard', { value: { readText: async () => d }, configurable: true }); }, JSON.stringify(Object.assign({}, dl, { nhom: [dl.nhom[i]] })));
    pg.evaluate(process.env.JS).catch(() => {});
    const w = await (await pg.waitForSelector('#__dkkdKhung iframe', { timeout: 60000 })).contentFrame();
    await w.waitForSelector('#__dkkdHoan', { timeout: 60000 });
    const gt = [];
    for (const s of o[trang[i]]) gt.push(await w.inputValue(s));
    if (trang[i] === '/thue') gt.push(await w.isChecked('#p2'));
    console.log('@@' + JSON.stringify(gt));
  }
  await b.close();
})();
"""
f = os.path.join(tempfile.mkdtemp(), "t.js"); open(f, "w", encoding="utf-8").write(RUN)
env = dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules", DL=json.dumps(DL), JS=js, PORT=str(cong))
if os.path.exists("/opt/pw-browsers/chromium"):
    env["CHROME"] = "/opt/pw-browsers/chromium"
p = subprocess.run(["node", f], capture_output=True, text=True, env=env, timeout=250)
dong = [json.loads(x[2:]) for x in p.stdout.splitlines() if x.startswith("@@")]
assert dong == [["CHI NHÁNH CÔNG TY TNHH THỬ", "CN THỬ"], ["79", "1", "A1"], ["NGUYỄN VĂN A", "Nam", "04/01/1992", "000000000001"],
                ["Hạch toán phụ thuộc", "", "2", True]], p.stdout + p.stderr
assert not any("LUU" in x for x in LOG), LOG
print("PASS: nút bookmark điền tên, địa chỉ, người đứng đầu, thuế của chi nhánh; không bấm Lưu.")
