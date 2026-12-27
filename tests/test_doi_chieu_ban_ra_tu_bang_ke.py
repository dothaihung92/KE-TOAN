# Đối chiếu bán hàng ra "0 hóa đơn": dữ liệu tra cứu không có hóa đơn bán ra, phải lấy Bảng kê ĐẦU RA đã lưu — bảng này dùng cột
# "Số hóa đơn / Ngày lập / MST người mua / Doanh số bán chưa thuế" (khác Đầu vào), trước đây đọc thành rỗng.
import os, sys, sqlite3, datetime, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

H = ["STT", "Ký hiệu mẫu", "Ký hiệu HĐ", "Số hóa đơn", "Ngày lập", "Tên người mua", "MST người mua", "Mặt hàng",
     "Doanh số bán chưa thuế", "Thuế GTGT", "Trạng thái", "Kết quả", "Thành tiền USD", "Tỷ giá"]
def dong(i, so, ngay, mst, ds, th):
    return [i, "1", "C26TCK", so, ngay, "Khách " + so, mst, "Hàng", ds, th, "", "", "", ""]
BK = [dong(1, "1", "02/01/2026", "0301310125", 47194000, 4719400), dong(2, "2", "05/01/2026", "0312516424", 7350000, 735000),
      dong(3, "3", "05/01/2026", "KL", 7000000, 700000), dong(4, "3", "05/01/2026", "KL", 100000, 10000),
      dong(5, "625", "30/11/2026", "0312927784", 18000000, 1440000)]
MISA = [("0301310125", "1", "C26TCK", 51913400, 4719400, datetime.datetime(2026, 1, 2)),
        ("0312516424", "2", "C26TCK", 8085000, 735000, datetime.datetime(2026, 1, 5)),
        ("", "3", "C26TCK", 7810000, 710000, datetime.datetime(2026, 1, 5)),
        ("0312927784", "625", "C26TCK", 19440000, 1440000, datetime.datetime(2026, 11, 30)),
        ("0300000000", "9", "C25TCK", 1100000, 100000, datetime.datetime(2025, 6, 1))]      # năm trước: ngoài kỳ


class Cur:
    def execute(s, sql, params=()):
        s.sql, s.p = sql, tuple(params) if isinstance(params, (tuple, list)) else (params,); return s
    def fetchall(s):
        if "FROM sys.columns" in s.sql:
            return [(c, "money") for c in ("AccountObjectTaxCode", "InvNo", "InvSeries", "TotalAmount", "TotalVATAmount")] + [("RefDate", "datetime")] if s.p[0] == "SAVoucher" else []
        if "FROM SAVoucher" in s.sql:
            return [r for r in s.misa if not s.p or s.p == ("",) or s.p[0] <= r[5] <= s.p[1]]
        return []
    def fetchone(s): return None


class Conn:
    def cursor(s): return Cur()
    def close(s): pass


def chay(bang_ke, misa):
    def db():
        c = sqlite3.connect(":memory:"); c.row_factory = sqlite3.Row
        c.execute("CREATE TABLE invoices (company_id INTEGER, loai TEXT, nbmst TEXT, nmmst TEXT, khhdon TEXT, shdon TEXT, tdlap TEXT, tgtcthue REAL, tgtthue REAL, tthai TEXT, raw TEXT, detail_json TEXT)")
        c.execute("CREATE TABLE companies (id INTEGER PRIMARY KEY, save_dir TEXT)"); c.execute("INSERT INTO companies VALUES (1, '')")
        c.execute("CREATE TABLE nhap_lieu (company_id INTEGER, loai TEXT, header_json TEXT, rows_json TEXT, updated_at TEXT)")
        if bang_ke:
            c.execute("INSERT INTO nhap_lieu VALUES (1,'out',?,?,'x')", (json.dumps(H), json.dumps(bang_ke)))
        c.commit(); return c
    goc = server.db, server._misa_sql_connect
    Cur.misa = misa
    server.db, server._misa_sql_connect = db, lambda cid, database=None: Conn()
    try:
        return server._misa_doi_chieu_import_toan_bo(1, "X")
    finally:
        server.db, server._misa_sql_connect = goc


bh = chay(BK, MISA)["ban_hang"]
assert bh["tong_hd_nguon"] == 4 and bh["tong_khop"] and len(bh["bo_sung_bang_ke"]) == 4, bh
assert bh["tong_ds_nguon"] == 79644000 == bh["tong_ds_misa"] and bh["tong_thue_nguon"] == 7604400, bh
print("PASS 1: không có hóa đơn bán ra trong tra cứu -> lấy Bảng kê Đầu ra, khớp MISA, không tính năm trước.")

bh = chay(BK, [r for r in MISA if r[1] != "625"] + [("0300000000", "700", "C26TCK", 2200000, 200000, datetime.datetime(2026, 11, 1))])["ban_hang"]
assert [x["so_hd"] for x in bh["thieu"]] == ["625"] and [x["so_hd"] for x in bh["thua"]] == ["700"] and not bh["tong_khop"], bh
print("PASS 2: thiếu / thừa thật vẫn chỉ đúng hóa đơn.")

bh = chay(BK, [("0301310125", "1", "C26TCK", 51913400, 4719400, datetime.datetime(2026, 1, 2))]
          + [("0312516424", "2", "C26TCK", 99000000, 9000000, datetime.datetime(2026, 1, 5))] + MISA[2:4])["ban_hang"]
gc = bh["lech"][0]["ghi_chu"]
assert [x["so_hd"] for x in bh["lech"]] == ["2"] and "chưa biết bên nào đúng" in gc and "CHƯA bấm" in gc and "Bảng kê đã đúng" not in gc, bh["lech"]
# 2 dòng Bảng kê cùng ký hiệu + số nhưng khác người mua: không dòng nào bị bỏ
bh = chay(BK + [dong(6, "1", "02/01/2026", "0999999999", 1000000, 80000)], MISA)["ban_hang"]
assert bh["tong_hd_nguon"] == 5 and [x["so_hd"] for x in bh["thieu"]] == ["1"], bh
print("PASS 2b: số nguồn lấy từ Bảng kê thì ghi chú không kết luận bên nào đúng; không bỏ sót dòng Bảng kê trùng số.")

kq = chay(None, MISA[:4])
assert kq["ban_hang"]["tong_hd_nguon"] == 0
dong_xuat = server._doi_chieu_xuat_rows(kq)
assert dong_xuat[0][:2] == ["Bán hàng", "CHƯA ĐỐI CHIẾU ĐƯỢC"] and "Bảng kê Đầu ra" in dong_xuat[0][-1], dong_xuat
js = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert "CHƯA ĐỐI CHIẾU ĐƯỢC" in js
print("PASS 3: không có dữ liệu nguồn thì nói rõ chưa đối chiếu được, không báo 'đã khớp'.\nALL DONE")
