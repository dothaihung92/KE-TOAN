"""Hồ sơ tạm ngừng kinh doanh: quy tắc ngày + nội dung văn bản (dữ liệu giả). Chạy: python3 tests/test_gpkd_tam_ngung.py"""
import datetime
import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import docx
import gpkd_soan as g
import gpkd_tam_ngung as t

HOM_NAY = datetime.date(2026, 12, 28)
NGAY = {"ngay_qd": "28/12/2026", "ngay_tb": "28/12/2026", "ngay_nop": "28/12/2026", "tu_ngay": "01/01/2027", "den_ngay": "31/12/2027"}


def loi(**kw):
    return t.kiem_tra({"tam_ngung": dict(NGAY, **kw)}, HOM_NAY)[0]


# ngày đúng như ví dụ trên trang nộp hồ sơ: 29,30,31/12 là 3 ngày làm việc
assert loi() == [], loi()
assert any("Chưa nhập Ngày đến nộp" in x for x in loi(ngay_nop=""))
assert any("không đúng định dạng" in x for x in loi(tu_ngay="31/02/2027"))
# thông báo cách ngày nộp tối đa 10 ngày, không sau ngày nộp
assert loi(ngay_tb="18/12/2026", ngay_qd="18/12/2026") == []
assert any("quá 10 ngày" in x for x in loi(ngay_tb="17/12/2026"))
assert any("không được sau Ngày đến nộp" in x for x in loi(ngay_tb="29/12/2026"))
# báo trước ít nhất 3 ngày làm việc (bỏ T7, CN, ngày lễ)
assert any("ít nhất 3 ngày làm việc" in x for x in loi(ngay_nop="29/12/2026", ngay_tb="28/12/2026"))
assert any("hiện có 0" in x for x in loi(tu_ngay="28/12/2026", den_ngay="27/12/2027"))
assert t.ngay_lam_viec_o_giua(datetime.date(2027, 4, 29), datetime.date(2027, 5, 6)) == 3      # bỏ 30/4, 1/5, CN
# tối đa 12 tháng
assert any("không quá 12 tháng" in x for x in loi(den_ngay="01/01/2028"))
assert loi(tu_ngay="01/01/2028", den_ngay="31/12/2028") == []      # năm nhuận
assert any("phải sau Tạm ngừng từ ngày" in x for x in loi(den_ngay="31/12/2026"))
# liên tiếp không quá 24 tháng
assert loi(da_tn_tu="01/01/2026") == []
assert any("quá hai năm" in x for x in loi(da_tn_tu="31/12/2025"))
assert any("đã qua" in x for x in t.kiem_tra({"tam_ngung": NGAY}, datetime.date(2027, 1, 2))[1])


def van(b):
    d = docx.Document(io.BytesIO(b))
    ra = [p.text for p in d.paragraphs]
    for tb in d.tables:
        for r in tb.rows:
            ra += [c.text for c in r.cells]
    return "\n".join(ra)


mai = datetime.date.today() + datetime.timedelta(days=60)
tu = mai + datetime.timedelta(days=14)
fm = lambda d: d.strftime("%d/%m/%Y")
DU = {"loai": ["tam_ngung"], "tao_uy_quyen": True,
      "dn": {"ten": "Công ty TNHH Thử Nghiệm", "ma_so": "0300000000", "loai_hinh": "Công ty TNHH một thành viên", "so_vb": "01",
             "dia_danh": "TP.HCM", "co_quan": "Phòng Đăng ký kinh doanh Thành phố Hồ Chí Minh"},
      "hien_tai": {"chu_so_huu": "Nguyễn Văn A", "dd_ho_ten": "Nguyễn Văn A", "dd_chuc_danh": "Giám đốc", "dia_chi": "1 Đường Thử", "ngay_cap_gcn": "10/05/2023"},
      "uy_quyen": {"ho_ten": "Trần Thị B"},
      "tam_ngung": {"ngay_qd": fm(mai), "ngay_tb": fm(mai), "ngay_nop": fm(mai), "tu_ngay": fm(tu), "den_ngay": fm(t.han_cuoi(tu, 12)),
                    "ly_do": "Hoạt động không tốt", "dien_thoai": "0900000000", "email": "thu@example.com"}}

zb, ten, cb = g.tao_ho_so(DU)
assert ten == "Ho_so_tam_ngung_kinh_doanh_0300000000.zip"
z = zipfile.ZipFile(io.BytesIO(zb))
names = z.namelist()
assert [n.split("_")[0] for n in names] == ["1", "2", "3", "00"], names
tb = van(z.read(names[0]))
for s in ("THÔNG BÁO", "Về việc tạm ngừng kinh doanh", "CÔNG TY TNHH THỬ NGHIỆM", "0300000000", "Số: 01",
          f"kể từ ngày {fm(tu)} đến hết ngày {DU['tam_ngung']['den_ngay']}", "Lý do tạm ngừng: Hoạt động không tốt",
          "Tạm ngừng kinh doanh, hoạt động", "Số điện thoại: 0900000000", "thu@example.com", "NGUYỄN VĂN A"):
    assert s in tb, (s, tb)
for s in ("tiếp tục kinh doanh", "Đối với chi nhánh", "Đối với văn phòng", "Trường hợp tạm ngừng", "NGƯỜI ĐỨNG ĐẦU"):
    assert s not in tb, (s, tb)
qd = van(z.read(names[1]))
for s in ("QUYẾT ĐỊNH", "Về việc tạm ngưng hoạt động doanh nghiệp", "CHỦ SỞ HỮU", "đã được thông qua ngày 10/05/2023", "Điều 1", "Điều 4",
          "Giao cho Ông/Bà NGUYỄN VĂN A", "Nơi nhận"):
    assert s in qd, (s, qd)
assert "TRẦN THỊ B" in van(z.read(names[2]))

# 2 thành viên: Quyết định HĐTV + Biên bản; cổ phần: Nghị quyết HĐQT
du2 = dict(DU, tao_uy_quyen=False, dn=dict(DU["dn"], loai_hinh="Công ty TNHH hai thành viên trở lên"))
n2 = zipfile.ZipFile(io.BytesIO(g.tao_ho_so(du2)[0])).namelist()
assert any("hoi_dong_thanh_vien" in n and n.startswith("2_") for n in n2) and any("Bien_ban" in n for n in n2), n2
z2 = zipfile.ZipFile(io.BytesIO(g.tao_ho_so(du2)[0]))
bb = van(z2.read(next(n for n in z2.namelist() if "Bien_ban" in n)))
assert "đại diện 100% vốn điều lệ" in bb and "tán thành 100%; không tán thành 0%; không có ý kiến 0%" in bb and "……" not in bb.split("Chủ tọa:")[1].split("Nội dung")[0], bb
du3 = dict(DU, tao_uy_quyen=False, dn=dict(DU["dn"], loai_hinh="Công ty cổ phần"))
z3 = zipfile.ZipFile(io.BytesIO(g.tao_ho_so(du3)[0]))
assert "HỘI ĐỒNG QUẢN TRỊ" in van(z3.read(z3.namelist()[1]))

# sai quy định thì KHÔNG soạn
try:
    g.tao_ho_so(dict(DU, tam_ngung=dict(DU["tam_ngung"], tu_ngay=fm(mai))))
except ValueError as e:
    assert "ngày làm việc" in str(e)
else:
    raise AssertionError("phải từ chối")

if len(sys.argv) > 1:
    open(sys.argv[1], "wb").write(zb)
print("OK test_gpkd_tam_ngung")
