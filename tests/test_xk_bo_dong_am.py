import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# Dòng bán ÂM (trả hàng: Số lượng/Thành tiền < 0): Xuất Kho không hiện, không dò mã, không trừ/cộng tồn, không xuất file.
assert server._xk_dong_am({"sl": -48, "tt": -1939104}) and server._xk_dong_am({"sl": 5, "tt": -1}) and server._xk_dong_am({"sl": "-3", "tt": 0})
assert not server._xk_dong_am({"sl": 48, "tt": 1939104}) and not server._xk_dong_am({"sl": 0, "tt": 0}) and not server._xk_dong_am({"sl": "", "tt": None})
TON = [{"ma": "MH85", "ten": "Xịt Làm Bóng Bọc Ghế President's WaxOne Spray 450 ml, hương Brut", "dvt": "Chai", "ton": 100, "gia": 40398}]
GT = [{"sohd": "1", "ngay": "02/01/2026", "ten_sp": "Xịt Làm Bóng Bọc Ghế President's WaxOne Spray 450 ml. Hương Brut", "dvt": "Chai", "sl": -48, "dgia": 40398, "tt": -1939104},
      {"sohd": "2", "ngay": "03/01/2026", "ten_sp": "Xịt Làm Bóng Bọc Ghế President's WaxOne Spray 450 ml. Hương Brut", "dvt": "Chai", "sl": 48, "dgia": 40398, "tt": 1939104}]
out = server._xk_gan_ma_truc_tiep(TON, GT, {})
assert len(out) == 1 and out[0]["sl"] == 48 and out[0]["ma"] == "MH85", out
rows = server._gen_giathanh_export_rows(TON, server._xk_bo_dong_am(GT))
assert len(rows) == 1 and rows[0][5] == 48, rows
# giao diện: hàm lọc có mặt và áp dụng khi nạp lưới
html = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert "function xkDongAm(" in html and "filter(r=>!xkDongAm(r))" in html
print("PASS: dòng bán âm không hiện/không dò mã/không xuất kho; dòng dương giữ nguyên.")
