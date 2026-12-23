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

DN = {"mst": "0316267842", "user": "a@b.vn", "pass": "Mk#1"}
def lay(pm="misa", loai="mtt"):
    return server.ih_mot_lan(server.ih_chay(cid, {"phan_mem": pm, "loai": loai, "ten_file": ten})["ma"])["dn"]

# dữ liệu bản .635 (MISA, lưu chung) vẫn dùng được
with open(server._ih_cau_hinh_duong_dan(cid), "w", encoding="utf-8") as f:
    json.dump({"phan_mem": "misa", "loai": "mtt", "link_dn": "https://app3.meinvoice.vn/V3", "dn_mst": "0316267842", "dn_user": "cu@b.vn", "dn_pass": server._san_bao_mat("cu")}, f)
assert lay() == {"mst": "0316267842", "user": "cu@b.vn", "pass": "cu"} and server.ih_cau_hinh_xem(cid)["dang_nhap"]["misa"]["link"].endswith("/V3")

server.ih_cau_hinh_luu(cid, dict(co_ban, dang_nhap=DN))
c = server.ih_cau_hinh_xem(cid)
assert c["dang_nhap"]["misa"] == {"link": "", "gia_tri": {"mst": "0316267842", "user": "a@b.vn"}, "da_luu": ["pass"]}, c["dang_nhap"]      # không trả mật khẩu
assert "Mk#1" not in json.dumps(c) and "Mk#1" not in open(server._ih_cau_hinh_duong_dan(cid), encoding="utf-8").read()
assert [(o["k"], o["buoc"]) for o in c["ds_phan_mem"]["misa"]["dang_nhap"]["o"]] == [("mst", 1), ("user", 1), ("pass", 2)]
server.ih_cau_hinh_luu(cid, dict(co_ban, loai="thuong"))                        # lưu mục khác -> giữ tài khoản
server.ih_cau_hinh_luu(cid, dict(co_ban, dang_nhap=dict(DN, **{"pass": ""})))   # để trống -> giữ mật khẩu cũ

r = server.ih_chay(cid, {"loai": "mtt", "ten_file": ten})
assert "Mk#1" not in " ".join(mo[-1])                                           # không nằm trên địa chỉ trang
class Rq:
    def __init__(s, o): s.headers = {"origin": o} if o else {}
try: server.ih_mot_lan(r["ma"], Rq("https://trang-la.vn")); assert False
except HTTPException as e: assert e.status_code == 403
assert server.ih_mot_lan(r["ma"], Rq("chrome-extension://abc"))["dn"] == DN
assert server.ih_mot_lan(r["ma"])["dn"] is None                                 # chỉ trả 1 lần

# phần mềm KHÁC (giả định) có ô đăng nhập khác hẳn: lưu / xoá tách riêng, không đụng tới MISA
server._IH_PM["pmx"] = {"ten": "PM X", "loai": {"t": {"ten": "T", "url": "https://x.vn/import"}},
                        "dang_nhap": {"mo_ta": "1 bước", "o": [{"k": "ten_dn", "ten": "Tên đăng nhập", "buoc": 1}, {"k": "pass", "ten": "Mật khẩu", "buoc": 1, "bi_mat": True}]}}
server.ih_cau_hinh_luu(cid, {"phan_mem": "pmx", "loai": "t", "link_dn": "https://x.vn/dn", "dang_nhap": {"ten_dn": "xx", "pass": "PX", "la": "bỏ qua"}})
c = server.ih_cau_hinh_xem(cid)
assert c["phan_mem"] == "pmx" and c["dang_nhap"]["pmx"] == {"link": "https://x.vn/dn", "gia_tri": {"ten_dn": "xx"}, "da_luu": ["pass"]}
assert lay("pmx", "t") == {"ten_dn": "xx", "pass": "PX"} and mo[-1][-1].startswith("https://x.vn/dn#") and lay() == DN
server.ih_cau_hinh_luu(cid, {"phan_mem": "pmx", "loai": "t", "xoa_dang_nhap": True})
assert lay("pmx", "t") is None and lay() == DN
try: server.ih_cau_hinh_luu(cid, dict(co_ban, dang_nhap={"user": ""})); assert False
except HTTPException as e: assert "Email" in e.detail
# nhật ký import: chỉ nhận theo mã việc thật, có tiêu đề công ty/file, giới hạn độ dài
ma = server.ih_chay(cid, {"phan_mem": "misa", "loai": "mtt", "ten_file": ten})["ma"]
assert not server.ih_nhat_ky_ghi({"ma": "sai", "dong": ["x"]})["ok"] and server.ih_nhat_ky_xem()["text"] == ""
server.ih_nhat_ky_ghi({"ma": ma, "dong": ["bấm Tiếp theo", "y" * 999]}); server.ih_nhat_ky_ghi({"ma": ma, "dong": ["bấm Nhập khẩu"]})
t = server.ih_nhat_ky_xem()["text"]
assert t.count("=====") == 2 and "0316267842" in t and "bấm Nhập khẩu" in t and "y" * 401 not in t
print("PASS: tài khoản đăng nhập lưu riêng từng phần mềm hoá đơn (ô khác nhau), mã hoá, giữ/xoá đúng, chỉ giao cho tiện ích 1 lần.")
