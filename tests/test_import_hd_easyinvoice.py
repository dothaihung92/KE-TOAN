"""EasyInvoice trong khung import: lưu tài khoản + link riêng, mở trang đăng nhập bằng mã 1 lần, file theo mẫu EasyInvoice, giao file + năm + ký hiệu cho tiện ích. Chạy: python3 tests/test_import_hd_easyinvoice.py"""
import os, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
from fastapi import HTTPException

server.DATA_DIR = tempfile.mkdtemp(); server.DB_PATH = os.path.join(server.DATA_DIR, "t.db"); server.init_db()
cn = server.db(); cn.execute("INSERT INTO companies (ten, mst) VALUES ('A','0300000001')"); cn.commit()
cid = cn.execute("SELECT id FROM companies").fetchone()["id"]; cn.close()
server._san_chrome = lambda: ("chrome.exe", ""); mo = []
server.subprocess.Popen = lambda l, **k: mo.append(l)
HOST = "0300000001.easyinvoice.com.vn"

c = server.ih_cau_hinh_xem(cid)
assert c["ds_phan_mem"]["easyinvoice"]["chi_dang_nhap"] and c["ds_phan_mem"]["easyinvoice"]["link_mac_dinh"] == f"https://{HOST}/Account/LogOn"
assert not c["ds_phan_mem"]["misa"]["chi_dang_nhap"]
server.ih_cau_hinh_luu(cid, {"phan_mem": "easyinvoice", "loai": "thuong", "link_dn": "", "dang_nhap": {"user": "ketoan", "pass": "Mk#1"}})
c = server.ih_cau_hinh_xem(cid)
assert c["phan_mem"] == "easyinvoice" and c["dang_nhap"]["easyinvoice"] == {"link": "", "gia_tri": {"user": "ketoan"}, "da_luu": ["pass"]}
assert "Mk#1" not in open(server._ih_cau_hinh_duong_dan(cid), encoding="utf-8").read()

def mo_trang(**k):
    r = server.ih_mo_dang_nhap(cid, dict({"phan_mem": "easyinvoice"}, **k))
    url = mo[-1][-1]
    assert "Mk#1" not in url
    return r, url, url.split("ketoan-dn=")[1].split("&")[0]

r, url, ma = mo_trang()
assert r["ok"] and r["co_tai_khoan"] and url.startswith(f"https://{HOST}/Account/LogOn#ketoan-dn=")
class Rq:
    def __init__(s, o): s.headers = {"origin": o}
def loi(f, code):
    try: f(); raise AssertionError("phải lỗi")
    except HTTPException as e: assert e.status_code == code, e.detail
loi(lambda: server.ih_dn_mot_lan(ma, HOST, Rq("https://trang-la.vn")), 403)
loi(lambda: server.ih_dn_mot_lan(ma, "khac.easyinvoice.com.vn"), 404)
assert server.ih_dn_mot_lan(ma, HOST, Rq("chrome-extension://x"))["dn"] == {"user": "ketoan", "pass": "Mk#1"}
loi(lambda: server.ih_dn_mot_lan(ma, HOST), 404)                                       # chỉ 1 lần
loi(lambda: mo_trang(link_dn="https://trang-la.vn/Account/LogOn"), 400)                  # không giao mật khẩu cho tên miền khác
loi(lambda: mo_trang(link_dn="https://easyinvoice.com.vn.trang-la.vn/"), 400)
loi(lambda: server.ih_chay(cid, {"phan_mem": "easyinvoice", "loai": "thuong", "ten_file": "x.xlsx"}), 400)
# MISA của công ty không bị đụng
assert c["dang_nhap"]["misa"] == {"link": "", "gia_tri": {}, "da_luu": []}
print("OK test_import_hd_easyinvoice")

# ---- file nhập theo mẫu EasyInvoice ----
import san_tmdt as m, openpyxl
server.DOWNLOAD_DIR = tempfile.mkdtemp()
dong = [{"ma_don": "DON1", "ten_hang": "Áo thun", "so_luong": 2, "thanh_tien": 216000, "sku": "A"},
        {"ma_don": "DON1", "ten_hang": "Phí vận chuyển", "so_luong": 1, "thanh_tien": 21600, "phi_vc": True},
        {"ma_don": "DON2", "ten_hang": "X" * 600, "so_luong": 1, "thanh_tien": 105000}]
rows = m.sang_hoa_don_gtgt(dong, "tiktok", 5, "30/12/2026")
ten = "XUAT_HOA_DON_TikTok_0300000001_20261231_1000.xlsx"
m.ghi_file_hoa_don(rows, os.path.join(server.DOWNLOAD_DIR, ten))
assert m.doc_file_hoa_don(os.path.join(server.DOWNLOAD_DIR, ten)) == rows

