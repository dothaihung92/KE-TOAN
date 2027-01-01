import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import san_tmdt as m

def dong(ma, ten, sku, tien, sl=1):
    return {"ma_don": ma, "ten_hang": ten, "sku": sku, "so_luong": sl, "thanh_tien": tien, "phi_vc": False}
D = [dong("O1", "Sách Kế toán", "SACH01", 105000), dong("O1", "Kem dưỡng da", "KD02", 108000), dong("O1", "Nước mắm Phú Quốc", "NM03", 50000), dong("O1", "Áo thun", "AO04", 110000),
     {**dong("O1", "Phí vận chuyển", "", 10800), "phi_vc": True}]
Q = [{"khoa": "sách", "thue": "5"}, {"khoa": "KD02", "thue": "8"}, {"khoa": "nuoc mam", "thue": "KCT"}]
r = m.sang_hoa_don_gtgt(D, "shopee", 10, "01/01/2026", quy_tac=Q)
ts = [x[15] for x in r]; thue = [x[16] for x in r]; thanh = [x[14] for x in r]
assert ts == [5, 8, "KCT", 10, 10], ts                      # sách 5, kem 8, nước mắm KCT, áo = chung 10, phí vận chuyển 10
assert thanh[0] == 100000 and thue[0] == 5000 and thue[2] == 0 and thanh[2] == 50000 and thanh[3] == 100000, (thanh, thue)
assert all(x[17] == x[14] + x[16] for x in r)
print("PASS 1: mỗi mặt hàng một thuế suất riêng theo từ khoá/SKU, hàng không khớp dùng thuế suất chung, phí VC 10%.")
r2 = m.sang_hoa_don_gtgt(D, "shopee", 10, "01/01/2026")
assert [x[15] for x in r2] == [10, 10, 10, 10, 10]
print("PASS 2: không có quy tắc thì như cũ.")
so = m.so_moi(); m.ghi_so_xuat(so, D, "shopee", 10, "01/01/2026", "lo1", quy_tac=Q)
dg = so["don"]["O1"]["dong"]
assert [(l["ts"], l["kct"]) for l in dg] == [(5.0, False), (8.0, False), (0.0, True), (10.0, False), (10.0, False)], dg
print("PASS 3: sổ ghi thuế suất từng dòng (để hoá đơn điều chỉnh giảm dùng đúng thuế suất của mặt hàng).")
h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert "quy_tac_thue" in h and "xhdQuyTac" in h
print("PASS 4: giao diện có ô nhập thuế suất theo mặt hàng.")
