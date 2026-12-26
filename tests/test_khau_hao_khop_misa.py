# Khấu hao phải KHỚP TỪNG ĐỒNG với MISA tự tính: dựng lại đúng sổ TSCĐ + bảng tính khấu hao 2023 người dùng gửi (9 tài sản).
# MISA: tháng đầu tính theo số ngày sử dụng; hao mòn đầu kỳ (lúc ghi tăng) được cộng vào hao mòn luỹ kế.
import os, sys, sqlite3, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

sqlite3.register_converter("timestamp", lambda b: datetime.datetime.fromisoformat(b.decode()))
sqlite3.register_adapter(datetime.datetime, lambda d: d.isoformat(" "))
db = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)


class Cur:                      # SQL Server -> SQLite
    def __init__(s): s.c = db.cursor()
    def execute(s, sql, *tham):
        p = tham[0] if len(tham) == 1 and isinstance(tham[0], (tuple, list)) else tham
        sql = sql.replace("ISNULL(", "IFNULL(")
        if "SELECT TOP 1 " in sql:
            sql = sql.replace("SELECT TOP 1 ", "SELECT ") + " LIMIT 1"
        s.c.execute(sql, tuple(p)); return s
    def fetchone(s): return s.c.fetchone()
    def fetchall(s): return s.c.fetchall()


class Conn:
    def cursor(s): return Cur()
    def commit(s): db.commit()
    def rollback(s): pass
    def close(s): pass


BANG = {
    "FixedAsset": "FixedAssetID TEXT, FixedAssetCode TEXT, FixedAssetName TEXT, OrgPrice INT, LifeTimeInMonth INT, MonthlyDepreciationAmount INT, "
                  "StartDepreciationDate timestamp, LifeTimeRemainingInMonth INT, AccumDepreciationAmount INT, RemainingAmount INT",
    "FADepreciation": "RefID TEXT, RefType INT, RefDate timestamp, PostedDate timestamp, RefNo TEXT, JournalMemo TEXT, Month INT, Year INT, TotalAmount INT, IsPostedFinance INT",
    "FADepreciationDetail": "RefDetailID TEXT, RefID TEXT, FixedAssetID TEXT, MonthlyDepreciationAmount INT",
    "FADepreciationDetailAllocation": "RefDetailID TEXT, RefID TEXT, FixedAssetID TEXT, AllocationObjectID TEXT, AllocationRate INT, CostAccount TEXT, AllocationAmount INT",
    "FADepreciationDetailPost": "RefDetailID TEXT, RefID TEXT, DebitAccount TEXT, CreditAccount TEXT, Amount INT",
    "FixedAssetLedger": "RefID TEXT, RefDetailID TEXT, FixedAssetID TEXT, RefType INT, RefNo TEXT, RefDate timestamp, AccumDepreciationAmount INT, "
                        "RemainingAmount INT, RefOrderInSubSystem INT",
}
for t, cot in BANG.items():
    db.execute("CREATE TABLE %s (%s)" % (t, cot))
server._misa_cot_bang_that = lambda cur, t: {r[1].lower(): (r[1], "money" if r[2] == "INT" else "nvarchar") for r in db.execute("PRAGMA table_info(%s)" % t)}
server._misa_sql_connect = lambda cid, database=None: Conn()
server._misa_mau_dong_that = lambda *a, **k: {}
server._misa_hoc_reftype = lambda *a: (251, 0)
server._misa_pu_reftype = lambda *a, **k: (253, "")
server._misa_branch_id = lambda cur: "B"
server._misa_ghi_so_cai_tu_bang_hach_toan = lambda *a, **k: 1

D = datetime.datetime
# mã, nguyên giá, số tháng, mức tháng, ngày bắt đầu, hao mòn luỹ kế trên sổ (đến hết 2023)
TS = [("GTTS00001", 422495789, 96, 4400998, D(2013, 9, 1), 123227940), ("GTTS00002", 100000000, 120, 833333, D(2020, 10, 7), 29999988),
      ("GTTS00003", 200000000, 120, 1666667, D(2020, 10, 7), 60000012), ("GTTS00004", 1392509091, 120, 11604242, D(2020, 1, 31), 417752712),
      ("GTTS00005", 380438637, 120, 3170322, D(2019, 8, 31), 114131592), ("GTTS00006", 413636364, 120, 3446970, D(2016, 6, 25), 124090920),
      ("GTTS00013", 563636364, 60, 9393939, D(2023, 3, 16), 89393936), ("GTTS00014", 145500000, 60, 2425000, D(2023, 9, 23), 7921667),
      ("TSCD012", 472222222, 60, 7870370, D(2025, 2, 16), 0)]
MISA_2023 = [25122532, 25122532, 29971017, 34516471, 34516471, 34516471, 34516471, 34516471, 35163138, 36941471, 36941471, 36941471]
dau_ky = {}
for i, (ma, ng, sk, muc, bd, luy_ke) in enumerate(TS):
    trong_2023 = 0 if bd.year > 2023 else luy_ke if bd.year == 2023 else muc * 12
    dau_ky[ma] = 0 if bd.year >= 2023 else luy_ke - trong_2023
    db.execute("INSERT INTO FixedAsset VALUES (?,?,?,?,?,?,?,?,?,?)", (ma, ma, ma, ng, sk, muc, bd, sk, dau_ky[ma], ng - dau_ky[ma]))
    db.execute("INSERT INTO FixedAssetLedger VALUES (?,?,?,?,?,?,?,?,?)", ("gt" + ma, "d", ma, 250, "GT", bd, dau_ky[ma], ng - dau_ky[ma], i))

