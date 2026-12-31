"""EasyInvoice trong khung import: lưu tài khoản + link riêng, mở trang đăng nhập bằng mã 1 lần, không tự import file. Chạy: python3 tests/test_import_hd_easyinvoice.py"""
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
