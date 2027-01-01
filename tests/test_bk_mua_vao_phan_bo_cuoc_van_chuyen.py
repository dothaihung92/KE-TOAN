import json
import os
import sqlite3
import sys
import tempfile

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# Bảng kê MUA VÀO: dòng cước / phí vận chuyển đi kèm hàng hoá phải được phân bổ vào tiền hàng, không còn dòng riêng,
# tổng tiền chưa thuế + thuế của từng hoá đơn đúng y hoá đơn gốc.

# ---- nhận dạng tên dòng ----
for ten in ("Cước vận chuyển", "cước phí vận chuyển hàng hoá", "Phí vận chuyển", "Chi phí vận chuyển", "Tiền vận chuyển",
            "Vận chuyển", "- Phí ship", "Phí giao hàng", "Cước vận tải", "Dịch vụ vận chuyển", "PHÍ VẬN CHUYỂN (HN-HCM)"):
    assert server._la_cuoc_van_chuyen(ten), ten
for ten in ("Dây cước", "Cước đá mài", "Xe vận chuyển hàng", "Thùng carton vận chuyển", "Bồn inox", "Cước viễn thông",
            "Phí dịch vụ", "Shipper bag", "Ống phi 21"):
    assert not server._la_cuoc_van_chuyen(ten), ten
print("PASS 1: nhận dạng đúng dòng cước/phí vận chuyển, không nhầm tên hàng.")

tmp = tempfile.mkdtemp()
real = sqlite3.connect(os.path.join(tmp, "t.db"), check_same_thread=False)
real.row_factory = sqlite3.Row


class KD:
    def __init__(self, c): self.c = c
    def execute(self, *a): return self.c.execute(*a)
    def executemany(self, *a): return self.c.executemany(*a)
    def executescript(self, *a): return self.c.executescript(*a)
    def commit(self): self.c.commit()
    def close(self): pass
    def __getattr__(self, n): return getattr(self.c, n)


server.db = lambda: KD(real)
server.DOWNLOAD_DIR = os.path.join(tmp, "dl")
os.makedirs(server.DOWNLOAD_DIR, exist_ok=True)
server.init_db()
real.execute("INSERT INTO companies (id, ten, mst) VALUES (7,'CT MUA','0312345678')")


def them_hd(so, dong, chua_thue, thue, tong):
    """dong = [(tên, đvt, số lượng, đơn giá, thành tiền, thuế suất)]"""
    ct = {"tgtcthue": chua_thue, "tgtthue": thue, "tgtttbso": tong,
          "hdhhdvu": [{"stt": i, "ten": t, "dvtinh": d, "sluong": sl, "dgia": dg, "thtien": tt, "ltsuat": ts, "tchat": 1}
                      for i, (t, d, sl, dg, tt, ts) in enumerate(dong, 1)]}
    real.execute("INSERT INTO invoices (company_id, loai, khmshdon, khhdon, shdon, tdlap, nbmst, nbten, nmmst, tgtcthue, tgtthue, tgtttbso, tthai, raw, detail_json) "
                 "VALUES (7,'purchase','1','C26MAA',?,'2026-12-09T00:00:00','0400000001','NCC','0312345678',?,?,?,'1',?,?)",
                 (so, chua_thue, thue, tong, json.dumps({"tthai": 1}), json.dumps(ct, ensure_ascii=False)))


# 1: hoá đơn bán hàng không thuế (giống mẫu người dùng gửi)
them_hd("1", [("Ruốc bông", "Hũ", 2000, 22000, 44000000, ""), ("Cước vận chuyển", "Thùng", 40, 30000, 1200000, "")], 45200000, 0, 45200000)
# 2: 3 dòng hàng, cước chia lẻ, thuế khác thuế suất (hàng 10%, cước 8%)
them_hd("2", [("Xi măng", "Bao", 3, 100000, 300000, "10%"), ("Gạch", "Viên", 3, 100000, 300000, "10%"),
              ("Cát", "Khối", 3, 100000, 300000, "10%"), ("Phí vận chuyển", "Chuyến", 1, 100001, 100001, "8%")], 1000001, 98000, 1098001)
# 3: hoá đơn CHỈ có cước (đơn vị vận tải) -> giữ nguyên
them_hd("3", [("Cước vận chuyển hàng hoá", "Chuyến", 1, 500000, 500000, "8%"), ("Phí bốc xếp", "Lần", 1, 100000, 100000, "8%")], 600000, 48000, 648000)

r = server.export_excel(7, 0, "01/10/2026", "31/12/2026", 0, 0)
wb = openpyxl.load_workbook(r.path, data_only=True)
ws = wb["Chi tiết MUA VÀO"]
dau = [c.value for c in ws[1]]
dong = [dict(zip(dau, row)) for row in ws.iter_rows(min_row=2, values_only=True)]
theo = lambda so: [d for d in dong if str(d["Số HĐ"]) == so]

a = theo("1")
assert len(a) == 1 and a[0]["Tên hàng hóa/dịch vụ"] == "Ruốc bông", a
assert (a[0]["Số lượng"], a[0]["Đơn giá"], a[0]["Thành tiền"], a[0]["Tiền thuế GTGT"]) == (2000, 22600, 45200000, 0), a[0]
print("PASS 2: 44.000.000 + cước 1.200.000 -> 1 dòng 45.200.000, đơn giá 22.600.")

b = theo("2")
assert [d["Tên hàng hóa/dịch vụ"] for d in b] == ["Xi măng", "Gạch", "Cát"], b
assert sum(d["Thành tiền"] for d in b) == 1000001 and sum(d["Tiền thuế GTGT"] for d in b) == 98000, b
assert sorted(d["Thành tiền"] for d in b) == [333333, 333334, 333334], b
print("PASS 3: chia đều theo tiền hàng, phần lẻ dồn 1 dòng -> tổng chưa thuế và thuế đúng tuyệt đối.")

c = theo("3")
assert len(c) == 2 and sum(d["Thành tiền"] for d in c) == 600000, c
print("PASS 4: hoá đơn chỉ có cước/dịch vụ vận tải -> giữ nguyên.")

bk = {str(row[2]): row for row in wb["BK Mua vào"].iter_rows(min_row=2, values_only=True) if row[1] == "C26MAA"}
assert (bk["1"][6], bk["1"][8], bk["1"][9], bk["1"][10]) == ("Ruốc bông", 45200000, 0, 45200000), bk["1"]
assert (bk["2"][8], bk["2"][9], bk["2"][10]) == (1000001, 98000, 1098001) and "vận chuyển" not in bk["2"][6].lower(), bk["2"]
assert "vận chuyển" in bk["3"][6].lower() and bk["3"][8] == 600000, bk["3"]
print("PASS 5: BK Mua vào khớp tổng hoá đơn, không còn ghi cước ở hoá đơn hàng hoá.")
print("ALL DONE")
