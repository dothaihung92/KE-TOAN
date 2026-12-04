import io, os, sys, zipfile
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import base64
import gpkd_chi_nhanh as c
import gpkd_soan as g
from docx import Document

# Hồ sơ chi nhánh HOẠT ĐỘNG TRỞ LẠI (Mẫu số 27 — thông báo tiếp tục kinh doanh trước thời hạn), làm theo bản đã nộp của CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI.
PNG = "data:image/png;base64," + "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
DU = {"la_chi_nhanh": True, "loai": ["tiep_tuc"],
      "dn": {"ten": "CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI", "ma_so": "0317009837", "co_quan": "Phòng Đăng ký kinh doanh Thành Phố Hồ Chí Minh",
             "dia_danh": "TP.HCM", "so_vb": "01", "ngay_lap": "30/09/2025", "loai_hinh": "Công ty TNHH một thành viên"},
      "cn": {"kieu": "chi_nhanh", "ten": "CHI NHÁNH CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI", "ma_so": "0317009837-009"},
      "hien_tai": {"dd_ho_ten": "LẠC TƯ KHIẾT"}, "tiep_tuc": {"ngay": "6/10/2025", "ly_do": ""}}

d = c.soan_mau27(DU, {"giam_doc": PNG})
t = "\n".join(p.text for p in d.paragraphs) + "\n" + "\n".join(x.text for tb in d.tables for r in tb.rows for x in r.cells)
assert "Mẫu số 27" in t and "TP.HCM, ngày 30 tháng 9 năm 2025" in t and "Số: 01" in t, t
assert "Tên doanh nghiệp (ghi bằng chữ in hoa): CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI" in t and "Mã số doanh nghiệp/Mã số thuế: 0317009837" in t, t
assert "Kính gửi: Phòng Đăng ký kinh doanh Thành Phố Hồ Chí Minh" in t and "(Cơ quan đăng ký kinh doanh cấp tỉnh)" not in t, t
assert "Thông báo tiếp tục kinh doanh kể từ ngày 06 tháng 10 năm 2025 đối với chi nhánh/địa điểm kinh doanh sau:" in t, t
assert "CHI NHÁNH CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI" in t and "Mã số chi nhánh/địa điểm kinh doanh/Mã số thuế của chi nhánh: 0317009837-009" in t, t
assert "Lý do tiếp tục kinh doanh: Hoạt động kinh doanh trở lại" in t, t           # mặc định như bản đã nộp
assert "tạm ngừng kinh doanh kể từ ngày" not in t and "Trường hợp tạm ngừng" not in t and "2. Trường hợp" not in t, t      # đã bỏ mục 1, không còn số "2."
assert "Trường hợp tiếp tục kinh doanh/hoạt động trước thời hạn đã thông báo4:" in t and "(Ký và ghi họ tên)5" in t, t      # chú thích 5->4, 6->5 như bản đã nộp
assert "LẠC TƯ KHIẾT" in t
print("PASS 1: Mẫu 27 chi nhánh hoạt động trở lại — điền đúng như bản đã nộp (bỏ mục tạm ngừng, ngày tiếp tục, tên/MST chi nhánh, lý do mặc định, người ký).")

# chữ ký gắn từ Kho chữ ký
b = io.BytesIO(); d.save(b)
assert zipfile.ZipFile(io.BytesIO(b.getvalue())).read("word/document.xml").decode("utf8").count("<w:drawing") >= 1
# văn phòng đại diện -> mục c)
du2 = dict(DU, cn=dict(DU["cn"], kieu="vpdd", ten="VĂN PHÒNG ĐẠI DIỆN TẠI HÀ NỘI", ma_so="0317009837-002"), tiep_tuc={"ngay": "2025-10-06", "ly_do": "Đã có mặt bằng mới"})
t2 = "\n".join(p.text for p in c.soan_mau27(du2, {}).paragraphs)
assert "Thông báo tiếp tục hoạt động kể từ ngày 06 tháng 10 năm 2025 đối với văn phòng đại diện sau:" in t2 and "VĂN PHÒNG ĐẠI DIỆN TẠI HÀ NỘI" in t2 and "Lý do tiếp tục hoạt động: Đã có mặt bằng mới" in t2, t2
assert "Tên chi nhánh/địa điểm kinh doanh (ghi bằng chữ in hoa): ……" in t2 or "HÀ NỘI" not in t2.split("b) Đối với chi nhánh")[1].split("c) Đối với")[0], t2
print("PASS 2: chữ ký gắn từ Kho chữ ký; văn phòng đại diện điền mục c).")

# trọn gói: chỉ chọn 'tiếp tục kinh doanh' -> chỉ Mẫu 27 (không Mẫu 19); chọn thêm nội dung khác -> có cả Mẫu 19
zb, ten_zip, cb = c.tao_ho_so_chi_nhanh(DU, {"giam_doc": PNG})
ten = zipfile.ZipFile(io.BytesIO(zb)).namelist()
assert any(n.startswith("Mau27_") for n in ten) and not any(n.startswith("Mau19_") for n in ten) and "00_Danh_muc_ho_so_chi_nhanh.docx" in ten, ten
zb2, _, _ = c.tao_ho_so_chi_nhanh(dict(DU, loai=["tiep_tuc", "dia_chi"], dia_chi={"so_nha": "1 A", "xa": "P1", "tinh": "TP.HCM"}), {})
ten2 = zipfile.ZipFile(io.BytesIO(zb2)).namelist()
assert any(n.startswith("Mau27_") for n in ten2) and any(n.startswith("Mau19_") for n in ten2), ten2
# thiếu ngày -> cảnh báo
_, _, cb3 = c.tao_ho_so_chi_nhanh(dict(DU, tiep_tuc={"ngay": "", "ly_do": ""}), {})
assert any("Ngày tiếp tục" in x for x in cb3), cb3
print("PASS 3: gói hồ sơ — chỉ Mẫu 27 khi chỉ hoạt động trở lại; kèm Mẫu 19 khi có thay đổi khác; thiếu ngày thì cảnh báo.")
