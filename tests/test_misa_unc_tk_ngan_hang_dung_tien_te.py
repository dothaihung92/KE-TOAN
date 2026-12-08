import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# UNC ghi thẳng vào MISA bị đưa vào TK "1122ACB" (Ngoại tệ) dù tài khoản đang đối chiếu là VND "1121ACB": mã 112x lấy từ chứng từ MẪU bất kỳ khi không học được
# qua lịch sử/số TK (tên TK MISA không có dấu '-' nên _misa_ma_hach_toan_theo_danh_muc không khớp). Chọn theo mã người dùng cấu hình + đúng tiền tệ.
TK = {"111", "1111", "112", "1121", "1121ACB", "1122", "1122ACB", "131", "331"}
c = server._misa_chon_tk_ngan_hang
assert c(TK, "1121ACB") == "1121ACB"                      # đúng mã người dùng cấu hình
assert c(TK, "1121-ACB") == "1121ACB"                     # khác dấu gạch
assert c(TK, "1121") == "1121ACB"                         # chỉ cấu hình '1121' -> TK con VND duy nhất (không phải 1122ACB)
assert c(TK, "1122") == "1122ACB"                         # tài khoản ngoại tệ -> TK con 1122
assert c(TK, "1122ACB") == "1122ACB"
assert c(TK | {"1121VCB"}, "1121") is None                # 2 TK con VND, không gợi ý rõ -> không đoán
assert c(TK | {"1121VCB"}, "1121VCB") == "1121VCB"
assert c({"1121", "1122"}, "1121") == "1121"              # công ty chỉ có TK cha: dùng TK cha
assert c(set(), "1121") is None
print("PASS 1: chọn mã 112x đúng tiền tệ theo mã người dùng cấu hình (VND không bao giờ ra 1122).")

# nguồn: client gửi ma_tk_ngan_hang cho cả xem trước và ghi thật
h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "doi_chieu_ngan_hang.html"), encoding="utf-8").read()
assert h.count("ma_tk_ngan_hang:") >= 2 and "maTkNh:" in h
print("PASS 2: màn Đối chiếu ngân hàng gửi mã TK MISA đã cấu hình khi xem trước/ghi UNT-UNC.")
