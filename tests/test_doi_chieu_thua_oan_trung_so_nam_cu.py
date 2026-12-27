# Đối chiếu báo "THỪA trong MISA" oan: hóa đơn số 1 năm nay mất khỏi dữ liệu tra cứu (hoặc ghi 0đ) nhưng có trong Bảng kê đã lưu;
# nhà cung cấp đánh số lại từ 1 mỗi năm nên hóa đơn số 1 NĂM CŨ không được coi là "đã có trong tra cứu".
import os, sys, sqlite3, datetime, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

HEADER = ["Ký hiệu", "Số HĐ", "Ngày", "Người bán", "MST bán", "STT", "Mã vt", "Tên hàng hóa/dịch vụ", "ĐVT", "Số lượng", "Đơn giá",
          "Thành tiền", "Thuế suất", "Tiền thuế GTGT", "Nợ", "Có"]
def bk(kh, so, ngay, mst, tt, th):
    return [kh, so, ngay, "NCC", mst, 1, "", "May túi", "cái", 1, tt, tt, "8%", th, "6427", "331"]
BK = [bk("K26DAA", "555", "01/01/2026", "0100109106", 100000, 8000), bk("C26TAB", "1", "27/01/2026", "1201632032", 58080000, 4646400), bk("C26TAB", "2", "28/02/2026", "1201632032", 30000000, 2400000)]
HD = lambda mst, kh, so, ngay, ds, th, tt="1": (1, "purchase", mst, "0311836887", kh, so, ngay + "T08:00:00", ds, th, tt, "{}", None)
# thêm 1 hóa đơn đầu tháng 1 để khung ngày đối chiếu bao cả 27/01
CO_SAN = [HD("1201632032", "C26TAB", "2", "2026-02-28", 30000000, 2400000), HD("0100109106", "K26DAA", "555", "2026-01-01", 100000, 8000)]
MISA = [("1201632032", "1", 58080000, 4646400, datetime.datetime(2026, 1, 27)), ("1201632032", "2", 30000000, 2400000, datetime.datetime(2026, 2, 28)),
        ("0100109106", "555", 100000, 8000, datetime.datetime(2026, 1, 1))]


class Cur:
    def execute(s, sql, params=()):
        s.sql, s.p = sql, tuple(params) if isinstance(params, (tuple, list)) else (params,); return s
    def fetchall(s):
        if "FROM sys.columns" in s.sql:
            return [("AccountObjectTaxCode", "nvarchar"), ("InvNo", "nvarchar"), ("TotalTurnoverAmount", "money"), ("TotalVATAmount", "money"), ("RefDate", "datetime")] if s.p[0] == "PUInvoice" else []
        if "FROM PUInvoice" in s.sql:
            return [r for r in MISA if s.p[0] <= r[4] <= s.p[1]]
        return []
    def fetchone(s): return None


class Conn:
    def cursor(s): return Cur()
    def close(s): pass


def chay(hd):
    def db():
        c = sqlite3.connect(":memory:"); c.row_factory = sqlite3.Row
        c.execute("CREATE TABLE invoices (company_id INTEGER, loai TEXT, nbmst TEXT, nmmst TEXT, khhdon TEXT, shdon TEXT, tdlap TEXT, tgtcthue REAL, tgtthue REAL, tthai TEXT, raw TEXT, detail_json TEXT)")
        c.execute("CREATE TABLE companies (id INTEGER PRIMARY KEY, save_dir TEXT)"); c.execute("INSERT INTO companies VALUES (1, '')")
        c.execute("CREATE TABLE nhap_lieu (company_id INTEGER, loai TEXT, header_json TEXT, rows_json TEXT, updated_at TEXT)")
        c.executemany("INSERT INTO invoices VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", hd)
        c.execute("INSERT INTO nhap_lieu VALUES (1,'in',?,?,'x')", (json.dumps(HEADER), json.dumps(BK)))
        c.commit(); return c
    goc = server.db, server._misa_sql_connect
    server.db, server._misa_sql_connect = db, lambda cid, database=None: Conn()
    try:
        return server._misa_doi_chieu_import_toan_bo(1, "X")["mua_hang"]
    finally:
        server.db, server._misa_sql_connect = goc


def dung(mh, ly_do):
    assert not mh["thua"] and not mh["thieu"] and not mh["lech"] and mh["tong_khop"], (ly_do, mh)

dung(chay(CO_SAN + [HD("1201632032", "C25TAB", "1", "2025-01-25", 40000000, 3200000)]), "HĐ số 1 năm 2025 che mất HĐ số 1 năm 2026")
dung(chay(CO_SAN + [HD("0999999999", "C26TAB", "1", "2025-03-05", 1000, 80)]), "NCC khác cùng ký hiệu + số, ngoài kỳ")
dung(chay(CO_SAN + [HD("1201632032", "C26TAB", "1", "2026-01-27", 0, 0)]), "dữ liệu tra cứu ghi 0đ")
dung(chay(CO_SAN), "mất hẳn khỏi tra cứu")
dung(chay(CO_SAN + [HD("1201632032", "C26TAB", "1", "2026-01-27", 58080000, 4646400)]), "bình thường")
print("PASS 1: không còn báo THỪA oan khi hóa đơn có trong Bảng kê đã lưu.")

mh = chay(CO_SAN + [HD("1201632032", "C26TAB", "1", "2026-01-27", 58080000, 4646400, "6")])
assert [x["so_hd"] for x in mh["thua"]] == ["1"] and "Trang Thuế" in mh["thua"][0]["ghi_chu"], mh["thua"]
assert server._doi_chieu_xuat_rows({"mua_hang": mh})[0][-1] == mh["thua"][0]["ghi_chu"]
MISA.append(("0300000001", "77", 500000, 40000, datetime.datetime(2026, 2, 10)))
mh = chay(CO_SAN)
assert [x["so_hd"] for x in mh["thua"]] == ["77"] and "tra cứu lại tháng 02/2026" in mh["thua"][0]["ghi_chu"], mh["thua"]
print("PASS 2: còn THỪA thật thì ghi rõ lý do (hóa đơn bị hủy trên trang Thuế / không có trong tra cứu), cả trong file Excel.\nALL DONE")