def doc(p):
    ws = openpyxl.load_workbook(p).worksheets[0]
    assert ws.title == "Hóa đơn" and [c.value for c in ws[1]] == m.EI_HEADERS and len(m.EI_HEADERS) == 63
    return [dict(zip(m.EI_HEADERS, [c.value for c in r])) for r in ws.iter_rows(min_row=2)]

r, url, ma = mo_trang(ten_file=ten)
assert r["file"] == ten.replace(".xlsx", "_EASYINVOICE.xlsx")
ds = doc(server._IH_DN[ma]["file"])
assert [(x["MaHD(*)"], x["SoTT"], x["ThueSuat(*)"]) for x in ds] == [("DON1", 1, 5), ("DON1", 2, 10), ("DON2", 1, 5)]
a = ds[0]
assert a["NgayHoaDon(*)"] == "30/12/2026" and a["TenNguoiMua"].endswith("- DON1") and a["TinhChat(*)"] == 1 and a["TienTe"] == "VND"
assert a["ThanhTien"] + a["TienThue"] == 216000 and a["SoLuong"] == 2 and a["MaSoThue"] is None
assert len(ds[2]["TenHangHoa(*)"]) == 500 and ds[2]["TenHangHoa(*)"].endswith("-DON2-Tiktok")
assert m._ei_thue("KCT") == (-1, None) and m._ei_thue("KKKNT") == (-2, None) and m._ei_thue(3.5) == (-3, 3.5)
g = server.ih_dn_mot_lan(ma, HOST)
assert g["file"]["ten"] == r["file"] and g["file"]["b64"] and g["dn"]["user"] == "ketoan"
assert server.ih_nhat_ky_ghi({"ma": ma, "dong": ["trang /x"]})["ok"]                    # nhật ký ghi được
assert server.ih_cho()["ma"] == ""                                                        # tiện ích MISA không nhận nhầm
dc = "DIEU_CHINH_HOA_DON_0300000001_20261231_1000.xlsx"
open(os.path.join(server.DOWNLOAD_DIR, dc), "wb").write(b"PK")
loi(lambda: mo_trang(ten_file=dc), 400)
loi(lambda: mo_trang(ten_file="khong_co.xlsx"), 400)
# file đã đúng mẫu EasyInvoice (công ty đã lưu EasyInvoice -> xuất thẳng mẫu này) dùng luôn
m.ghi_file_easyinvoice(rows, os.path.join(server.DOWNLOAD_DIR, ten))
r, url, ma = mo_trang(ten_file=ten)
assert r["file"] == ten and len(doc(server._IH_DN[ma]["file"])) == 3
print("OK file mẫu EasyInvoice")

# ---- công ty đã chọn EasyInvoice: nút xuất hoá đơn sàn ra thẳng mẫu EasyInvoice ----
cid_c = server.db()
cid_that = cid_c.execute("SELECT id FROM companies ORDER BY id LIMIT 1").fetchone()[0]; cid_c.close()
server._san_doc = lambda cid, b: (m, dong, dong, "f", None)
server._get_desktop_dir = lambda: ""
server._san_xuat_hd_nhieu(cid_that, [{"san": "shopee"}], {"thue_suat": "8", "ngay_hd": "30/12/2026"})
ten = sorted(f for f in os.listdir(server.DOWNLOAD_DIR) if f.startswith("XUAT_HOA_DON_Shopee_"))[-1]
ds = doc(os.path.join(server.DOWNLOAD_DIR, ten))
assert [x["MaHD(*)"] for x in ds] == ["DON1", "DON1", "DON2"] and ds[0]["ThueSuat(*)"] == 8
print("OK xuất thẳng mẫu EasyInvoice")

# ---- tự import: /chay dùng chung với MISA (1 công ty, hàng loạt, quy trình) ----
r = server.ih_chay(cid, {"phan_mem": "easyinvoice", "loai": "thuong", "ten_file": ten})
assert r["ok"] and r["ma"] and mo[-1][-1].startswith(f"https://{HOST}/Account/LogOn#ketoan-dn={r['ma']}&p=")
assert server.ih_cho()["ma"] == "" and not server.ih_ket_qua(r["ma"])["da_lay"]
g = server.ih_dn_mot_lan(r["ma"], HOST)
assert g["nam"] == "26" and g["file"]["ten"] == ten and server.ih_ket_qua(r["ma"])["da_lay"]
server.ih_bao({"ma": r["ma"], "ok": True, "msg": "xong"})
assert server.ih_ket_qua(r["ma"])["ket_qua"]["ok"]
hai = [list(rows[0]), list(rows[2])]; hai[1][1] = "01/01/2027"
m.ghi_file_easyinvoice(hai, os.path.join(server.DOWNLOAD_DIR, ten))
loi(lambda: server.ih_chay(cid, {"phan_mem": "easyinvoice", "loai": "thuong", "ten_file": ten}), 400)      # 2 năm = 2 ký hiệu
loi(lambda: server.ih_chay(cid, {"phan_mem": "easyinvoice", "loai": "thuong", "ten_file": dc}), 400)
print("OK tự import EasyInvoice")
