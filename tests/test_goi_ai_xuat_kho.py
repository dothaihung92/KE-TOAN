"""Gói Excel xuất kho cho AI: xuất -> 'AI' chạy đúng đoạn Python nằm trong file -> phần mềm nhập, kiểm tra, áp dụng."""
import asyncio, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import openpyxl, server, goi_ai_xuat_kho as g

tmp = tempfile.mkdtemp()
server.DATA_DIR = tmp; server.DOWNLOAD_DIR = tmp; server.DB_PATH = os.path.join(tmp, "t.db"); server.init_db()
server._get_desktop_dir = lambda: None
cn = server.db(); cn.execute("INSERT INTO companies (ten, mst) VALUES ('CTY AFLEX','0316267842')"); cn.commit(); cn.close()
kho = {}
server._doc_du_lieu_cty = lambda c: __import__("copy").deepcopy(kho)
def ghi(c, d): kho.clear(); kho.update(__import__("copy").deepcopy(d))
server._ghi_du_lieu_cty = ghi

assert g.ten_goc("Khăn giấy ướt Jilgyungyi - shopee JILGYUNGYI -251230PTUG0EHM") == "Khăn giấy ướt Jilgyungyi"
assert g.ten_goc("Bọt vệ sinh Gold Foam - shopee mall aflexmall_official-2601020QNY21C2") == "Bọt vệ sinh Gold Foam"
assert g.ten_goc("Chậu nhựa D34xH30 - Matte White") == "Chậu nhựa D34xH30 - Matte White" and g.ten_goc("Áo thun -123456789012") == "Áo thun"
assert g._so("1/4") == .25 and g._so("1.234,5") == 1234.5 and g._so("1,234") == 1234 and g._chu(3990.0) == "3990"

T = lambda ma, ten, dvt, ton, gia: {"ma": ma, "ten": ten, "dvt": dvt, "ton": ton, "gia": gia, "gia_tri": ton * gia, "ton_kho_min": ton, "dau_ky": 0, "kho": "HH"}
kho["xk_ton"] = [T("GEL01", "Evening Rub Gel 50ml", "Chai", 5, 100), T("GEL02", "Evening Rub Gel 50ml (lô 2)", "Chai", 4, 110), T("3990", "Feminine Tissue (hộp 10 gói)", "Hộp", 3, 500),
                 T("MIST", "Feminine Mist 80ml", "Chai", 2, 200), T("CU", "Hàng đã gắn", "Cái", 3, 10)]
kho["xk_ton_info"] = server._xk_ton_info("MISA", "2026-01-01", "2026-01-31")
R = lambda hd, ngay, ten, dvt, sl, gia, **k: dict({"sohd": hd, "ngay": ngay, "ten_sp": ten, "dvt": dvt, "sl": sl, "dgia": gia, "tt": sl * gia, "ma": "", "ten_xk": "", "dvt_xk": "", "gia_xk": "", "sl_kho": ""}, **k)
GEL, KHAN, XIT = "Gel dưỡng ẩm ban đêm Evening Rub Gel - shopee JIL -%s", "Khăn giấy ướt Feminine Tissue - shopee mall aflex -%s", "Xịt khoáng Feminine Mist - shopee x -%s"
kho["xk_giathanh"] = [
    R("9", "07/01/2026", GEL % "260101AAAAAA", "chai", 3, 333),            # ngày SAU -> trừ tồn sau dòng dưới
    R("1", "05/01/2026", GEL % "251230PTUG0EHM", "chai", 7, 333),          # 5 của GEL01 + 2 của GEL02
    R("2", "05/01/2026", KHAN % "251230PTUG0EHM", "gói", 9, 60),           # hộp 10 gói -> 0,9 hộp
    R("2", "05/01/2026", KHAN % "251230PTUG0EHM", "gói", 1, 0),            # hàng tặng vẫn xuất
    R("3", "06/01/2026", "Combo Gel + Xịt - shopee x -260101BBBBBB", "bộ", 1, 900),
    R("4", "06/01/2026", XIT % "260101CCCCCC", "chai", 3, 327),            # còn 1 sau combo -> thiếu 2
    R("5", "06/01/2026", "Phí vận chuyển", "lần", 1, 30000),
    R("6", "06/01/2026", "Hàng đã gắn tay", "cái", 2, 50, ma="CU", ten_xk="Hàng đã gắn", dvt_xk="Cái", gia_xk=10, sl_kho=2),
    R("7", "06/01/2026", "Hàng trả lại", "cái", -1, 50)]                    # dòng âm: màn Xuất Kho không xử lý

