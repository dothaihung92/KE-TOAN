import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
# CSDL MISA giả: bảng Account + GeneralLedger
COT = ["AccountID", "AccountNumber", "AccountName", "ParentID", "MISACodeID", "Grade", "IsParent", "Inactive", "SortOrder", "CreatedDate"]
def tk(i, so, cha, code, grade, la_cha, so_tt=0):
    return [i, so, "Các khoản đi vay", cha, code, grade, la_cha, False, so_tt, None]
class Cur:
    def __init__(s, rows, gl=()): s.rows, s.gl, s.ghi, s.kq = rows, list(gl), [], []
    def execute(s, sql, *p):
        p = p[0] if len(p) == 1 and isinstance(p[0], (list, tuple)) else p
        if sql.startswith("SELECT AccountNumber, AccountName"): s.kq = [(r[1], r[2]) for r in s.rows]
        elif sql.startswith("SELECT AccountNumber, RefDate"): s.kq = [(g[0], g[3], g[2], g[1]) for g in s.gl]
        elif "FROM GeneralLedger WHERE AccountNumber" in sql: s.kq = s.gl
        elif sql.startswith("SELECT [AccountID]"): s.kq = [list(r) for r in s.rows]
        elif sql.startswith(("INSERT", "UPDATE")): s.ghi.append((sql, list(p))); s.kq = []
        else: raise AssertionError(sql)
        return s
    def fetchall(s): return s.kq
class Conn:
    def __init__(s, c): s.c, s.da_commit = c, False
    def cursor(s): return s.c
    def commit(s): s.da_commit = True
    def rollback(s): pass
    def close(s): pass
server._misa_cot_bang_that = lambda cur, t: {c.lower(): (c, "nvarchar") for c in COT} if t == "Account" else {}
def chay(rows, gl=()):
    c = Cur(rows, gl); cn = Conn(c); server._misa_sql_connect = lambda *a, **k: cn; return c, cn
ROWS = [tk("P", "3411", None, "/1/", 1, True), tk("A", "3411-515446899", "P", "/1/2/", 2, False, 1), tk("B", "3411-LD2311400495", "P", "/1/9/", 2, False, 2)]
chay(ROWS, [("3411-515446899", 300000000, 40346028, datetime.datetime(2026, 3, 1))])
d = server._misa_khoan_vay(1, "x")["khoan_vay"]
assert [(x["so_tk"], x["du_no"], x["ngay_cuoi"]) for x in d] == [("3411-515446899", 259653972.0, "01/03/2026"), ("3411-LD2311400495", 0.0, "")], d
assert d[0]["but_toan"] == [["2026-03-01", 40346028.0, 300000000.0]], d
print("PASS 1: dư nợ = Có - Nợ; ẩn TK cha 3411 không còn số dư")
c, cn = chay(ROWS)
k = server._misa_tao_tk_vay(1, "x", "3411-546775949", "", preview=True)
assert k["chep_tu"] == "3411-LD2311400495" and k["ten"] == "Các khoản đi vay" and not c.ghi and not cn.da_commit, k
server._misa_tao_tk_vay(1, "x", "3411-546775949", "Vay ACB", preview=False)
assert cn.da_commit and len(c.ghi) == 1, c.ghi
moi = dict(zip(COT, c.ghi[0][1]))
assert moi["AccountNumber"] == "3411-546775949" and moi["ParentID"] == "P" and moi["MISACodeID"] == "/1/10/" and moi["Grade"] == 2, moi
assert moi["AccountID"] not in ("A", "B", "P") and moi["SortOrder"] == 3 and moi["AccountName"] == "Vay ACB" and moi["IsParent"] is False, moi
print("PASS 2: xem trước không ghi; tạo TK chép cấu hình TK anh em, mã cây kế tiếp")
c, cn = chay(ROWS)
assert server._misa_tao_tk_vay(1, "x", "3411-515446899", "", preview=False)["da_co"] and not c.ghi
for sai in ("1121-ACB", "3411", "3411-'; DROP", "3411-" + "9" * 30):
    try: server._misa_tao_tk_vay(1, "x", sai, "", preview=False); raise AssertionError(sai)
    except server.HTTPException: pass
chay([tk("P", "3411", None, "/1/", 1, False)])
try: server._misa_tao_tk_vay(1, "x", "3411-1", "", preview=False); raise AssertionError("phải chặn")
except server.HTTPException as e: assert "đầu tiên" in e.detail
print("PASS 3: đã có thì không ghi; mã sai bị chặn; chưa có TK con để chép thì báo tạo tay")
