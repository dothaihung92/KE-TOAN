"""Hồ sơ đăng ký thành lập chi nhánh: công ty TNHH 1 thành viên và từ 2 thành viên (dữ liệu giả). Chạy: python3 tests/test_gpkd_lap_cn.py"""
import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import docx
from docx.oxml.ns import qn
import gpkd_soan as g


def van(b):
    d = docx.Document(io.BytesIO(b))
    ra = [p.text for p in d.paragraphs]
    for tb in d.tables:
        for r in tb.rows:
            ra += [c.text for c in r.cells]
    return "\n".join(ra)


def du(loai_hinh, **them):
    d = {"loai": ["lap_cn"], "tao_uy_quyen": True,
         "dn": {"ten": "Công ty TNHH Thử Nghiệm", "ma_so": "0300000000", "loai_hinh": loai_hinh, "so_vb": "01", "dia_danh": "TP.HCM",
                "co_quan": "Phòng Đăng ký kinh doanh Thành phố Hồ Chí Minh", "ngay_lap": "02/01/2027"},
         "hien_tai": {"chu_so_huu": "Nguyễn Văn A", "dd_ho_ten": "Lê Văn C", "dd_chuc_danh": "Giám đốc", "dia_chi": "1 Đường Thử, Phường Một",
                      "ngay_cap_gcn": "10/05/2023"},
         "uy_quyen": {"ho_ten": "Trần Thị B", "so_giay_to": "000000000002"},
         "ht_nganh": [{"ma": "7730", "ten": "Cho thuê máy móc, thiết bị", "chi_tiet": "Cho thuê máy văn phòng"},
                      {"ma": "6920", "ten": "Hoạt động kế toán", "chinh": True}],
         "lap_cn": {"so_nha": "A1", "xa": "Phường Hai", "tinh": "TP Hồ Chí Minh", "nd_ngay_sinh": "4/1/1992", "nd_gioi_tinh": "Nam",
                    "nd_cccd": "000000000001", "nd_dia_chi": "99 Đường 5, Phường Ba, TP Hồ Chí Minh"}}
    d.update(them)
    return d


def goi(d):
    zb, ten, cb = g.tao_ho_so(d)
    assert ten == "Ho_so_thanh_lap_chi_nhanh_0300000000.zip", ten
    z = zipfile.ZipFile(io.BytesIO(zb))
    return z, z.namelist(), cb


# ---------- 1 thành viên: Giấy đề nghị + Quyết định chủ sở hữu + Giấy ủy quyền
z, names, cb = goi(du("Công ty TNHH một thành viên"))
assert [n.split("_")[0] for n in names] == ["1", "2", "3", "00"], names
gdn = van(z.read(names[0]))
for s in ("Đăng ký hoạt động chi nhánh với các nội dung sau", "CHI NHÁNH CÔNG TY TNHH THỬ NGHIỆM", "0300000000", "A1", "Phường Hai",
          "LÊ VĂN C", "04/01/1992", "000000000001", "99 Đường 5", "Phường Ba", "7730", "Cho thuê máy văn phòng", "6920",
          "☒ Hàng tháng", "Tổng số lao động (dự kiến): 2", "Áp dụng từ ngày 01/01 đến ngày 31/12", "5. Thông tin đăng ký thuế",
          "6. Thông tin về việc đóng bảo hiểm xã hội", "- Chi nhánh nằm trong", "Kính gửi: Phòng Đăng ký kinh doanh Thành phố Hồ Chí Minh"):
    assert s in gdn, (s, gdn)
for s in ("văn phòng đại diện", "địa điểm kinh doanh", "Chi nhánh chủ quản", "chứng khoán", "Nội dung hoạt động (chỉ"):
    assert s not in gdn, (s, gdn)
dgdn = docx.Document(io.BytesIO(z.read(names[0])))
nganh = next(tb for tb in dgdn.tables if tb.rows[0].cells[0].text.strip() == "STT" and len(tb.columns) == 4 and "Mã ngành" in tb.rows[0].cells[2].text)
assert [r.cells[3].text for r in nganh.rows[1:]] == ["", "X"]


def dau_tick(b):
    d = docx.Document(io.BytesIO(b))
    ps = ["".join(t.text or "" for t in p.iter(qn("w:t"))).strip() for p in d.element.body.iter(qn("w:p"))]
    i = ps.index("Hạch toán độc lập")
    j = ps.index("Hạch toán phụ thuộc")
    return "☒" in " ".join(ps[i + 1:i + 3]), "☒" in " ".join(ps[j + 1:j + 3])


assert dau_tick(z.read(names[0])) == (True, False)
qd = van(z.read(names[1]))
for s in ("CHỦ SỞ HỮU", "đã được thông qua ngày 10/05/2023", "Căn cứ nhu cầu hoạt động", "ĐĂNG KÝ THÀNH LẬP CHI NHÁNH", "A1, Phường Hai, TP Hồ Chí Minh",
          "Ông/Bà LÊ VĂN C (người đại diện theo pháp luật)", "Nơi nhận", "NGUYỄN VĂN A", "6920"):
    assert s in qd, (s, qd)
assert "HỘI ĐỒNG THÀNH VIÊN" not in qd
uq = van(z.read(names[2]))
for s in ("Ông (Bà): LÊ VĂN C", "Chức danh: Giám đốc", "Là người đại diện theo pháp luật của CÔNG TY TNHH THỬ NGHIỆM", "TRẦN THỊ B"):
    assert s in uq, (s, uq)