kq = server._misa_khau_hao_tscd(1, "X", preview=True, tu_thang="2023-01", so_thang=12)
tong = [sum(x["so_tien"] for x in kq["danh_sach"] if x["thang"] == "%02d/2023" % m) for m in range(1, 13)]
assert tong == MISA_2023, [(m + 1, a, b) for m, (a, b) in enumerate(zip(tong, MISA_2023)) if a != b]
assert not db.execute("SELECT COUNT(*) FROM FADepreciation").fetchone()[0]
print("PASS 1: 12 tháng 2023 khớp từng đồng với bảng tính khấu hao của MISA.")

server._misa_khau_hao_tscd(1, "X", preview=False, tu_thang="2023-01", so_thang=12)
luy_ke = dict(db.execute("SELECT FixedAssetCode, AccumDepreciationAmount FROM FixedAsset"))
for ma, ng, sk, muc, bd, so in TS[:-1]:
    assert abs(luy_ke[ma] - so) <= 20, (ma, luy_ke[ma], so)          # MISA làm tròn lẻ vài đồng ở hao mòn đầu kỳ
print("PASS 2: hao mòn luỹ kế gồm cả hao mòn đầu kỳ, khớp sổ TSCĐ.")

# sổ đã có dòng khấu hao thật: loại dòng sổ mới phải giống loại đó, không lấy loại 'Ghi tăng'
assert {r[0] for r in db.execute("SELECT DISTINCT RefType FROM FixedAssetLedger WHERE RefNo<>'GT'")} == {253}
db.execute("UPDATE FixedAssetLedger SET RefType=254 WHERE RefNo<>'GT'")
server._misa_khau_hao_tscd(1, "X", preview=False, tu_thang="2025-02", so_thang=1)
r = db.execute("SELECT l.RefType, l.AccumDepreciationAmount FROM FixedAssetLedger l WHERE FixedAssetID='TSCD012' AND RefNo<>'GT'").fetchall()
assert r == [(254, 3654100)], r                                        # 16/02/2025: 13/28 tháng
print("PASS 3: tài sản ghi tăng 16/02/2025 tính 13/28 tháng; dòng sổ dùng đúng loại chứng từ khấu hao.")

# Phân bổ CCDC tính cùng quy tắc: tháng đầu theo ngày; phần đã phân bổ lúc ghi tăng (ngoài chứng từ PBCC) được trừ trước
for t, cot in {
    "SUIncrement": "SupplyID TEXT, SupplyCode TEXT, SupplyName TEXT, Amount INT, AllocationTime INT, TermlyAllocationAmount INT, RefDate timestamp, "
                   "RemainingAllocationTime INT, AllocatedAmount INT, RemaingAmount INT",
    "SUAllocation": "RefID TEXT, RefType INT, RefDate timestamp, PostedDate timestamp, RefNo TEXT, Month INT, Year INT, TotalAmount INT, IsPostedFinance INT",
    "SUAllocationDetailExpense": "RefDetailID TEXT, RefID TEXT, SupplyID TEXT, AllocationAmount INT",
    "SUAllocationDetailTable": "RefDetailID TEXT, RefID TEXT, SupplyID TEXT, AllocationObjectID TEXT, AllocationRate INT, CostAccount TEXT, AllocationAmount INT",
    "SUAllocationDetailPost": "RefDetailID TEXT, RefID TEXT, DebitAccount TEXT, CreditAccount TEXT, Amount INT",
    "SupplyLedger": "RefID TEXT, RefDetailID TEXT, SupplyID TEXT, RefType INT, BranchID TEXT, OrganizationUnitID TEXT, AllocationAmount INT, RefOrderInSubSystem INT",
}.items():
    db.execute("CREATE TABLE %s (%s)" % (t, cot))
for su, tien, ky, bd, da_pb in (("moi", 3000000, 12, D(2025, 2, 16), 0), ("cu", 1200000, 12, D(2024, 1, 1), 1000000)):
    db.execute("INSERT INTO SUIncrement VALUES (?,?,?,?,?,?,?,?,?,?)", (su, su, su, tien, ky, tien // ky, bd, ky, da_pb, tien - da_pb))
    db.execute("INSERT INTO SupplyLedger VALUES (?,?,?,?,?,?,?,?)", ("gt" + su, "d", su, 450, "B", None, da_pb, 1))
kq = server._misa_phan_bo_ccdc(1, "X", preview=False, tu_thang="2025-02", so_thang=24)
t = lambda ma: [x["so_tien"] for x in kq["danh_sach"] if x["ma"] == ma]
assert t("moi") == [116071] + [250000] * 11 + [250000 - 116071], t("moi")          # 16/02/2025: 13/28 x 250.000
assert t("cu") == [100000, 100000], t("cu")                                                     # còn 200.000 sau phần đã phân bổ đầu kỳ
assert db.execute("SELECT AllocatedAmount, RemaingAmount FROM SUIncrement WHERE SupplyID='cu'").fetchone() == (1200000, 0)
print("PASS 4: phân bổ CCDC tháng đầu theo ngày, kỳ cuối lấy phần còn lại, không phân bổ quá giá trị.\nALL DONE")