resp = server.xk_goi_ai(1); goi = resp.path
assert resp.headers["X-So-Dong"] == "8" and resp.headers["X-Can-Gan"] == "7" and resp.headers["X-Mat-Hang"] == "5"
wb = openpyxl.load_workbook(goi)
assert wb.sheetnames[0] == "PROMPT" and {"TON_KHO", "MAT_HANG_BAN", "CT_BAN_RA", "ANH_XA", "MA_PYTHON"} <= set(wb.sheetnames)
prompt = "\n".join(str(r[0].value or "") for r in wb["PROMPT"].iter_rows())
assert "BẮT BUỘC, không được dừng ở bảng ANH_XA" in prompt and "SL kho" in prompt
assert "tồn đến hết ngày 31/01/2026" in wb["HUONG_DAN"]["A2"].value and "GEL01" in str(wb["MAT_HANG_BAN"]["G2"].value or "") + str([r[6].value for r in wb["MAT_HANG_BAN"].iter_rows()])
assert not any(c.data_type == "f" for ws in wb for r in ws.iter_rows() for c in r)
print("PASS 1: gói có PROMPT, tồn kho kèm thời điểm lấy, mặt hàng gộp, dòng bán, mã Python.")

# "AI": chạy đúng các câu lệnh ghi trong PROMPT ở một tiến trình Python riêng (không có mã nguồn phần mềm)
G, K, X, C = (g.ten_goc(kho["xk_giathanh"][i]["ten_sp"]) for i in (0, 2, 5, 4))
ANH_XA = [(G, 1, 2, "GEL02", 1, "CAO", ""), (G, 1, 1, "GEL01", 1, "CAO", "cùng tên"), (K, 1, 1, "3990", "1/10", "TRUNG_BINH", "hộp 10 gói"), (X, 1, 1, "mist", 1, "CAO", ""),
          (C, 1, 1, "GEL02", 1, "CAO", ""), (C, 2, 1, "MIST", 1, "CAO", "")]
i = prompt.index("import openpyxl"); lenh = prompt[i:prompt.index("ANH_XA = [", i)]
ra = os.path.join(tempfile.mkdtemp(), "KET_QUA_XUAT_KHO.xlsx")
def ai(anh_xa, ra):
    ma = f"FILE={goi!r}\n{lenh}\nprint(chay(FILE, {anh_xa!r}, [('KHONG_PHAI_HANG','Phí vận chuyển',1,'dịch vụ')], {ra!r}))"
    p = subprocess.run([sys.executable, "-I", "-c", ma], capture_output=True, text=True, cwd=os.path.dirname(ra)); assert p.returncode == 0, p.stderr; return p.stdout
out = ai(ANH_XA, ra)
assert "CHƯA XUẤT ĐƯỢC: Phí vận chuyển" in out and "thiếu tồn" in out, out
w = openpyxl.load_workbook(ra); tc = {r[0]: r[5] for r in w["TON_CUOI"].iter_rows(min_row=2, values_only=True)}
assert tc == {"GEL01": 0, "GEL02": 0, "3990": 2, "MIST": 0, "CU": 1}, tc
print("PASS 2: AI chạy đoạn mã trong file ra sheet Giá thành + TON_CUOI, tách dòng, combo, quy đổi, không âm kho.")

class Rq:
    def __init__(s, p): s.p = p
    async def form(s):
        class F:
            async def read(f): return open(s.p, "rb").read()
        return {"file": F()}
nhap = lambda p: asyncio.run(server.xk_nhap_ket_qua_ai(1, Rq(p)))
def loi(f, chu):
    try: f()
    except server.HTTPException as e: assert e.status_code == 400 and chu in e.detail, e.detail
    else: raise AssertionError(chu)
