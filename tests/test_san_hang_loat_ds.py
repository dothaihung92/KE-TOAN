import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

server.DATA_DIR = tempfile.mkdtemp()
server.DB_PATH = os.path.join(server.DATA_DIR, "t.db") if hasattr(server, "DB_PATH") else None
try:
    server.init_db()
except Exception:
    pass
conn = server.db()
conn.execute("INSERT INTO companies (ten, mst) VALUES ('CTY A','0100000001')")
conn.execute("INSERT INTO companies (ten, mst) VALUES ('CTY B','0100000002')")
conn.commit()
ids = {r["ten"]: r["id"] for r in conn.execute("SELECT id, ten FROM companies").fetchall()}
conn.close()
server.san_tk_luu(ids["CTY A"], {"san": "shopee", "user": "u1", "pass": "x", "ten_shop": "S1"})
server.san_tk_luu(ids["CTY A"], {"san": "lazada", "user": "u2", "pass": "", "ho_so": "Profile 2"})
r = server.san_hang_loat_ds()["cong_ty"]
assert [c["ten"] for c in r] == ["CTY A"], r              # CTY B chưa lưu tài khoản -> không hiện
sans = {s["san"]: s for s in r[0]["san"]}
assert set(sans) == {"shopee", "lazada"}
assert sans["lazada"]["tai_khoan"][0]["ho_so"] == "Profile 2" and sans["shopee"]["tai_khoan"][0]["co_mat_khau"]
assert sans["shopee"]["tu"] and sans["shopee"]["den"] and sans["shopee"]["can_dc"] == 0
print("PASS: danh sách hàng loạt chỉ hiện công ty có tài khoản sàn, kèm hồ sơ Chrome + khoảng ngày.")
