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