truoc = server._doc_du_lieu_cty(1); d = nhap(ra)
assert kho == truoc and d["so_loi"] == 0 and {t["ma"]: t["ton_cuoi"] for t in d["ton_cuoi"]} == tc, d["loi"]
assert {c["ten"] for c in d["chua_gan"]} == {"Phí vận chuyển", X, G} or {c["ten"] for c in d["chua_gan"]} == {"Phí vận chuyển", X}, d["chua_gan"]
assert {c["ten"]: c["ly_do"] for c in d["chua_gan"]}[X] == "hết tồn" and {c["ten"]: c["ly_do"] for c in d["chua_gan"]}["Phí vận chuyển"] == "chưa có mã"
assert d["can_xem"][0]["ma"] == "3990" and any("dịch vụ" in x for x in d["ra_soat"][0])
loi(lambda: server.xk_ap_dung_ket_qua_ai(1, {"ma": "sai"}), "không còn")
server.xk_ap_dung_ket_qua_ai(1, {"ma": d["ma"]}); r = kho["xk_giathanh"]
goc = [x for x in truoc["xk_giathanh"] if x["sl"] > 0]
for ten in {x["ten_sp"] for x in goc}:                                   # số lượng bán + doanh thu từng mặt hàng không đổi 1 đồng
    assert round(sum(x["sl"] for x in r if x["ten_sp"] == ten), 6) == sum(x["sl"] for x in goc if x["ten_sp"] == ten) and sum(x["tt"] for x in r if x["ten_sp"] == ten) == sum(x["tt"] for x in goc if x["ten_sp"] == ten), ten
g1 = [(x["ma"], x["sl"]) for x in r if x["sohd"] == "1"]; assert g1 == [("GEL01", 5), ("GEL02", 2)], g1
assert [(x["ma"], x["sl_kho"], x["gia_xk"]) for x in r if x["sohd"] == "2"] == [("3990", .9, 500), ("3990", .1, 500)] and [x["ma"] for x in r if x["sohd"] == "6"] == ["CU"]
assert not server._xk_kiem_tra_vuot_ton(kho["xk_ton"], r)
xk, _ = server._gen_xuat_kho_rows(r, kho["xk_ton"]); assert len(xk) == sum(1 for x in r if x["ma"])
print("PASS 3: nhập kết quả — xem trước không ghi gì; áp dụng xong số bán/doanh thu giữ nguyên, xuất được phiếu xuất kho.")

assert set(kho["xk_ai_anh_xa"]) == {G, K, X, C}
kho["xk_giathanh"] = goc; goi = server.xk_goi_ai(1).path
assert len(list(openpyxl.load_workbook(goi)["ANH_XA_CU"].iter_rows(min_row=2))) == 6
print("PASS 4: lần xuất sau có sẵn bảng ánh xạ đã dùng (ANH_XA_CU).")

# AI làm sai: đổi số bán, bịa mã, xuất vượt tồn, bỏ sót dòng -> loại đúng dòng đó, không bao giờ âm kho
ai(ANH_XA, ra); w = openpyxl.load_workbook(ra); ws = w["Giá thành"]; cot = {c.value: c.column for c in ws[1]}
for i in range(ws.max_row, 1, -1):
    hd = str(ws.cell(i, cot["Số HĐ"]).value)
    if hd == "4" and ws.cell(i, cot["Mã hàng kho"]).value: ws.cell(i, cot["SL kho"]).value = 50
    if hd == "1" and ws.cell(i, cot["Mã hàng kho"]).value == "GEL01": ws.cell(i, cot["Số lượng"]).value = 6
    if hd == "9": ws.cell(i, cot["Mã hàng kho"]).value = "BIA"
    if hd == "5": ws.delete_rows(i)
w.save(ra); d = nhap(ra); ly = " | ".join(x["ly_do"] for x in d["loi"])
assert all(k in ly for k in ("vượt tồn", "số lượng bán bị đổi", "mã BIA không có", "bỏ sót")) and min(t["ton_cuoi"] for t in d["ton_cuoi"]) >= 0, ly
print("PASS 5: AI làm sai dòng nào thì để trống mã dòng đó và báo lý do, không âm kho.")

