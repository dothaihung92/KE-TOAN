"""Phần nền của tiện ích phải cùng bản với manifest và có trong danh sách cập nhật — lệch bản thì Chrome chạy phần nền cũ mà không báo gì (ca thật: đăng nhập MISA không gõ mật khẩu, không có nhật ký)."""
import json, os, re
goc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ti = os.path.join(goc, "tien_ich_chrome", "xuat_don_tmdt")
mf = json.load(open(os.path.join(ti, "manifest.json"), encoding="utf-8"))
sw = mf["background"]["service_worker"]
nen = open(os.path.join(ti, sw), encoding="utf-8").read()
assert re.search(r"const BAN='([^']+)'", nen)[1] == mf["version"], "BAN trong phần nền khác version trong manifest.json"
up = open(os.path.join(goc, "update.py"), encoding="utf-8").read()
can = {sw} | {f for c in mf["content_scripts"] for f in c["js"]}
for f in sorted(can):
    assert os.path.isfile(os.path.join(ti, f)) and f'"tien_ich_chrome/xuat_don_tmdt/{f}"' in up, f + " thiếu trong update.py"
# mọi lệnh import_hd.js gửi cho phần nền đều có chỗ xử lý
ih = open(os.path.join(ti, "import_hd.js"), encoding="utf-8").read()
thieu = {x for x in re.findall(r"loai:'([\w-]+)'", ih) if f"m.loai==='{x}'" not in nen}
assert not thieu, thieu
print("PASS: phần nền cùng bản", mf["version"], "— đủ file trong danh sách cập nhật, đủ lệnh.")
