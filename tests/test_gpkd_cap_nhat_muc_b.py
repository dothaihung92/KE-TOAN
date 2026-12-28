import io, json, os, subprocess, sys, tempfile, zipfile
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import gpkd_soan as g

# Chỉ CẬP NHẬT thông tin (địa chỉ ghi lại theo đơn vị hành chính mới sau sáp nhập + thông tin người đại diện pháp luật/thành viên):
# Mẫu 12 chỉ giữ mục B (Bổ sung, cập nhật thông tin) theo đúng bộ hồ sơ thực tế (PACI), KHÔNG soạn Quyết định.
DU = {"loai": ["cap_nhat"], "dn": {"ten": "CÔNG TY TNHH CÔNG NGHỆ PACI", "ma_so": "0316485079", "co_quan": "Phòng đăng ký kinh doanh Thành phố Hồ Chí Minh",
      "loai_hinh": "Công ty trách nhiệm hữu hạn hai thành viên trở lên"}, "hien_tai": {"dd_ho_ten": "NGUYỄN QUỐC ĐẠT", "ngay_cap_gcn": "01/01/2020"},
      "cap_nhat": {"dia_chi": {"so_nha": "18/02 Trần Thị Do", "xa": "Phường Tân Thới Hiệp", "tinh": "Thành phố Hồ Chí Minh"},
                   "nguoi": [{"ho_ten": "Nguyễn Quốc Đạt", "gioi_tinh": "Nam", "ngay_sinh": "1986-04-12", "cccd": "066086014123", "ngay_cap": "26/08/2024",
                              "noi_cap": "Cục Cảnh Sát Quản Lý Hành Chính Về Trật Tự Xã Hội", "dia_chi": "18/02 Trần Thị Do, Phường Tân Thới Hiệp, TP Hồ Chí Minh, Việt Nam"},
                             {"ho_ten": "Võ Thị Huỳnh Như", "gioi_tinh": "Nữ", "ngay_sinh": "02/09/1986", "cccd": "083186013788", "ngay_cap": "21/08/2022", "noi_cap": "Cục Cảnh Sát QLHC Về TTXH"},
                             {"ho_ten": "  ", "cccd": "x"}]}}
d = g.soan_mau12(DU, {})
t = [p.text for p in d.paragraphs if p.text.strip()]
i = t.index("1. Cập nhật địa chỉ trụ sở chính công ty:")
assert t[i - 1].startswith("B. BỔ SUNG, CẬP NHẬT THÔNG TIN ĐĂNG KÝ DOANH NGHIỆP"), t[i - 1]
assert t[i + 1:i + 4] == ["Số nhà/phòng, ngách/hẻm, ngõ/kiệt, đường/phố/đại lộ, tổ/xóm/ấp/thôn: 18/02 Trần Thị Do", "Xã/Phường/Đặc khu: Phường Tân Thới Hiệp",
                          "Tỉnh/Thành phố trực thuộc trung ương: Thành phố Hồ Chí Minh"], t[i:i + 5]
assert t[i + 4] == "2. Cập nhật thông tin đại diện pháp luật và thành viên:" and t[i + 5] == "1/ Họ và tên: NGUYỄN QUỐC ĐẠT", t[i + 4:i + 7]
assert t[i + 6:i + 14] == ["Giới tính: Nam", "Sinh ngày: 12/04/1986", "Dân tộc: Kinh", "Quốc tịch: Việt Nam", "Số giấy tờ pháp lý của cá nhân: 066086014123", "Ngày cấp: 26/08/2024",
                           "Nơi cấp: Cục Cảnh Sát Quản Lý Hành Chính Về Trật Tự Xã Hội", "Địa chỉ thường trú: 18/02 Trần Thị Do, Phường Tân Thới Hiệp, TP Hồ Chí Minh, Việt Nam"], t[i + 6:i + 14]
assert "2/ Họ và tên: VÕ THỊ HUỲNH NHƯ" in t and "Giới tính: Nữ" in t and not any(x.startswith("3/ ") for x in t), t
assert not any(re.fullmatch(r"[…\.\s]+", x) for x in t for re in [__import__("re")]), "đoạn chấm của mục B đã được thay"
for muc in ("ĐĂNG KÝ THAY ĐỔI TÊN", "ĐĂNG KÝ THAY ĐỔI ĐỊA CHỈ", "ĐĂNG KÝ THAY ĐỔI THÀNH VIÊN", "ĐĂNG KÝ THAY ĐỔI VỐN", "THÔNG BÁO THAY ĐỔI NGÀNH", "C. ĐỀ NGHỊ HIỆU ĐÍNH"):
    assert not any(x.startswith(muc) for x in t), muc
