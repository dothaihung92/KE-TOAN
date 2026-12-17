import os, sys, json, sqlite3, tempfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
from fastapi import HTTPException

# Thông tư 89/2026: tờ khai 01/GTGT và 05/KK-TNCN dùng mẫu XML MỚI từ kỳ Q4/2026 (tháng 10/2026); kỳ trước vẫn mẫu TT80/2021.
NS = {"t": "http://kekhaithue.gdt.gov.vn/TKhaiThue"}
tmp = tempfile.mkdtemp()
server.DOWNLOAD_DIR = tmp
server._get_desktop_dir = lambda: ""
server._open_file_local = lambda p: None
conn = sqlite3.connect(":memory:", check_same_thread=False); conn.row_factory = sqlite3.Row
conn.execute("CREATE TABLE companies (id INTEGER, ten TEXT, mst TEXT, dia_chi TEXT, ma_cqt_noi_nop TEXT, ten_cqt_noi_nop TEXT, nguoi_ky TEXT, export_dir TEXT, save_dir TEXT)")
conn.execute("INSERT INTO companies VALUES (5,'CTY THỬ','0318712827','1 Đường A','70123','Thuế cơ sở 12 Thành phố Hồ Chí Minh','NGUYỄN A','','')")
conn.execute("CREATE TABLE invoices (id INTEGER, company_id INTEGER, loai TEXT, tdlap TEXT, raw TEXT, tthai TEXT, khhdon TEXT, shdon TEXT, nbmst TEXT, he_thong TEXT)")
conn.execute("CREATE TABLE tokhai_nhap (company_id INTEGER, ngay_dk TEXT, items_json TEXT)")
class KhongDong:
    def __init__(self, c): self.c = c
    def execute(self, *a): return self.c.execute(*a)
    def commit(self): self.c.commit()
    def close(self): pass
server.db = lambda: KhongDong(conn)
server._luong_dam_bao_bang(conn)
server._doc_mua_vao_tu_file_bang_ke = lambda *a, **k: {"ds": 1000000, "thue": 100000, "ds_full": 1000000, "thue_full": 100000, "_file": "x", "ds_nk": 0, "thue_nk": 0}
server._doc_nhom_ban_ra_tu_file_bang_ke = lambda *a, **k: {"10": {"ds": 5000000, "thue": 500000}, "_full": {"ds": 5000000, "thue": 500000}, "_file": "x"}
server._tinh_ct22_dau_ky_gtgt = lambda *a, **k: 0
server._get_imported = lambda *a, **k: None
server._luu_thue_vat_phai_nop = lambda *a, **k: None
server._luu_loi_tra_cuu = lambda *a, **k: None

def doc(path):
    root = ET.parse(path).getroot()
    return lambda tag: (root.find(".//t:" + tag, NS).text or "").strip() if root.find(".//t:" + tag, NS) is not None else None

# 01/GTGT: Q3/2026 -> TT80; Q4/2026 và tháng 11/2026 -> TT89
r = server._export_htkk_impl(5, ky="07/2026", tu="01/07/2026", den="30/09/2026", mo_file=0)
v = doc(r["path"])
assert "_TT80-" in r["fname"] and v("maTKhai") == "842" and "80/2021" in v("moTaBMau"), (r["fname"], v("maTKhai"))
for ky, tu, den, ten in (("10/2026", "01/10/2026", "31/12/2026", "Q42026"), ("11/2026", "01/11/2026", "30/11/2026", "M112026")):
    r = server._export_htkk_impl(5, ky=ky, tu=tu, den=den, mo_file=0)
    v = doc(r["path"])
    assert "_TT89-" + ten in r["fname"], r["fname"]
    assert v("maTKhai") == "2032" and v("pbanTKhaiXML") == "3.0.9" and "89/2026" in v("moTaBMau")
    assert v("ct32") == "5000000" and v("ct33") == "500000" and v("ct23") == "1000000" and v("ct40") == "400000", (v("ct32"), v("ct40"))
    assert v("ct21_Cqt") == "0" and v("ct32b") == "0" and v("ct34a") == "0"
    assert v("maCQTNoiNop") == "70123" and v("maTinhNNT") == "701" and "Hồ Chí Minh" in v("tenTinhNNT") and v("maXaNNT") == "70123"
    assert "NHÂN LỰC TT" not in open(r["path"], encoding="utf-8-sig").read() and "Cửa Nam" not in open(r["path"], encoding="utf-8-sig").read()
print("PASS 1: 01/GTGT — kỳ trước Q4/2026 dùng mẫu TT80; từ Q4/2026 (quý hoặc tháng) dùng mẫu TT89, số liệu và thông tin NNT đúng công ty.")

# 05/KK-TNCN: Q4/2026 không phát sinh -> mẫu TT89, mọi chỉ tiêu 0; Q3/2026 -> TT80
r = server._export_htkk_tncn_impl(5, ky="Q4/2026", mo_file=0)
v = doc(r["path"])
assert "05_KK_TNCN_TT89-Q42026" in r["fname"] and v("maTKhai") == "2036" and v("ct14") == "0" and v("ct45") == "0" and v("mst_cu") == "0318712827"
r = server._export_htkk_tncn_impl(5, ky="Q3/2026", mo_file=0)
assert "05_KK_TNCN_TT80-Q32026" in r["fname"] and doc(r["path"])("maTKhai") == "864"
# Q4/2026 có phát sinh lương: chưa có bảng đối chiếu chỉ tiêu TT89 -> dừng, không khai sai
base = {"chuc_vu": "KD", "tien_com": 0, "muc_xang": 0, "muc_dt": 0, "trang_phuc": 0}
conn.execute("INSERT INTO bang_luong (company_id, nam, tham_so_json, thang_json, updated_at) VALUES (5, 2026, '{}', ?, '')",
             (json.dumps({"10": [dict(base, ma="1", ten="A", luong_cb=40_000_000, so_npt=0, dong_bh=1)]}),))
try:
    server._export_htkk_tncn_impl(5, ky="Q4/2026", mo_file=0); assert False
except HTTPException as e:
    assert e.status_code == 400 and "89/2026" in e.detail
print("PASS 2: 05/KK-TNCN — Q4/2026 không phát sinh xuất mẫu TT89; có phát sinh thì báo dừng (chưa có đối chiếu chỉ tiêu mới); Q3/2026 vẫn TT80.")
