import io, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gpkd_soan as g
from docx import Document

# Công ty TNHH 2 thành viên trở lên đổi thành viên + đổi giám đốc: Mẫu 6 (danh sách thành viên) do GIÁM ĐỐC CŨ ký (người đại diện hiện tại; theo yêu cầu sửa hồ sơ PHẨM LỢI).
PNG = "data:image/png;base64," + "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
DU = {"loai": ["chu_so_huu", "dai_dien"],
      "dn": {"ten": "CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI", "ma_so": "0317009837", "loai_hinh": "Công ty trách nhiệm hữu hạn hai thành viên trở lên",
             "ngay_lap": "06/12/2026", "dia_danh": "TP. Hồ Chí Minh"},
      "hien_tai": {"dd_ho_ten": "LẠC TƯ KHIẾT", "chu_so_huu": "LẠC TƯ KHIẾT"},
      "dai_dien": [{"ho_ten": "ĐẶNG HOÀ TRÍ", "cccd": "080205003386"}],
      "thanh_vien": {"ht": [{"ho_ten": "LẠC TƯ KHIẾT", "cccd": "079187036516", "von": "3.940.000.000", "bo": True, "chuyen_cho": "m1"},
                            {"ho_ten": "NINH DIỄM MỸ", "cccd": "079193014177", "von": "60.000.000"}],
                     "moi": [{"ho_ten": "ĐẶNG HOÀ TRÍ", "cccd": "080205003386", "von": "3.940.000.000"}]}}
ck = {"giam_doc": PNG + "AAAA"[:0], "cccd:080205003386": PNG}      # giam_doc = ảnh giám đốc CŨ (khác khoá của giám đốc mới)

def noi_dung(d):
    return "\n".join(p.text for p in d.paragraphs) + "\n" + "\n".join(c.text for tb in d.tables for r in tb.rows for c in r.cells)

def n_anh(d):
    b = io.BytesIO(); d.save(b)
    return zipfile.ZipFile(io.BytesIO(b.getvalue())).read("word/document.xml").decode("utf8").count("<w:drawing")

assert g._nguoi_ky_mau6(DU, ck) == ("LẠC TƯ KHIẾT", PNG)
d = g.soan_phu_luc_i6(DU, ck)
t = noi_dung(d)
ky = [c.text for tb in d.tables for r in tb.rows[-1:] for c in r.cells if "NGƯỜI ĐẠI DIỆN" in c.text]
assert ky and "LẠC TƯ KHIẾT" in ky[0] and "ĐẶNG HOÀ TRÍ" not in ky[0], (ky, t[-400:])
assert n_anh(d) >= 1
print("PASS 1: đổi giám đốc -> Mẫu 6 do giám đốc CŨ ký (họ tên + ảnh giám đốc hiện tại), không phải giám đốc mới.")

# không đổi giám đốc: vẫn người đại diện hiện tại + ảnh giám đốc
du2 = dict(DU, loai=["chu_so_huu"])
assert g._nguoi_ky_mau6(du2, ck) == ("LẠC TƯ KHIẾT", PNG)
d2 = g.soan_phu_luc_i6(du2, {"giam_doc": PNG})
ky2 = [c.text for tb in d2.tables for r in tb.rows[-1:] for c in r.cells if "NGƯỜI ĐẠI DIỆN" in c.text]
assert ky2 and "LẠC TƯ KHIẾT" in ky2[0]
# trọn gói
zb, _, _ = g.tao_ho_so(DU, ck)
z = zipfile.ZipFile(io.BytesIO(zb))
m6 = next(n for n in z.namelist() if n.startswith("Mau6_"))
dm = Document(io.BytesIO(z.read(m6)))
ky_m6 = "\n".join(c.text for tb in dm.tables for r in tb.rows[-1:] for c in r.cells if "NGƯỜI ĐẠI DIỆN" in c.text)
assert "LẠC TƯ KHIẾT" in ky_m6 and "ĐẶNG HOÀ TRÍ" not in ky_m6
print("PASS 2: không đổi giám đốc giữ người ký cũ; gói hồ sơ có Mẫu 6 do giám đốc cũ ký.")