# TNHH 1 thành viên: tiêu đề mục B ghi "chủ sở hữu và người đại diện theo pháp luật" (không có "thành viên")
DU1 = json.loads(json.dumps(DU)); DU1["dn"]["loai_hinh"] = "Công ty trách nhiệm hữu hạn một thành viên"
t1 = [p.text for p in g.soan_mau12(DU1, {}).paragraphs if p.text.strip()]
assert "2. Cập nhật thông tin chủ sở hữu và người đại diện theo pháp luật:" in t1 and not any("và thành viên:" in x for x in t1), t1
print("PASS 1b: TNHH 1TV -> mục B ghi 'Cập nhật thông tin chủ sở hữu và người đại diện theo pháp luật'; 2TV trở lên giữ 'đại diện pháp luật và thành viên'.")
print("PASS 1: Mẫu 12 chỉ giữ mục B: '1. Cập nhật địa chỉ…' (3 dòng) + '2. Cập nhật thông tin đại diện pháp luật và thành viên' kèm từng người (đúng bộ hồ sơ mẫu).")

# chỉ cập nhật địa chỉ / chỉ người
du2 = json.loads(json.dumps(DU)); du2["cap_nhat"]["nguoi"] = []
t2 = [p.text for p in g.soan_mau12(du2, {}).paragraphs if p.text.strip()]
assert "1. Cập nhật địa chỉ trụ sở chính công ty:" in t2 and not any(x.startswith("2. Cập nhật thông tin đại diện") for x in t2)
du3 = json.loads(json.dumps(DU)); du3["cap_nhat"]["dia_chi"] = {}
t3 = [p.text for p in g.soan_mau12(du3, {}).paragraphs if p.text.strip()]
assert "1. Cập nhật thông tin đại diện pháp luật và thành viên:" in t3 and not any("Cập nhật địa chỉ trụ sở" in x for x in t3)
print("PASS 2: chỉ địa chỉ / chỉ người -> đánh số mục 1 đúng, không ghi phần để trống.")

# cập nhật SỐ ĐIỆN THOẠI: mục đánh số kế tiếp sau địa chỉ, trước phần người
du5 = json.loads(json.dumps(DU)); du5["cap_nhat"]["dien_thoai"] = " 0938 688 227 "
t5 = [p.text for p in g.soan_mau12(du5, {}).paragraphs if p.text.strip()]
k = t5.index("2. Cập nhật số điện thoại:")
assert t5[k + 1] == "Số điện thoại: 0938 688 227" and t5[k + 2] == "3. Cập nhật thông tin đại diện pháp luật và thành viên:", t5[k:k + 3]
du6 = json.loads(json.dumps(DU)); du6["cap_nhat"] = {"dien_thoai": "0909123456"}
t6 = [p.text for p in g.soan_mau12(du6, {}).paragraphs if p.text.strip()]
assert "1. Cập nhật số điện thoại:" in t6 and "Số điện thoại: 0909123456" in t6 and not any("Cập nhật địa chỉ" in x or "đại diện pháp luật và thành viên:" in x for x in t6)
assert not any("điện thoại" in x.lower() and "Cập nhật" in x for x in [p.text for p in g.soan_mau12(DU, {}).paragraphs])      # không nhập thì không ghi
# cập nhật E-MAIL: đứng sau số điện thoại, trước phần người; không nhập thì không ghi
du7 = json.loads(json.dumps(du5)); du7["cap_nhat"]["email"] = " ketoan@vidu.vn "
t7 = [p.text for p in g.soan_mau12(du7, {}).paragraphs if p.text.strip()]
k = t7.index("3. Cập nhật thư điện tử (E-mail):")
assert t7[k + 1] == "Thư điện tử: ketoan@vidu.vn" and t7[k + 2] == "4. Cập nhật thông tin đại diện pháp luật và thành viên:" and t7.index("2. Cập nhật số điện thoại:") < k, t7[k - 3:k + 3]
assert not any("Cập nhật thư điện tử" in x for x in t5)
print("PASS 2b: cập nhật số điện thoại ghi ở mục B (đánh số kế tiếp), chỉ ghi khi có nhập.")

