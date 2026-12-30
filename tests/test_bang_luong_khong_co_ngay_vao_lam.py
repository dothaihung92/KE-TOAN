"""Không ghi Tháng/Năm vào làm -> không lên bảng lương (kể cả dòng đã lưu). Dữ liệu giả. Chạy: python3 tests/test_bang_luong_khong_co_ngay_vao_lam.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s

H = ["Mã NV", "Họ và tên", "Tháng/Năm vào làm", "Thử việc từ", "Thử việc đến", "Lương Cơ bản"]
NV = [["1", "Có Ngày", "01/01/2022", "", "", 5000000], ["2", "Không Ngày", "", "", "", 5000000],
      ["3", "Đang Thử Việc", "", "01/03/2026", "30/04/2026", 5000000], ["4", "Ghi Sai", "chưa rõ", "", "", 5000000]]
ten = lambda ds: [r["ten"] for r in ds]
assert ten(s._luong_dong_tu_nhan_vien(H, NV, 0, 2026, 1)) == ["Có Ngày"]
assert ten(s._luong_dong_tu_nhan_vien(H, NV, 0, 2026, 3)) == ["Có Ngày", "Đang Thử Việc"]
assert ten(s._luong_dong_tu_nhan_vien(H, NV, 0, 2026, 5)) == ["Có Ngày"]                      # hết thử việc, chưa ghi ngày vào làm
assert [x["ten"] for x in s._luong_nv_chua_vao_lam(H, NV, 2026, 3)] == ["Không Ngày", "Ghi Sai"]
# danh sách cũ không có cột "Tháng/Năm vào làm" -> giữ như trước
assert ten(s._luong_dong_tu_nhan_vien(["Mã NV", "Họ và tên"], [["1", "A"]], 0, 2026, 1)) == ["A"]
# bảng lương đã lưu: gỡ đúng người chưa ghi ngày, giữ dòng gõ tay không có trong danh sách
tk = {}
da_luu = {"01": [{"ma": "1", "ten": "Có Ngày"}, {"ma": "2", "ten": "Không Ngày"}, {"ma": "", "ten": "không ngày"}, {"ma": "", "ten": "Người Gõ Tay"}]}
assert ten(s._luong_bo_chua_vao_lam(H, NV, 2026, da_luu, tk)["01"]) == ["Có Ngày", "Người Gõ Tay"] and tk["dong"] == 2
print("OK test_bang_luong_khong_co_ngay_vao_lam")
