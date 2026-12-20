import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# Hồ sơ Chrome MỚI tạo chưa kịp ghi vào 'Local State' (Chrome ghi định kỳ/khi thoát): phần mềm vẫn phải liệt kê được qua thư mục Profile N + file Preferences.
ud = tempfile.mkdtemp()
with open(os.path.join(ud, "Local State"), "w", encoding="utf-8") as f:
    json.dump({"profile": {"last_used": "Default", "info_cache": {"Default": {"name": "Đỗ Thái", "user_name": "a@gmail.com"}}}}, f)
for ten, pref in (("Default", {}), ("Profile 3", {"profile": {"name": "CÔNG TY TNHH KING'S STELLA GROUP"}}), ("Profile 4", {"profile": {"name": "Shop 2"}, "account_info": [{"email": "b@gmail.com"}]})):
    os.makedirs(os.path.join(ud, ten))
    with open(os.path.join(ud, ten, "Preferences"), "w", encoding="utf-8") as f:
        json.dump(pref, f)
os.makedirs(os.path.join(ud, "Crashpad")); os.makedirs(os.path.join(ud, "Profile 9"))      # thư mục lạ / không có Preferences: bỏ qua
server._san_chrome = lambda: ("chrome.exe", ud)
r = server.san_chrome_ho_so()
tm = {x["thu_muc"]: x for x in r["ho_so"]}
assert set(tm) == {"Default", "Profile 3", "Profile 4"}, tm
assert tm["Default"]["ten"] == "Đỗ Thái" and tm["Default"]["dung_gan_nhat"] is True and r["ho_so"][0]["thu_muc"] == "Default"
assert tm["Profile 3"]["ten"] == "CÔNG TY TNHH KING'S STELLA GROUP" and tm["Profile 4"]["email"] == "b@gmail.com"
print("PASS: liệt kê cả hồ sơ Chrome mới tạo chưa có trong Local State (tên lấy từ Preferences).")