# ---------- từ 2 thành viên: thêm Biên bản họp HĐTV, Quyết định của HĐTV, hạch toán phụ thuộc
tv = [{"ho_ten": "Phạm Thị D", "von": "100.000.000", "thoi_han": "28/02/2019"}, {"ho_ten": "Nguyễn Văn A", "von": "300.000.000", "thoi_han": "28/02/2019"}]
z, names, cb = goi(du("Công ty TNHH hai thành viên trở lên", lap_cn_tv=tv))
assert [n.split("_")[0] for n in names] == ["1", "2", "3", "4", "00"], names
assert dau_tick(z.read(names[0])) == (False, True)
qd = van(z.read(names[1]))
for s in ("HỘI ĐỒNG THÀNH VIÊN", "đã được các thành viên thông qua ngày 10/05/2023", "Biên bản họp Hội đồng thành viên thông qua ngày 02/01/2027",
          "CHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN", "NGUYỄN VĂN A"):
    assert s in qd, (s, qd)
bb = van(z.read(names[2]))
for s in ("BIÊN BẢN HỌP HỘI ĐỒNG THÀNH VIÊN", "vào lúc 10 giờ 00 phút, ngày 02/01/2027", "300.000.000VND chiếm tỷ lệ 75,000 %",
          "100.000.000VND chiếm tỷ lệ 25,000 %", "2 phiếu/2 phiếu", "Giao cho ông/bà LÊ VĂN C", "Chủ tọa cuộc họp", "Thư ký", "PHẠM THỊ D"):
    assert s in bb, (s, bb)
assert bb.index("NGUYỄN VĂN A") < bb.index("PHẠM THỊ D")      # chủ tọa đứng đầu
assert not any("thành viên dự họp chưa đủ" in x for x in cb), cb

# không nhập danh sách thành viên riêng -> lấy từ hồ sơ; thiếu thì cảnh báo, không bịa
z, names, cb = goi(du("Công ty TNHH hai thành viên trở lên", thanh_vien={"ht": tv, "moi": []}))
assert "75,000" in van(z.read(names[2]))
z, names, cb = goi(du("Công ty TNHH hai thành viên trở lên"))
assert any("danh sách thành viên" in x for x in cb), cb

# người đứng đầu mặc định = giám đốc; thiếu dữ liệu -> cảnh báo
z, names, cb = goi(du("Công ty TNHH một thành viên", lap_cn={}, ht_nganh=[]))
assert "LÊ VĂN C" in van(z.read(names[0]))
assert any("Địa chỉ chi nhánh chưa đủ" in x for x in cb) and any("Chưa có ngành" in x for x in cb) and any("ngày sinh" in x for x in cb), cb

# danh sách ngành đã sửa trên màn hình được ưu tiên hơn ngành công ty mẹ
z, names, cb = goi(du("Công ty TNHH một thành viên", lap_cn_nganh=[{"ma": "4321", "ten": "Lắp đặt hệ thống điện", "chinh": True}]))
t = van(z.read(names[0]))
assert "4321" in t and "7730" not in t

# loại hình khác: chỉ Giấy đề nghị (+ ủy quyền), có cảnh báo
z, names, cb = goi(du("Công ty cổ phần"))
assert [n.split("_")[0] for n in names] == ["1", "2", "00"], names
assert any("Chỉ có bộ mẫu cho công ty TNHH" in x for x in cb)

# công ty 1 thành viên: không có mục họp -> ngày lấy theo "Ngày lập hồ sơ", bỏ qua ngày họp còn lưu; loại hình do màn hình gửi được ưu tiên
z, names, cb = goi(du("", lap_cn_loai="1tv", lap_cn=dict(du("")["lap_cn"], ngay_hop="15/03/2027")))
assert [n.split("_")[0] for n in names] == ["1", "2", "3", "00"], names
t = van(z.read(names[1]))
assert "ngày 2 tháng 1 năm 2027" in t and "15 tháng 3" not in t, t
z, names, cb = goi(du("Công ty TNHH hai thành viên trở lên", lap_cn_tv=tv, lap_cn=dict(du("")["lap_cn"], ngay_hop="15/03/2027")))
assert "ngày 15/03/2027" in van(z.read(names[2]))


# các ô chọn giống trên cổng
def o_chon(b, dau):
    d = docx.Document(io.BytesIO(b))
    ps = ["".join(t.text or "" for t in p.iter(qn("w:t"))).strip() for p in d.element.body.iter(qn("w:p"))]
    return next(x for x in ps if x.startswith(dau))


for hach, mong in (("Độc lập", True), ("Phụ thuộc", False)):
    z, names, cb = goi(du("Công ty TNHH một thành viên", lap_cn=dict(du("")["lap_cn"], hach_toan=hach, bctc="co", pp_gtgt="Trực tiếp trên doanh số", bhxh="06 tháng")))
    b = z.read(names[0])
    assert ("☒" in o_chon(b, "Có báo cáo tài chính hợp nhất")) is mong, hach
    ps = ["".join(t.text or "" for t in p.iter(qn("w:t"))).strip() for p in docx.Document(io.BytesIO(b)).element.body.iter(qn("w:p"))]
    i = ps.index("Trực tiếp trên doanh số")
    assert "☒" in " ".join(ps[i + 1:i + 3]) and "☒ 06 tháng" in " ".join(ps), ps

assert "gpkd_lap_cn.py" in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "update.py"), encoding="utf-8").read()
print("PASS")
