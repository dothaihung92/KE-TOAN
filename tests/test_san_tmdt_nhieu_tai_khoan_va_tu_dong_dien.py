import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
from fastapi import HTTPException

# ---- nhiều tài khoản sàn cho 1 công ty ----
server.DATA_DIR = tempfile.mkdtemp()
cid = 7
server.san_tk_luu(cid, {"san": "shopee", "user": "shop_a", "pass": "mkA", "ten_shop": "A"})
server.san_tk_luu(cid, {"san": "shopee", "user": "shop_b", "pass": "mkB", "ten_shop": "B"})
r = server.san_tk_xem(cid, "shopee")
assert [x["user"] for x in r["ds"]] == ["shop_a", "shop_b"] and r["co"] and r["user"] == "shop_a", r
assert server.san_tk_mat_khau(cid, "shopee", "shop_b")["pass"] == "mkB"
assert server.san_tk_mat_khau(cid, "shopee", "")["pass"] == "mkA"                       # không chỉ user = tài khoản đầu
server.san_tk_luu(cid, {"san": "shopee", "user": "shop_a", "pass": "", "ten_shop": "A2"})  # sửa, không đổi mật khẩu
assert server.san_tk_mat_khau(cid, "shopee", "shop_a")["pass"] == "mkA" and server.san_tk_xem(cid, "shopee")["ds"][0]["ten_shop"] == "A2"
ma = server._san_tk_ma_mot_lan(cid, "shopee", "shop_b")
assert server.san_tk_mot_lan(ma)["user"] == "shop_b"
try:
    server.san_tk_mot_lan(ma); assert False
except HTTPException:
    pass
server.san_tk_xoa(cid, "shopee", "shop_a")
assert [x["user"] for x in server.san_tk_xem(cid, "shopee")["ds"]] == ["shop_b"]
print("PASS 1: lưu nhiều tài khoản/sàn, chọn theo user, mã dùng 1 lần đúng tài khoản, sửa/xoá từng tài khoản.")

# dữ liệu cũ (1 tài khoản dạng dict) vẫn đọc được
import json
with open(server._san_tk_duong_dan(9), "w", encoding="utf-8") as f:
    json.dump({"shopee": {"user": "cu", "pass": server._san_bao_mat("pw"), "ten_shop": "x"}}, f)
assert [x["user"] for x in server.san_tk_xem(9, "shopee")["ds"]] == ["cu"]
server.san_tk_luu(9, {"san": "shopee", "user": "moi", "pass": "p2"})
assert [x["user"] for x in server.san_tk_xem(9, "shopee")["ds"]] == ["cu", "moi"]
print("PASS 2: dữ liệu cũ (1 tài khoản) tương thích, thêm tài khoản mới không mất tài khoản cũ.")

# ---- Tự động điền: không cấu hình XInvoice -> dùng nguồn dự phòng VietQR ----
class R:
    status_code = 200
    def __init__(s, j): s._j = j
    def json(s): return s._j
gui = []
def fake_get(url, **kw):
    gui.append(url)
    return R({"code": "00", "desc": "Success", "data": {"id": "0316363200", "name": "CÔNG TY TNHH ABC", "address": "1 Lê Lợi, Quận 1, TP.HCM"}})
server.requests.get = fake_get
server._lay_danh_sach_xinvoice_keys = lambda: []
kq = server._tra_cuu_thong_tin_nnt("0316363200")
assert kq and kq["ten"] == "CÔNG TY TNHH ABC" and "Lê Lợi" in kq["dia_chi"] and "vietqr" in gui[0], (kq, gui)
server.requests.get = lambda url, **kw: R({"code": "01", "data": None})
assert server._tra_cuu_thong_tin_nnt("0316363200") is None
print("PASS 3: Tự động điền dùng được khi chưa có key XInvoice (VietQR), MST không có dữ liệu -> None.")

h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert "xhdChayTatCa" in h and "tk_user" in h and "xhdChayLoat" in h
print("PASS 4: giao diện có nút chạy lần lượt các tài khoản.")

# ---- tài khoản gắn HỒ SƠ CHROME RIÊNG (đã đăng nhập sẵn): mở đúng hồ sơ, không dùng mã đăng nhập (không đăng xuất/đăng nhập lại -> không captcha) ----
cid2 = 21
server.san_tk_luu(cid2, {"san": "tiktok", "user": "shop_tt1", "pass": "", "ten_shop": "TT1", "ho_so": "Profile 2"})       # không cần mật khẩu khi có hồ sơ Chrome riêng
server.san_tk_luu(cid2, {"san": "tiktok", "user": "shop_tt2", "pass": "mk2", "ten_shop": "TT2"})                        # tài khoản dùng mật khẩu như cũ
r = server.san_tk_xem(cid2, "tiktok")
assert [(x["user"], x["ho_so"]) for x in r["ds"]] == [("shop_tt1", "Profile 2"), ("shop_tt2", "")], r
try:
    server.san_tk_luu(cid2, {"san": "tiktok", "user": "x", "pass": "", "ten_shop": ""}); assert False
except HTTPException:
    pass
try:
    server.san_tk_luu(cid2, {"san": "tiktok", "user": "x", "pass": "", "ho_so": "../../evil"}); assert False
except HTTPException:
    pass
lenh = []
server._san_chrome = lambda: ("chrome.exe", None)
class _P:
    def __init__(self, c, **k): lenh.append(c)
server.subprocess.Popen = _P
server._san_chep_tien_ich = lambda *a, **k: None
a = server.san_mo_trinh_duyet(cid2, {"san": "tiktok", "tk_user": "shop_tt1", "ho_so": "Default", "tu_ngay": "2026-12-01", "den_ngay": "2026-12-10"})
assert "--profile-directory=Profile 2" in lenh[-1] and "&kt=" not in a["url"] and "--profile-directory=Default" not in lenh[-1], (lenh[-1], a["url"])
b = server.san_mo_trinh_duyet(cid2, {"san": "tiktok", "tk_user": "shop_tt2", "ho_so": "Default", "tu_ngay": "2026-12-01", "den_ngay": "2026-12-10"})
assert "--profile-directory=Default" in lenh[-1] and "&kt=" in b["url"], (lenh[-1], b["url"])
server.san_tk_luu(cid2, {"san": "shopee", "user": "0900000000", "pass": "mk3", "ho_so": "Profile 3"})
c = server.san_mo_trinh_duyet(cid2, {"san": "shopee", "tk_user": "0900000000", "tu_ngay": "2026-12-01", "den_ngay": "2026-12-10"})
assert "&kt=" in c["url"] and "&gd=1" in c["url"] and "--profile-directory=Profile 3" in lenh[-1] and "&gd=1" not in b["url"], c["url"]
print("PASS 5: tài khoản có hồ sơ Chrome riêng mở đúng hồ sơ; có mật khẩu thì kèm mã đăng nhập (giữ phiên, không đăng xuất), không mật khẩu thì không kèm mã.")