# AI không chạy được Python: chỉ trả bảng ANH_XA -> phần mềm tự trừ tồn, ra đúng kết quả như trên
w = openpyxl.Workbook(); w.active.title = "ANH_XA"; w.active.append(g.COT_ANH_XA); [w.active.append(list(a)) for a in ANH_XA]; p2 = ra + "2.xlsx"; w.save(p2)
d2 = nhap(p2); assert d2["nguon"] == "ANH_XA" and {t["ma"]: t["ton_cuoi"] for t in d2["ton_cuoi"]} == tc
kho["xk_giathanh"] = goc[::-1]; loi(lambda: server.xk_ap_dung_ket_qua_ai(1, {"ma": d2["ma"]}), "vừa thay đổi")
ai(ANH_XA, ra); loi(lambda: nhap(ra), "không khớp dữ liệu Xuất Kho"); loi(lambda: nhap(goi), "Không thấy sheet")
class Rq2:
    async def form(s):
        class F:
            filename = "x.xlsx"
            async def read(f): return open(ra, "rb").read()
        class Fm(dict):
            def getlist(s, k): return [F()]
        return Fm()
loi(lambda: asyncio.run(server.xk_import_giathanh(1, Rq2())), "Nhập kết quả AI")
print("PASS 6: chỉ có ANH_XA vẫn nhận được; dữ liệu đã đổi/chọn nhầm file/nhầm nút thì chặn và nói rõ.")

# đổi mã dòng người dùng ĐÃ gắn: chỉ khi file ghi rõ trong SUA_DONG_KHOA
kho["xk_giathanh"] = goc; goi = server.xk_goi_ai(1).path
stt = next(r[0] for r in openpyxl.load_workbook(goi)["CT_BAN_RA"].iter_rows(min_row=2, values_only=True) if r[1] == "6")
def ai_sua(moi, sl):
    ma = f"FILE={goi!r}\n{lenh}\nprint(chay(FILE, {ANH_XA!r}, [], {ra!r}, sua_khoa=[({stt}, {moi!r}, {sl}, 'sai đơn vị')]))"
    p = subprocess.run([sys.executable, "-I", "-c", ma], capture_output=True, text=True, cwd=os.path.dirname(ra)); assert p.returncode == 0, p.stderr
ai_sua("3990", 1); d = nhap(ra); s6 = lambda: [(x["ma"], x["sl_kho"], x["gia_xk"], x["ten_xk"], x["tt"]) for x in kho["xk_giathanh"] if x["sohd"] == "6"]
assert not d["loi"] and [(x["cu"], x["moi"]) for x in d["sua_khoa"]] == [("CU", "3990")], (d["loi"], d["sua_khoa"])
tc6 = {t["ma"]: t["ton_cuoi"] for t in d["ton_cuoi"]}; assert tc6["CU"] == 3 and tc6["3990"] == 1, tc6
assert {r[0]: r[5] for r in openpyxl.load_workbook(ra)["TON_CUOI"].iter_rows(min_row=2, values_only=True)} == tc6
assert s6()[0][0] == "CU"; server.xk_ap_dung_ket_qua_ai(1, {"ma": d["ma"]}); assert s6() == [("3990", 1, 500, "Feminine Tissue (hộp 10 gói)", 100)], s6()
def hong(sua):                                                          # sửa file cho sai -> giữ nguyên mã cũ + báo
    kho["xk_giathanh"] = goc; w = openpyxl.load_workbook(ra); sua(w["SUA_DONG_KHOA"]); w.save(ra + "3.xlsx"); d = nhap(ra + "3.xlsx")
    assert not d["sua_khoa"] and "giữ nguyên" in d["loi"][0]["ly_do"] and [x["ma"] for x in server._XK_AI_CHO[1]["rows"] if x["sohd"] == "6"] == ["CU"], d["loi"]; return d["loi"][0]["ly_do"]
def o(c, v): return lambda ws: ws.__setitem__(c, v)
assert "không có trong tồn kho" in hong(o("D2", "BIA")) and "vượt tồn" in hong(o("E2", 99)) and "không còn như" in hong(o("C2", "KHAC")) and "không còn như" in hong(o("B2", "tên khác"))
ai(ANH_XA, ra); w = openpyxl.load_workbook(ra); ws = w["Giá thành"]                       # chỉ sửa sheet Giá thành, không có SUA_DONG_KHOA -> dòng đã gắn không đổi
for i in range(2, ws.max_row + 1):
    if str(ws.cell(i, 2).value) == "6": ws.cell(i, 9).value = "3990"
