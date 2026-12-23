import os, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
from fastapi import HTTPException

server.DATA_DIR = tempfile.mkdtemp(); server.DOWNLOAD_DIR = tempfile.mkdtemp(); server.DB_PATH = os.path.join(server.DATA_DIR, "t.db")
server.init_db()
cn = server.db(); cn.execute("INSERT INTO companies (ten, mst) VALUES ('A','0316267842')"); cn.commit()
cid = cn.execute("SELECT id FROM companies").fetchone()["id"]; cn.close()
ten = "XUAT_HOA_DON_X_0316267842_20261223_2000.xlsx"
open(os.path.join(server.DOWNLOAD_DIR, ten), "wb").write(b"PK")
server._san_chrome = lambda: ("chrome.exe", ""); mo = []
server.subprocess.Popen = lambda l, **k: mo.append(l)
co_ban = {"loai": "mtt", "link_dn": "", "ho_so": ""}

server.ih_cau_hinh_luu(cid, dict(co_ban, dn_mst="0316267842", dn_user="a@b.vn", dn_pass="Mk#1"))
c = server.ih_cau_hinh_xem(cid)
assert c["dn_user"] == "a@b.vn" and c["co_mat_khau"] and "Mk#1" not in json.dumps(c)          # giao diện không nhận lại mật khẩu
assert "Mk#1" not in open(server._ih_cau_hinh_duong_dan(cid), encoding="utf-8").read()         # file không lưu chữ thường
server.ih_cau_hinh_luu(cid, dict(co_ban, loai="thuong"))                                       # lưu mục khác -> giữ tài khoản
server.ih_cau_hinh_luu(cid, dict(co_ban, dn_mst="0316267842", dn_user="a@b.vn", dn_pass=""))   # để trống -> giữ mật khẩu cũ
r = server.ih_chay(cid, {"loai": "mtt", "ten_file": ten})
assert "Mk#1" not in " ".join(mo[0])                                                           # không nằm trên địa chỉ trang
class Rq:
    def __init__(s, o): s.headers = {"origin": o} if o else {}
try: server.ih_mot_lan(r["ma"], Rq("https://trang-la.vn")); assert False
except HTTPException as e: assert e.status_code == 403
t = server.ih_mot_lan(r["ma"], Rq("chrome-extension://abc"))
assert t["dn"] == {"mst": "0316267842", "user": "a@b.vn", "pass": "Mk#1"}
assert server.ih_mot_lan(r["ma"])["dn"] is None                                                # chỉ trả 1 lần
server.ih_cau_hinh_luu(cid, dict(co_ban, xoa_dang_nhap=True, dn_user="a@b.vn"))
assert not server.ih_cau_hinh_xem(cid)["co_mat_khau"] and server.ih_mot_lan(server.ih_chay(cid, {"loai": "mtt", "ten_file": ten})["ma"])["dn"] is None
try: server.ih_cau_hinh_luu(cid, dict(co_ban, dn_user="", dn_pass="x")); assert False
except HTTPException: pass
print("PASS: lưu tài khoản đăng nhập phần mềm hoá đơn — mã hoá, giữ/xoá đúng, chỉ giao cho tiện ích 1 lần.")
