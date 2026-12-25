# Giải thể (chấm dứt hoạt động) chi nhánh: Thông báo + Quyết định + Giấy ủy quyền, làm theo bộ hồ sơ thực tế của CÔNG TY TNHH BIOGREEN.
import io, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gpkd_soan as g
from docx import Document

DC_CN = "129 Đường TX43, Khu Phố 3, Phường Thạnh Xuân, Quận 12, Thành phố Hồ Chí Minh, Việt Nam"
DU = {"la_chi_nhanh": True, "loai": ["cham_dut"], "tao_uy_quyen": True,
      "dn": {"ten": "CÔNG TY TNHH BIOGREEN", "ma_so": "0315253276", "ngay_lap": "25/12/2026", "loai_hinh": "Công ty trách nhiệm hữu hạn hai thành viên trở lên"},
      "cn": {"kieu": "chi_nhanh", "ten": "Chi nhánh Quận 12 - Công ty TNHH Biogreen", "ma_so": "0315253276-001", "dia_chi": {"so_nha": "129 Đường TX43, Khu Phố 3", "xa": "Phường Thạnh Xuân, Quận 12", "tinh": "Thành phố Hồ Chí Minh"}},
      "hien_tai": {"dd_ho_ten": "TRẦN KHẢ VY", "dd_chuc_danh": "GIÁM ĐỐC"},
      "cham_dut": {"ngay_cap": "6/12/2018", "cty_dia_chi": "1469/1A Khu phố 4, đường An Phú Đông 10, Phường An Phú Đông, Thành phố Hồ Chí Minh, Việt Nam", "cty_ngay_cap": "04/09/2018"},
      "uy_quyen": {"ho_ten": "Đỗ Thái Hưng", "ngay_sinh": "04/01/1992", "so_giay_to": "083092014700", "ngay_cap": "09/08/2021", "noi_cap": "Cục CSQLHC về TTXH", "cho_o": "Phường Gò Vấp, TP.HCM"}}


def doc(du):
    zb, ten, cb = g.tao_ho_so(du, {})
    z = zipfile.ZipFile(io.BytesIO(zb))
    def chu(n):
        d = Document(io.BytesIO(z.read(n)))
        return "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
    return ten, cb, {n: chu(n) for n in z.namelist()}


ten, cb, t = doc(DU)
assert ten == "Ho_so_giai_the_chi_nhanh_0315253276001.zip" and not cb, (ten, cb)
assert sorted(t) == ["00_Danh_muc_ho_so.docx", "1_Thong_bao_cham_dut_hoat_dong_0315253276001.docx", "2_Quyet_dinh_cham_dut_hoat_dong_0315253276001.docx", "3_Giay_uy_quyen_0315253276001.docx"], sorted(t)
tb, qd, uq = (t[k] for k in sorted(t)[1:])
for x in ("Về việc chấm dứt hoạt động chi nhánh", "Kính gửi: Phòng Đăng ký kinh doanh Thành phố Hồ Chí Minh", "Tên doanh nghiệp: CÔNG TY TNHH BIOGREEN", "Mã số doanh nghiệp: 0315253276",
          "1. Tên chi nhánh: CHI NHÁNH QUẬN 12 - CÔNG TY TNHH BIOGREEN", "Mã số chi nhánh: 0315253276-001", "2. Địa chỉ chi nhánh: " + DC_CN, "3. Lý do chấm dứt hoạt động: Không hoạt động nữa",
          "giải quyết đủ quyền lợi", "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT", "TRẦN KHẢ VY", "TP. Hồ Chí Minh, ngày 25 tháng 12 năm 2026"):
    assert x in tb, (x, tb)
for x in ("HỘI ĐỒNG THÀNH VIÊN", "Điều 1: Chấm dứt hoạt động chi nhánh: CHI NHÁNH QUẬN 12", "- Ngày cấp 06/12/2018 nơi cấp Phòng Đăng ký kinh doanh", "- Địa chỉ chi nhánh: " + DC_CN,
          "Điều 3: Công ty chịu trách nhiệm", "gồm cả nợ thuế của chi nhánh", "Điều 4: Quyết định này có hiệu lực", "CHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN", "- Như điều 3;", "……/QĐ"):
    assert x in qd, (x, qd)
for x in ("GIẤY ỦY QUYỀN", "Ông (Bà): TRẦN KHẢ VY", "Chức danh: Giám đốc", "Là người đại diện theo pháp luật của CÔNG TY TNHH BIOGREEN", "Địa chỉ trụ sở chính: 1469/1A",
          "số: 0315253276 do Phòng Đăng ký kinh doanh cấp ngày 04/09/2018", "ĐỖ THÁI HƯNG"):
    assert x in uq, (x, uq)
assert "Giám đốc chi nhánh" not in uq and "trực thuộc" not in uq
print("PASS 1: đủ 3 văn bản theo bản thực tế; Giấy ủy quyền do người đại diện CÔNG TY ký.")

_, cb, t = doc(dict(DU, tao_uy_quyen=False, loai=["cham_dut", "ten"], dn=dict(DU["dn"], loai_hinh="Công ty TNHH một thành viên"), cham_dut={},
                    cn={"kieu": "vpdd", "ten": "", "ma_so": ""}))
assert not any("uy_quyen" in n for n in t) and any("Còn thiếu" in x and "Địa chỉ văn phòng đại diện" in x for x in cb) and any("bị bỏ qua" in x for x in cb), (sorted(t), cb)
qd = next(v for k, v in t.items() if k.startswith("2_"))
assert "CHỦ SỞ HỮU" in qd and "HỘI ĐỒNG" not in qd and "chi nhánh" not in qd and "- Mã số văn phòng đại diện: ……" in qd, qd
_, _, t = doc(dict(DU, cham_dut=dict(DU["cham_dut"], loai_cty="cp", nguoi_qd="Nguyễn Văn A", so_qd="02/QĐ", ly_do="Thu hẹp hoạt động")))
qd = next(v for k, v in t.items() if k.startswith("2_"))
assert "HỘI ĐỒNG QUẢN TRỊ" in qd and "NGUYỄN VĂN A" in qd and "Số: 02/QĐ" in qd and "Thu hẹp hoạt động" in qd, qd
print("PASS 2: 1TV/cổ phần đổi người ra quyết định; VPĐD đổi từ ngữ; thiếu dữ liệu thì báo; không đụng Mẫu 19.\nALL DONE")
