import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
from fastapi import HTTPException

server.DATA_DIR = tempfile.mkdtemp()
server.DOWNLOAD_DIR = tempfile.mkdtemp()
server.DB_PATH = os.path.join(server.DATA_DIR, "t.db")
server.init_db()
conn = server.db()
conn.execute("INSERT INTO companies (ten, mst) VALUES ('CTY A','0316267842')")
conn.commit()
cid = conn.execute("SELECT id FROM companies").fetchone()["id"]
conn.close()

# cấu hình
c = server.ih_cau_hinh_xem(cid)
assert c["phan_mem"] == "misa" and c["loai"] == "thuong" and set(c["ds_phan_mem"]["misa"]["loai"]) == {"thuong", "mtt"}
server.ih_cau_hinh_luu(cid, {"loai": "mtt", "link_dn": "https://app3.meinvoice.vn/", "ho_so": "Profile 2", "mau": "2C26MYY"})
c = server.ih_cau_hinh_xem(cid)
assert c["loai"] == "mtt" and c["ho_so"] == "Profile 2" and c["mau"] == "2C26MYY"
for xau in ({"link_dn": "http://x"}, {"loai": "khac"}, {"ho_so": "a/b"}):
    try:
        server.ih_cau_hinh_luu(cid, xau); assert False, xau
    except HTTPException:
        pass

# file đã xuất của đúng công ty (theo MST), mới nhất trước
for ten in ("XUAT_HOA_DON_GOP_Shopee_0316267842_20261221_1531.xlsx", "XUAT_HOA_DON_Shopee_0999999999_20261221_1531.xlsx", "DIEU_CHINH_HOA_DON_X_0316267842_20261221_1600.xlsx", "khac.xlsx"):
    open(os.path.join(server.DOWNLOAD_DIR, ten), "wb").write(b"PK-test")
fl = server.ih_ds_file(cid)["file"]
ten_fl = {f["ten"] for f in fl}
assert "XUAT_HOA_DON_GOP_Shopee_0316267842_20261221_1531.xlsx" in ten_fl and "DIEU_CHINH_HOA_DON_X_0316267842_20261221_1600.xlsx" in ten_fl
assert not any("0999999999" in t or t == "khac.xlsx" for t in ten_fl)

# chạy: mở Chrome (giả) -> mã dùng để tiện ích lấy file -> báo kết quả
mo = []
server._san_chrome = lambda: ("chrome.exe", "")
server.subprocess.Popen = lambda lenh, **k: mo.append(lenh)
r = server.ih_chay(cid, {"loai": "mtt", "ten_file": "XUAT_HOA_DON_GOP_Shopee_0316267842_20261221_1531.xlsx"})
assert r["ok"] and mo and "--profile-directory=Profile 2" in mo[0] and mo[0][-1].startswith("https://app3.meinvoice.vn/#ketoan-import=mtt&kt=" + r["ma"]), mo
assert server.ih_cho()["ma"] == r["ma"]          # địa chỉ mất #mã: tiện ích hỏi phần mềm có việc đang chờ
t = server.ih_mot_lan(r["ma"])
assert t["loai"] == "mtt" and t["target"].endswith("/nhap-khau/22") and t["mau"] == "2C26MYY" and t["b64"]
assert server.ih_cho()["ma"] == ""              # đã có tab nhận việc -> không giao lần nữa
server.ih_bao({"ma": r["ma"], "ok": True, "msg": "Đã nhập khẩu xong"})
assert server.ih_ket_qua(r["ma"])["ket_qua"]["ok"]
r3 = server.ih_chay(cid, {"loai": "thuong", "ten_file": "DIEU_CHINH_HOA_DON_X_0316267842_20261221_1600.xlsx"})
assert server.ih_mot_lan(r3["ma"])["dc"] is True and t["dc"] is False          # file điều chỉnh -> tiện ích chọn "Hóa đơn điều chỉnh" + "Tiếp tục nhập khẩu"
# không có link đăng nhập -> mở thẳng trang nhập khẩu loại thường
server.ih_cau_hinh_luu(cid, {"loai": "thuong", "link_dn": ""})
mo.clear()
r2 = server.ih_chay(cid, {"loai": "thuong", "ten_file": "XUAT_HOA_DON_GOP_Shopee_0316267842_20261221_1531.xlsx", "ho_so": ""})
assert mo[0][-1].startswith("https://app3.meinvoice.vn/v3/hoa-don/nhap-khau/3#ketoan-import=thuong"), mo
# việc cũ chưa ai nhận bị thay bằng việc mới; tiện ích chỉ nhận việc MỚI NHẤT + có MST để đối chiếu công ty
r4 = server.ih_chay(cid, {"loai": "thuong", "ten_file": "XUAT_HOA_DON_GOP_Shopee_TikTok_0316267842_20261221_1531.xlsx"}) if False else None
ten_a = "XUAT_HOA_DON_GOP_Shopee_0316267842_20261221_1531.xlsx"
ra = server.ih_chay(cid, {"loai": "thuong", "ten_file": ten_a})
rb = server.ih_chay(cid, {"loai": "mtt", "ten_file": ten_a})
assert server.ih_cho()["ma"] == rb["ma"] and server.ih_mot_lan(rb["ma"])["mst"] == "0316267842"
try:
    server.ih_mot_lan(ra["ma"]); assert False          # việc cũ đã bị thay thế
except HTTPException:
    pass
# file không tồn tại -> lỗi
try:
    server.ih_chay(cid, {"loai": "thuong", "ten_file": "../../etc/passwd"}); assert False
except HTTPException:
    pass
print("PASS: import tự động MISA — cấu hình, danh sách file theo MST, mở Chrome đúng hồ sơ/URL, mã lấy file, báo kết quả.")