w.save(ra); d = nhap(ra); assert not d["sua_khoa"] and [x["ma"] for x in server._XK_AI_CHO[1]["rows"] if x["sohd"] == "6"] == ["CU"]
print("PASS 6b: đổi mã dòng đã gắn chỉ khi ghi rõ trong SUA_DONG_KHOA; sai/vượt tồn thì giữ mã cũ và báo.")

# bảng Xuất Kho đang TRỐNG (hoặc chưa gắn mã nào) mà vẫn nhập được: dựng lại từ file, số bán đối chiếu với Nhập Liệu
ai(ANH_XA, ra)
hdr = ["Số HĐ", "Ngày", "Tên hàng hóa/dịch vụ", "ĐVT", "Số lượng", "Đơn giá", "Thành tiền"]
nl = [[x["sohd"], x["ngay"], x["ten_sp"], x["dvt"], x["sl"], x["dgia"], x["tt"]] for x in goc]
server.nhap_lieu_get = lambda cid, loai="in": {"header": hdr, "rows": nl}
tong = lambda r: (sum(x["sl"] for x in r), sum(x["tt"] for x in r))
def thu(bang, them=0):
    kho["xk_giathanh"] = bang; d = nhap(ra); assert d["dung_lai"] == {"them": them} and not d["loi"], (d.get("dung_lai"), d["loi"])
    assert {t["ma"]: t["ton_cuoi"] for t in d["ton_cuoi"]} == tc
    server.xk_ap_dung_ket_qua_ai(1, {"ma": d["ma"]}); r = kho["xk_giathanh"]
    assert [(x["ma"], x["sl_kho"]) for x in r if x["sohd"] == "6"] == [("CU", 2)] and [(x["ma"], x["sl"]) for x in r if x["sohd"] == "1"] == [("GEL01", 5), ("GEL02", 2)]
    return r
assert tong(thu([])) == tong(goc)
thu([dict(x, ma="", ten_xk="", sl_kho="") for x in goc[::-1]])                      # bảng vừa nạp lại, chưa gắn mã, khác thứ tự
nl.append(["99", "08/01/2026", "Hàng mới", "cái", 1, 5, 5]); r = thu([], 1); assert [x["ma"] for x in r if x["sohd"] == "99"] == [""]; nl.pop()
nl[0][4] += 1; kho["xk_giathanh"] = []; loi(lambda: nhap(ra), "khác với lúc xuất file"); nl[0][4] -= 1
kho["xk_giathanh"] = []; nl2, nl[:] = nl[:], []; loi(lambda: nhap(ra), "Chưa có dữ liệu bán ra"); nl[:] = nl2
z = goc + [R("10", "09/01/2026", "Hàng số lượng 0", "cái", 0, 0, ma="CU", sl_kho=0)]        # dòng 0 cái đã gắn mã: dựng lại không được báo sai
kho["xk_giathanh"] = z; goi = server.xk_goi_ai(1).path; ai(ANH_XA, ra); nl.append(["10", "09/01/2026", "Hàng số lượng 0", "cái", 0, 0, 0])
kho["xk_giathanh"] = []; d = nhap(ra); assert not d["loi"] and [x["ma"] for x in server._XK_AI_CHO[1]["rows"] if x["sohd"] == "10"] == ["CU"], d["loi"]; nl.pop()
kho["xk_giathanh"] = goc
js = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"), encoding="utf-8").read()
assert js.count("xkDaNap!==current)return;") == 2, "tự động lưu phải chờ tải bảng thành công, kẻo ghi bảng rỗng đè dữ liệu"
print("PASS 6c: bảng trống / chưa gắn mã vẫn nhập được; số bán lệch với Nhập Liệu thì từ chối.")

for r in kho["xk_giathanh"]: r["ma"] = "CU"
loi(lambda: server.xk_goi_ai(1), "Gỡ mã hàng"); kho["xk_ton"] = []; loi(lambda: server.xk_goi_ai(1), "Cập nhật tồn kho")
goc_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert '"goi_ai_xuat_kho.py"' in open(os.path.join(goc_repo, "update.py"), encoding="utf-8").read()
print("PASS 7: thiếu tồn kho / đã gắn hết mã -> báo rõ cách làm; file mới có trong danh sách cập nhật.\nALL DONE")