# cùng 'Bổ sung' tự do: vẫn điền các dòng chấm còn lại
du4 = json.loads(json.dumps(DU)); du4["loai"] = ["cap_nhat", "bo_sung"]; du4["bo_sung"] = {"noi_dung": "Cập nhật email liên hệ; Cập nhật số điện thoại"}
t4 = [p.text for p in g.soan_mau12(du4, {}).paragraphs if p.text.strip()]
assert "Cập nhật email liên hệ" in t4 and "Cập nhật số điện thoại" in t4 and "1. Cập nhật địa chỉ trụ sở chính công ty:" in t4
print("PASS 3: kết hợp 'Bổ sung, cập nhật' tự do: các ý tự do vẫn ghi sau phần cập nhật có cấu trúc.")

# gói hồ sơ: có Mẫu 12, KHÔNG có Quyết định/Mẫu 15/I-6/hợp đồng
zb, ten_zip, cb = g.tao_ho_so(DU, {})
ten = zipfile.ZipFile(io.BytesIO(zb)).namelist()
assert any(n.startswith("Mau12_") for n in ten) and not any(n.startswith(("Quyet_dinh", "Mau15", "Mau6_", "Hop_dong")) for n in ten), ten
print("PASS 4: gói hồ sơ chỉ có Mẫu 12 (mục B) + danh mục, không soạn Quyết định.", sorted(ten))

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const pg = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  const loi = []; pg.on('pageerror', e => loi.push(String(e)));
  await pg.goto('file://' + process.env.INDEX);
  await pg.evaluate(() => {
    current = 7; gpkdCid = 7; gpkdKhoi = []; gpkdNap = async () => {};
    api = async (p) => { if (p.startsWith('/api/gpkd-soan/nganh')) return { nganh: [], nguon: '' }; if (p.startsWith('/api/gpkd-soan/mau')) return { bien: {}, mau_rieng: [] }; return {}; };
    for (const id of ['nhapLieuHome', 'nhapLieuContent', 'nhapLieuBody']) if (!document.getElementById(id)) { const d = document.createElement('div'); d.id = id; document.body.appendChild(d); }
  });
  await pg.evaluate('moSoanGpkd()');
  await pg.waitForSelector('#ssL_cap_nhat', { state: 'attached' });
  await pg.evaluate(() => {
    ssHienTrang = { dia_chi: { so_nha: '18/02 Trần Thị Do', xa: 'Phường Tân Thới Hiệp', tinh: 'Thành phố Hồ Chí Minh' }, dai_dien: [{ ho_ten: 'NGUYỄN QUỐC ĐẠT', cccd: '066086014123', chuc_danh: 'Giám đốc' }],
      thanh_vien: [{ ho_ten: 'NGUYỄN QUỐC ĐẠT', cccd: '066086014123', gioi_tinh: 'Nam', ngay_sinh: '12/04/1986', ngay_cap: '26/08/2024', noi_cap: 'Cục CSQLHC', dia_chi: '18/02 Trần Thị Do', von: '1' },
                   { ho_ten: 'VÕ THỊ HUỲNH NHƯ', cccd: '083186013788', gioi_tinh: 'Nữ', ngay_sinh: '02/09/1986', von: '1' }] };
    ssTv = { ht: ssHienTrang.thanh_vien.map(x => ({ ...x })), moi: [] };
    document.getElementById('ssL_cap_nhat').checked = true; ssHienCacMuc();
  });
  const r = await pg.evaluate(() => { const d = ssThuThap(); return { loai: d.loai, cn: d.cap_nhat, dc: document.getElementById('ssCnDc_xa').value, n: document.querySelectorAll('#ssCapNhatBox input[id^=ssCnN_]').length }; });
  await pg.evaluate("(()=>{let e=document.getElementById('ssCapNhatBox');while(e&&e!==document.body){if(getComputedStyle(e).display==='none')e.style.display='block';e=e.parentElement}})()");
  await pg.fill('#ssCnDc_xa', 'Phường Mới');
  r.sau = await pg.evaluate(() => ssThuThap().cap_nhat.dia_chi.xa);
  await pg.evaluate(() => { ssHienTrang.dia_chi.dien_thoai = '0914000000'; ssHienTrang.dia_chi.email = 'cu@vidu.vn'; ssCnLayDtHt(); ssCnLayEmailHt(); });
  r.lay = await pg.evaluate(() => [document.getElementById('ssCn_dien_thoai').value, document.getElementById('ssCn_email').value]);
  await pg.fill('#ssCn_email', 'moi@vidu.vn');
  r.dien = await pg.evaluate(() => ssTaoDuLieuDien().nhom.filter(n => n.ten === 'Cập nhật địa chỉ trụ sở chính').flatMap(n => n.truong).filter(t => t.ten === 'Thư điện tử').map(t => t.gia_tri));
  r.loi = loi;
  console.log('@@' + JSON.stringify(r));
  await b.close();
})();
"""
tmp = tempfile.mkdtemp(); f = os.path.join(tmp, "t.js"); open(f, "w", encoding="utf-8").write(JS)
env = dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules", INDEX=os.path.join(_REPO_ROOT, "static", "index.html"))
if os.path.exists("/opt/pw-browsers/chromium"):
    env["CHROME"] = "/opt/pw-browsers/chromium"
p = subprocess.run(["node", f], capture_output=True, text=True, env=env, timeout=120)
dd = [x for x in p.stdout.splitlines() if x.startswith("@@")]
assert dd, p.stdout + p.stderr
r = json.loads(dd[0][2:])
assert r["loai"] == ["cap_nhat"] and r["dc"] == "Phường Tân Thới Hiệp" and r["n"] == 18, r          # 2 người x 9 ô (người đại diện trùng thành viên đã gộp)
assert [x["ho_ten"] for x in r["cn"]["nguoi"]] == ["NGUYỄN QUỐC ĐẠT", "VÕ THỊ HUỲNH NHƯ"] and r["cn"]["nguoi"][0]["ngay_sinh"] == "12/04/1986" and r["sau"] == "Phường Mới", r
assert not [e for e in r["loi"] if "Failed to fetch" not in e], r["loi"]
assert r["lay"] == ["0914000000", "cu@vidu.vn"] and r["dien"] == ["moi@vidu.vn"], r
print("PASS 5: giao diện: tick 'Chỉ CẬP NHẬT thông tin' -> tự điền địa chỉ + người đại diện/thành viên hiện tại (gộp trùng), sửa được từng ô, dữ liệu đi vào hồ sơ.")

# Mục CSHHL của Mẫu 12: CẬP NHẬT/BỔ SUNG (DN thành lập trước 01/7/2025) -> mục b); THAY ĐỔI -> mục a)
def muc_cshhl(**kw):
    du = {"loai": ["cshhl"], "dn": {"ten": "Cty", "ma_so": "1", "loai_hinh": "Công ty TNHH một thành viên"}, "hien_tai": {"ngay_cap_gcn": "04/09/2018"},
          "cshhl_ds": {"ht": [], "moi": [{"ho_ten": "A", "truc_tiep": "100"}]}}
    du.update(kw)
    chuan = lambda x: " ".join(__import__("unicodedata").normalize("NFC", x).split())
    return [chuan(p.text) for p in g.soan_mau12(du, {}).paragraphs if chuan(p.text).startswith(("a) Trường hợp doanh nghiệp có sự thay đổi", "b) Đối với doanh nghiệp được thành lập"))]
b_ = muc_cshhl()                                           # tự chọn: thành lập 2018 (< 01/7/2025) -> b)
assert len(b_) == 1 and b_[0].startswith("b) Đối với doanh nghiệp được thành lập trước ngày 01/7/2025, doanh nghiệp bổ sung thông tin về chủ sở hữu hưởng lợi") and "Luật số 76/2025/QH15" in b_[0] and b_[0].endswith("Gửi kèm."), b_
a_ = muc_cshhl(loai=["cshhl", "chu_so_huu"])   # có ĐỔI chủ sở hữu/thành viên -> a) (không đổi chủ sở hữu -> b), không phụ thuộc ngày thành lập
assert muc_cshhl(hien_tai={"ngay_cap_gcn": "10/10/2025"})[0].startswith("b)")
assert len(a_) == 1 and a_[0].startswith("a) Trường hợp doanh nghiệp có sự thay đổi thông tin về chủ sở hữu hưởng lợi"), a_
assert muc_cshhl(cshhl_kieu="a")[0].startswith("a)") and muc_cshhl(loai=["cshhl", "chu_so_huu"], cshhl_kieu="b")[0].startswith("b)")
print("PASS 6: Mẫu 12 mục CSHHL: cập nhật/bổ sung -> chỉ mục b) (Luật 76/2025/QH15); thay đổi -> chỉ mục a); tự chọn theo ngày thành lập hoặc chọn tay.")
print("ALL DONE")
