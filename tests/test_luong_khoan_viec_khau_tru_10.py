import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s

ts = s._luong_chuan_tham_so({}, 2025)
def dong(**kw):
    d = {"ma": "1", "ten": "A", "luong_cb": 10000000, "dong_bh": 1, "ngay_cong": 0}
    d.update(kw)
    return s._luong_chuan_dong_nhap(d)

# 1) tick Khoán việc: không BHXH (dù tick đóng), khấu trừ 10% trên thu nhập chịu thuế, không giảm trừ gia cảnh, đủ công vẫn bị 10%
a = s._luong_tinh_dong(dong(), ts, "03")
b = s._luong_tinh_dong(dong(khoan_viec=1), ts, "03")
assert a["bhxh_nld"] > 0 and a["thue_tncn"] == 0 or a["bhxh_nld"] > 0          # người thường: có BHXH
assert b["khoan_viec"] and b["thoi_vu"] and b["bhxh_nld"] == 0 and b["bhxh_dn"] == 0 and b["giam_tru_ban_than"] == 0, b
assert b["thue_tncn"] == round(b["tn_chiu_thue"] * 0.10), (b["thue_tncn"], b["tn_chiu_thue"])
# tick khoán việc ở bảng lương: KHÔNG phụ cấp nào, thuế = 10% x thu nhập (kể cả khi dưới 2 triệu), thực lãnh = thu nhập - thuế
c = s._luong_tinh_dong(dong(khoan_viec=1, luong_cb=1500000, tien_com=730000, muc_xang=1000000, muc_dt=1000000, trang_phuc=416000, di_lai=500000, tang_ca=200000, thuong_bh=300000, thuong_t13=100000), ts, "03")
assert c["tt_tien_com"] == c["xang_xe"] == c["dien_thoai"] == c["tt_trang_phuc"] == c["tt_di_lai"] == 0 and c["tn_khong_chiu_thue"] == 0, c
assert c["tang_ca"] == c["thuong_bh"] == c["thuong_t13"] == 0, c      # khoán việc: không tăng ca, thưởng bán hàng, thưởng T13
assert c["chi_phi_luong"] == 1500000 and c["thue_tncn"] == 150000 and c["tt_luong"] == 1350000, (c["chi_phi_luong"], c["thue_tncn"], c["tt_luong"])
print("PASS 1b: tick Khoán việc ở bảng lương: không phụ cấp/tăng ca/thưởng, thuế = 10% thu nhập, thực lãnh = thu nhập - thuế.")
assert b["canh_bao_bh"] is False
print("PASS 1: khoán việc -> không BHXH, khấu trừ 10% thuế TNCN, không giảm trừ gia cảnh.")

# 2) đọc cột "Khoán việc" từ Danh Sách Nhân Viên
hdr = ["Mã NV", "Họ và tên", "Đóng BHXH", "Khoán việc", "Lương Cơ bản"]
rows = [["1", "Nguyễn A", "", "x", "5000000"], ["2", "Trần B", "x", "", "6000000"]]
r = s._luong_dong_tu_nhan_vien(hdr, rows)
assert [x["khoan_viec"] for x in r] == [1, 0], r
print("PASS 2: đọc cột 'Khoán việc' từ Danh Sách Nhân Viên.")

# 3) kế hoạch chi phí cả năm: người khoán việc luôn có mặt (kể cả chưa có lương cơ bản), tổng khớp mục tiêu
def nv(i, bh, cb, kv=0): return s._luong_chuan_dong_nhap({"ma": str(i), "ten": "NV%d" % i, "luong_cb": cb, "dong_bh": bh, "khoan_viec": kv, "tien_com": 730000, "ngay_cong": 0})
pool = [nv(1, 1, 4960000), nv(2, 1, 4960000), nv(3, 0, 4960000, 1), nv(4, 0, 0, 1)]
MT = 600000000
for full in (False, True):
    th, tom = s._luong_ke_hoach(pool, 2025, 1, 12, MT, {}, 50.0, 0, None, full, None, None, 12000000, False, None, False)
    ng = {}
    for rows_ in th.values():
        for x in rows_:
            ng[x["ten"]] = ng.get(x["ten"], 0) + x["chi_phi_luong"]
    assert {"NV3", "NV4"} <= set(ng) and round(sum(ng.values())) == MT, (full, ng)
    kvr = [x for rows_ in th.values() for x in rows_ if x["ten"] in ("NV3", "NV4")]
    assert all(x["khoan_viec"] and x["bhxh_nld"] == 0 and abs(x["thue_tncn"] - x["tn_chiu_thue"] * 0.1) <= 1 and x["tn_khong_chiu_thue"] == 0 for x in kvr)
    assert all(x["tang_ca"] == 0 and x["thuong_bh"] == 0 for x in kvr), "kế hoạch không đẩy thưởng/tăng ca cho người khoán việc"
    assert all(not x["khoan_viec"] for rows_ in th.values() for x in rows_ if x["ten"] in ("NV1", "NV2"))
print("PASS 3: kế hoạch cả năm (cả 2 chế độ) luôn có người khoán việc, khấu trừ 10%, tổng khớp mục tiêu.")
h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert "'Khoán việc'" in h and "Khoán việc (khấu trừ 10%)" in h and "tickKv" in h and "blDoiKv" in h
print("PASS 4: giao diện có cột tick 'Khoán việc'.")
