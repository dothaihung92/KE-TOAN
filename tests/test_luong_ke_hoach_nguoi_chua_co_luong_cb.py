import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s

# Công ty có 2 người đóng BHXH (có lương cơ bản) + 8 người KHÔNG đóng BHXH, chưa có Lương cơ bản/phụ cấp. Tick "Đưa cả người không đóng BHXH":
# 8 người này phải có lương (làm < 14 ngày/tháng) chứ không bị bỏ — trước đây 2 người có BHXH nhận hết cả năm.
def nv(i, bh, cb, pc=True):
    return s._luong_chuan_dong_nhap({"ma": str(i), "ten": "NV%d" % i, "luong_cb": cb, "dong_bh": bh, "tien_com": 730000 if pc else 0, "trang_phuc": 400000 if pc else 0,
                                     "muc_dt": 1000000 if pc else 0, "muc_xang": 2000000 if pc else 0, "ngay_cong": 0})
pool = [nv(1, 1, 4960000), nv(2, 1, 4960000)] + [nv(i, 0, 0, False) for i in range(3, 11)]
MT = 1178207172

def chay(full, co_tick):
    th, tom = s._luong_ke_hoach(pool, 2025, 1, 12, MT, {}, 50.0, 0, None, full, None, None, 12000000, True, None, co_tick)
    ng = {}
    for rows in th.values():
        for r in rows:
            ng[r["ten"]] = ng.get(r["ten"], 0) + r["chi_phi_luong"]
    return th, tom, ng

th, tom, ng = chay(False, False)
assert set(ng) == {"NV1", "NV2"}, ng                                  # không tick: như cũ
th, tom, ng = chay(False, True)
assert len(ng) == 10 and all(v > 0 for v in ng.values()) and round(sum(ng.values())) == MT, ng
for t, rows in th.items():
    tv = [r for r in rows if r["ten"] not in ("NV1", "NV2")]
    assert len(tv) == 8 and all(0 < float(r["ngay_lam"]) < 14 and not r["dong_bh"] for r in tv), (t, [(r["ten"], r["ngay_lam"]) for r in tv])   # làm dưới 14 ngày, không BHXH
assert any("chưa có Lương cơ bản" in w for w in tom["canh_bao"])
print("PASS 1: tick 'Đưa cả người không đóng BHXH' -> 8 người chưa có lương cơ bản vẫn có lương mọi tháng (làm < 14 ngày, không BHXH), tổng khớp mục tiêu.")
th, tom, ng = chay(True, True)
assert len(ng) == 10 and round(sum(ng.values())) == MT
print("PASS 2: chế độ 'Làm full ngày công' cũng đưa đủ 10 người.")

# Cả danh sách CHƯA AI có Lương cơ bản/phụ cấp (2 người vào làm 01/2022, nghỉ 12/2022, không tick gì): trước đây báo 'chưa có nhân viên nào vào làm' — nay vẫn lập bảng lương
hdr = ["Mã NV", "Họ và tên", "Tháng/Năm vào làm", "Đóng BHXH", "Tháng/Năm nghỉ việc", "Chức vụ"]
rows_nv = [["1", "Nguyễn Minh Phán", "01/2022", "", "12/2022", "Phó"], ["2", "Trần Văn Tuấn", "01/2022", "", "12/2022", "Phó"]]
pool2 = lambda t: [r for r in s._luong_dong_tu_nhan_vien(hdr, rows_nv, 0, 2022, int(t))]
for full in (True, False):
    th, tom = s._luong_ke_hoach(pool2, 2022, 1, 12, 137520000, {}, 50.0, 0, None, full, None, None, 12000000, False, None, False)
    assert len(th) == 11 and all(len(v) == 2 for v in th.values())      # nghỉ việc 12/2022: tháng nghỉ không còn lên bảng lương (T1–T11), (full, {k: len(v) for k, v in th.items()})
    assert round(sum(r["chi_phi_luong"] for v in th.values() for r in v)) == 137520000
print("PASS 3: danh sách chưa ai có lương cơ bản -> vẫn đưa 2 người vào bảng lương cả năm (tổng khớp), đơn giá = lương tối thiểu vùng I của năm.")
