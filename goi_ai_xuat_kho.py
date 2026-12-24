"""Gói dữ liệu XUẤT KHO cho AI (Claude/ChatGPT/Gemini...) — màn "Nhập Liệu > Xuất Kho".

Xuất 1 file Excel: PROMPT (hướng dẫn đầy đủ, AI tự đọc và làm), tồn kho (đúng số liệu lần "Cập nhật tồn kho" gần nhất), danh sách mặt hàng bán,
toàn bộ dòng bán ra, và MA_PYTHON (mã trừ tồn dựng sẵn). AI chỉ cần nhận ra mặt hàng bán ứng với mã kho nào (bảng ANH_XA) rồi chạy mã đó -> file kết
quả có sheet 'Giá thành' + TON_CUOI. doc_ket_qua() đọc lại và TỰ KIỂM: số bán không đổi, mã có thật, không vượt tồn. AI không chạy được Python thì
chỉ cần trả bảng ANH_XA, phần mềm tự trừ tồn bằng CÙNG hàm phan_bo().
Hàm thuần: không đụng CSDL/mạng — dữ liệu do server.py chuẩn bị."""
import inspect
import math
import re

COT_TON = ["MA_HANG", "TEN_HANG", "DVT", "TON", "DON_GIA", "GIA_TRI", "TON_DAU_KY", "KHO"]
COT_BAN = ["MA_DONG", "SO_HD", "NGAY", "TEN_SAN_PHAM", "TEN_GOC", "DVT", "SO_LUONG", "DON_GIA", "THANH_TIEN", "KHOA", "MA_DA_GAN", "SL_KHO_DA_GAN"]
COT_MAT_HANG = ["TEN_GOC", "DVT", "SO_DONG", "TONG_SO_LUONG", "TONG_TIEN", "DON_GIA_TB", "GOI_Y_MA (phần mềm đoán, có thể sai)"]
COT_ANH_XA = ["TEN_GOC", "THANH_PHAN", "UU_TIEN", "MA_HANG", "HE_SO", "DO_CHAC_CHAN", "LY_DO"]
COT_KQ = ["MA_DONG", "Số HĐ", "Ngày", "Tên Sản Phẩm", "ĐVT", "Số lượng", "Đơn giá", "Thành tiền", "Mã hàng kho", "Tên hàng xuất kho", "ĐVT kho",
          "SL kho", "Đơn Giá kho", "Thành Tiền kho", "GHI_CHU"]
COT_TON_CUOI = ["MA_HANG", "TEN_HANG", "DVT", "TON_TRUOC", "DA_XUAT", "TON_CUOI", "DON_GIA", "GIA_TRI_TON_CUOI"]
COT_SUA_KHOA = ["MA_DONG", "TEN_SAN_PHAM", "MA_CU", "MA_MOI", "SL_KHO", "LY_DO"]      # chỉ có khi người dùng yêu cầu đổi mã dòng đã gắn
COT_RA_SOAT = ["LOAI", "TEN_GOC / MA_HANG", "SO_LUONG", "NOI_DUNG"]
CAU_LENH = "Đọc sheet PROMPT trong file này và làm theo đúng hướng dẫn, trả về file Excel kết quả."

PROMPT = [
    "BẠN LÀ KẾ TOÁN KHO VIỆT NAM RẤT CẨN THẬN. HÃY ĐỌC TOÀN BỘ FILE EXCEL NÀY, LÀM THEO HƯỚNG DẪN DƯỚI ĐÂY VÀ TRẢ VỀ FILE EXCEL KẾT QUẢ. KHÔNG HỎI LẠI.",
    "",
    "1. MỤC TIÊU",
    "Công ty đã bán hàng (sheet CT_BAN_RA) nhưng tên trên hoá đơn khác tên trong kho. Hãy xác định mỗi mặt hàng bán ứng với MÃ HÀNG KHO nào (sheet TON_KHO), xuất kho theo thứ tự ngày và tính TỒN KHO CUỐI sau khi xuất hết các dòng bán.",
    "Sheet TON_KHO là số tồn TRƯỚC khi xuất các dòng bán trong file này. Chỉ dùng số trong file, không tự thêm hàng nhập.",
    "",
    "2. CÁC SHEET",
    "- TON_KHO: mã hàng kho, tên, ĐVT, TON (số lượng được phép xuất tối đa), đơn giá vốn.",
    "- MAT_HANG_BAN: danh sách mặt hàng bán KHÔNG TRÙNG, đã bỏ tên shop và mã đơn sàn. Đây là danh sách bạn cần gắn mã. Cột GOI_Y_MA do phần mềm đoán theo chữ, có thể sai.",
    "- CT_BAN_RA: từng dòng bán. MA_DONG là số thứ tự, TEN_GOC nối với MAT_HANG_BAN. KHOA = X là dòng người dùng ĐÃ gắn mã: giữ nguyên, không sửa.",
    "- ANH_XA_CU: các mặt hàng đã gắn mã ở lần trước (nếu có). Ưu tiên dùng lại cho nhất quán, trừ khi thấy rõ là sai hoặc mã không còn trong TON_KHO.",
    "- MA_PYTHON: mã Python dựng sẵn để trừ tồn, tách dòng và ghi file kết quả. KHÔNG tự viết lại phần này.",
    "- ANH_XA: mẫu cột của bảng bạn phải lập.",
    "",
    "3. BƯỚC 1 — LẬP BẢNG ANH_XA (phần quan trọng nhất, bạn tự suy luận bằng hiểu biết về sản phẩm)",
    "Với TỪNG dòng trong MAT_HANG_BAN, tìm mã trong TON_KHO là ĐÚNG sản phẩm đó. Các cột:",
    "- TEN_GOC: chép y nguyên từ MAT_HANG_BAN.   MA_HANG: chép y nguyên từ TON_KHO.",
    "- HE_SO: số lượng KHO cho 1 đơn vị BÁN. Bán 1 chai, kho tính chai: 1. Bán 1 thùng 24 chai, kho tính chai: 24. Bán 1 gói lẻ, kho tính hộp 30 gói: 1/30. Phải đọc kỹ ĐVT và quy cách trong tên ở cả hai bên.",
    "- UU_TIEN: 1, 2, 3... khi CÙNG một sản phẩm có nhiều mã trong kho (khác lô, mã trùng). Hết mã ưu tiên 1 thì tự lấy mã ưu tiên 2.",
    "- THANH_PHAN: bình thường là 1. Bán COMBO/BỘ gồm nhiều sản phẩm khác nhau: mỗi sản phẩm bên trong là một THANH_PHAN riêng (1, 2, 3...), tất cả đều phải xuất kho.",
    "- DO_CHAC_CHAN: CAO | TRUNG_BINH.   LY_DO: vì sao chọn mã này (ngắn gọn).",
    "Quy tắc:",
    "a) So khớp theo BẢN CHẤT sản phẩm: thương hiệu, dòng sản phẩm, công dụng, dung tích/kích thước, màu, mùi. Tên bán thường là tiếng Việt có thêm quảng cáo, tên kho có thể là tiếng Anh hoặc viết tắt.",
    "b) KHÔNG gắn sang hàng khác dung tích, màu, mùi hoặc khác sản phẩm chỉ vì tên na ná hoặc vì mã đúng đã hết tồn. Hàng thiếu tồn thì để thiếu.",
    "c) Hàng tặng, đơn giá 0 vẫn phải xuất kho bình thường.",
    "d) Dịch vụ, phí vận chuyển, chiết khấu: không gắn mã, ghi vào RA_SOAT với LOAI = KHONG_PHAI_HANG.",
    "e) Không tìm được mã đúng, hoặc phân vân giữa nhiều mã khác hẳn nhau: KHÔNG đoán. Bỏ trống mặt hàng đó và ghi vào RA_SOAT với LOAI = KHONG_CO_MA, nêu các mã nghi ngờ.",
    "f) Đơn giá vốn cao hơn giá bán nhiều lần thường là dấu hiệu gắn nhầm hoặc sai HE_SO: kiểm tra lại (trừ hàng tặng).",
    "",
    "4. BƯỚC 2 — TRỪ KHO, RA SỐ LƯỢNG XUẤT (BẮT BUỘC, không được dừng ở bảng ANH_XA)",
    "Kết quả phải là file có số lượng xuất kho của TỪNG dòng bán (cột SL kho) và tồn kho cuối, để người dùng nhập thẳng vào phần mềm.",
    "Chạy trong Python (thay FILE bằng đường dẫn file này):",
    "import openpyxl",
    "wb = openpyxl.load_workbook(FILE)",
    "exec(\"\\n\".join(str(r[0].value or \"\") for r in wb[\"MA_PYTHON\"].iter_rows()))",
    "ANH_XA = [(\"TEN_GOC\", 1, 1, \"MA_HANG\", 1, \"CAO\", \"lý do\"), ...]      # thứ tự cột như sheet ANH_XA",
    "RA_SOAT = [(\"KHONG_CO_MA\", \"TEN_GOC\", 12, \"nội dung\"), ...]",
    "print(chay(FILE, ANH_XA, RA_SOAT, \"KET_QUA_XUAT_KHO.xlsx\"))",
    "Hàm chay() tự trừ tồn theo ngày, tự tách dòng khi một mã không đủ, không bao giờ xuất âm kho, rồi ghi các sheet: Giá thành, TON_CUOI, ANH_XA, RA_SOAT.",
    "Đọc kết quả in ra: còn dòng nào chưa có mã do bạn sót mặt hàng, hoặc mã nào gõ sai thì sửa ANH_XA rồi chạy lại.",
    "KHÔNG sửa tay sheet Giá thành: không đổi MA_DONG, tên, số lượng bán, thành tiền. Phần mềm sẽ kiểm tra lại từng dòng khi nhập.",
    "",
    "CHỈ KHI NGƯỜI DÙNG YÊU CẦU RÕ RÀNG đổi mã các dòng đã gắn (KHOA = X): thêm tham số cuối, chay(..., sua_khoa=[(MA_DONG, \"MA_MOI\", SL_KHO, \"lý do\"), ...]). Nếu bạn tự thấy dòng đã gắn bị sai thì KHÔNG đổi, chỉ ghi vào RA_SOAT.",
    "",
    "5. CHỈ KHI KHÔNG CÓ CÔNG CỤ CHẠY PYTHON",
    "Nói rõ với người dùng là chưa trừ kho được, và trả file Excel có sheet ANH_XA (đúng các cột ở trên) và RA_SOAT. Phần mềm sẽ tự trừ tồn từ bảng này. Không tạo được file thì in bảng ANH_XA dạng CSV trong khung code.",
    "",
    "6. SAU KHI XONG",
    "Đưa file KET_QUA_XUAT_KHO.xlsx cho người dùng tải về. Trả lời ngắn gọn bằng tiếng Việt: gắn được bao nhiêu mặt hàng/dòng, mặt hàng nào chưa gắn được và vì sao, mã nào thiếu tồn, tổng giá trị tồn cuối, và những chỗ DO_CHAC_CHAN = TRUNG_BINH cần người dùng xem lại.",
    "Nhắc người dùng: vào phần mềm, màn Xuất Kho, bấm \"📥 Nhập kết quả AI\" và chọn file này.",
]


# ---------- các hàm dưới đây được chép NGUYÊN VĂN vào sheet MA_PYTHON (chỉ dùng thư viện có sẵn + openpyxl) ----------
def _so(v):
    """Số từ ô Excel; '' / chữ -> 0."""
    if isinstance(v, bool) or v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(" ", "")
    if "/" in s:                      # '1/30'
        a, _, b = s.partition("/")
        return _so(a) / _so(b) if _so(b) else 0.0
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".") if s.count(",") == 1 and len(s.split(",")[1]) != 3 else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def _chu(v):
    """Chữ từ ô Excel; mã 3990.0 -> '3990'."""
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v).strip()


def _gon(v):
    """Bỏ phần lẻ do phép tính: 3.0 -> 3."""
    v = round(v, 6)
    return int(v) if v == int(v) else v


def phan_bo(ban, ton, anh_xa):
    """Trừ tồn theo ngày. ban: [{id, ngay (yyyy-mm-dd), ten_goc, sl, tt, khoa, ma, sl_kho}]; ton: [{ma, ten, dvt, ton, gia}];
    anh_xa: [(TEN_GOC, THANH_PHAN, UU_TIEN, MA_HANG, HE_SO, ...)]. Không bao giờ xuất vượt tồn: thiếu thì tách phần thiếu ra dòng KHÔNG có mã.
    Trả ({id: [{ma, sl, tt, sl_kho, ghi_chu}]}, {ma: còn lại}, [cảnh báo])."""
    import math
    con = {t["ma"]: t["ton"] for t in ton}
    tra = {m.upper(): m for m in con}
    bang, canh_bao = {}, []
    for a in anh_xa:
        a = list(a) + [""] * 7
        ten, ma, he_so = _chu(a[0]), tra.get(_chu(a[3]).upper()), _so(a[4])
        if not ten or not _chu(a[3]):
            continue
        if ma is None:
            canh_bao.append("Mã không có trong tồn kho: %s (mặt hàng: %s)" % (_chu(a[3]), ten))
        elif he_so <= 0:
            canh_bao.append("HE_SO phải lớn hơn 0: %s (mặt hàng: %s)" % (ma, ten))
        else:
            bang.setdefault(ten, {}).setdefault(int(_so(a[1]) or 1), []).append((_so(a[2]) or 1, ma, he_so))
    ten_ban = {b["ten_goc"] for b in ban}
    canh_bao += ["TEN_GOC không có trong danh sách bán: %s" % t for t in bang if t not in ten_ban]
    kq = {}
    for b in ban:                                   # dòng đã khoá: giữ mã người dùng gắn, trừ tồn trước
        if b.get("khoa"):
            kq[b["id"]] = [{"ma": b["ma"], "sl": b["sl"], "tt": b["tt"], "sl_kho": b["sl_kho"], "ghi_chu": "giữ mã đã gắn"}]
            if b["ma"] in con:
                con[b["ma"]] -= b["sl_kho"]
    for b in sorted((x for x in ban if not x.get("khoa")), key=lambda x: (x["ngay"], x["id"])):
        thanh_phan = bang.get(b["ten_goc"])
        if not thanh_phan:
            kq[b["id"]] = [{"ma": "", "sl": b["sl"], "tt": b["tt"], "sl_kho": "", "ghi_chu": "chưa có mã"}]
            continue
        dong = []
        for stt, tp in enumerate(sorted(thanh_phan)):
            can, phan = b["sl"], []
            for _uu, ma, he_so in sorted(thanh_phan[tp], key=lambda x: x[0]):
                if can <= 1e-9 and phan:
                    break
                lay = min(can, max(con[ma], 0) / he_so)
                if b["sl"] == int(b["sl"]):          # bán số nguyên thì không tách thành nửa cái
                    lay = math.floor(lay + 1e-9)
                if lay > 1e-9:
                    con[ma] -= lay * he_so
                    can -= lay
                    phan.append([ma, lay, lay * he_so, ""])
            if can > 1e-9 or not phan:
                phan.append(["", can, "", "thiếu tồn"])
            for ma, sl, sl_kho, gc in phan:
                if stt:                              # thành phần thứ 2 trở đi của combo: số bán/doanh thu đã tính ở thành phần 1
                    gc = ("thành phần %d của combo" % tp) + (", thiếu tồn cho %s bộ" % _gon(sl) if gc else "")
                    sl = 0
                dong.append({"ma": ma, "sl": sl, "sl_kho": sl_kho, "ghi_chu": gc})
        chinh = [d for d in dong if d["sl"]]
        da_chia = 0
        for d in dong:
            d["tt"] = 0
        for i, d in enumerate(chinh):                # chia thành tiền theo số lượng, dòng cuối lấy phần còn lại cho khớp từng đồng
            d["tt"] = b["tt"] - da_chia if i == len(chinh) - 1 else round(b["tt"] * d["sl"] / b["sl"])
            da_chia += d["tt"]
        if not chinh and dong:
            dong[0]["tt"] = b["tt"]
        kq[b["id"]] = dong
    return kq, con, canh_bao


def chay(tep, anh_xa, ra_soat, tep_ra, sua_khoa=None):
    """Đọc gói dữ liệu, trừ tồn theo ANH_XA, ghi file kết quả. Trả đoạn tóm tắt để kiểm tra.
    sua_khoa: [(MA_DONG, MA_MOI, SL_KHO, LY_DO)] — chỉ dùng khi người dùng yêu cầu đổi mã các dòng đã gắn."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    wb = openpyxl.load_workbook(tep, data_only=True)

    def bang(ten):
        r = list(wb[ten].iter_rows(values_only=True))
        return [dict(zip(r[0], x)) for x in r[1:] if any(c not in (None, "") for c in x)]
    ton = [{"ma": _chu(t["MA_HANG"]), "ten": _chu(t["TEN_HANG"]), "dvt": _chu(t["DVT"]), "ton": _so(t["TON"]), "gia": _so(t["DON_GIA"])} for t in bang("TON_KHO")]
    goc = bang("CT_BAN_RA")

    def iso(v):
        p = _chu(v).split("/")
        return "%s-%s-%s" % (p[2][:4], p[1].zfill(2), p[0].zfill(2)) if len(p) == 3 else _chu(v)[:10]
    ban = [{"id": int(_so(b["MA_DONG"])), "ngay": iso(b["NGAY"]), "ten_goc": _chu(b["TEN_GOC"]), "sl": _so(b["SO_LUONG"]), "tt": _so(b["THANH_TIEN"]),
            "khoa": bool(_chu(b["KHOA"])), "ma": _chu(b["MA_DA_GAN"]), "sl_kho": _so(b["SL_KHO_DA_GAN"])} for b in goc]
    theo_ma, theo_id, sua = {t["ma"]: t for t in ton}, {b["id"]: b for b in ban}, []
    for ma_dong, ma_moi, sl_kho, ly_do in sua_khoa or []:
        b = theo_id[int(ma_dong)]
        if not b["khoa"] or not b["ma"] or ma_moi not in theo_ma or _so(sl_kho) <= 0:
            raise ValueError("sua_khoa: dòng %s không phải dòng đã gắn mã, hoặc mã %s / số lượng không hợp lệ" % (ma_dong, ma_moi))
        sua.append([b["id"], _chu(goc[ban.index(b)]["TEN_SAN_PHAM"]), b["ma"], ma_moi, _so(sl_kho), ly_do])
        b["ma"], b["sl_kho"] = ma_moi, _so(sl_kho)
    kq, con, canh_bao = phan_bo(ban, ton, anh_xa)
    for d in sua:
        kq[d[0]][0]["ghi_chu"] = "đổi mã %s sang %s" % (d[2], d[3])
    canh_bao += ["Mã %s bị xuất vượt tồn do các dòng đã gắn sẵn" % m for m in con if con[m] < -1e-6]
    ra = openpyxl.Workbook()
    ra.remove(ra.active)

    def ghi(ten, cot, dong):
        ws = ra.create_sheet(ten)
        ws.append(cot)
        for c in ws[1]:
            c.font = Font(bold=True)
        for d in dong:
            ws.append(list(d))
        ws.freeze_panes = "A2"
        for i in range(1, len(cot) + 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = 46 if "ên" in str(cot[i - 1]) or cot[i - 1] in ("TEN_GOC", "TEN_HANG", "LY_DO", "NOI_DUNG") else 15
        return ws
    dong, thieu = [], {}
    for b, x in zip(goc, ban):
        for d in kq[x["id"]]:
            t = theo_ma.get(d["ma"]) or {}
            if not d["ma"]:
                thieu.setdefault((x["ten_goc"], d["ghi_chu"]), [0, 0])
                thieu[(x["ten_goc"], d["ghi_chu"])][0] += 1
                thieu[(x["ten_goc"], d["ghi_chu"])][1] += d["sl"]
            dong.append([x["id"], b["SO_HD"], b["NGAY"], b["TEN_SAN_PHAM"], b["DVT"], _gon(d["sl"]), b["DON_GIA"], _gon(d["tt"]), d["ma"], t.get("ten", ""), t.get("dvt", ""),
                         _gon(d["sl_kho"]) if d["sl_kho"] != "" else "", t.get("gia", ""), round(d["sl_kho"] * t["gia"]) if t and d["sl_kho"] != "" else "", d["ghi_chu"]])
    ws = ghi("Giá thành", __COT_KQ__, dong)
    do = PatternFill("solid", fgColor="FDE8E8")
    for i, d in enumerate(dong, 2):
        if not d[8]:
            for c in ws[i]:
                c.fill = do
    ghi("TON_CUOI", __COT_TON_CUOI__, [[t["ma"], t["ten"], t["dvt"], _gon(t["ton"]), _gon(t["ton"] - con[t["ma"]]), _gon(con[t["ma"]]), t["gia"], round(con[t["ma"]] * t["gia"])] for t in ton])
    ghi("ANH_XA", __COT_ANH_XA__, [(list(a) + [""] * 7)[:7] for a in anh_xa])
    ghi("RA_SOAT", __COT_RA_SOAT__, [(list(r) + [""] * 4)[:4] for r in ra_soat] + [["CANH_BAO", "", "", c] for c in canh_bao]
        + [["THIEU_TON" if "thiếu" in gc else "CHUA_CO_MA", ten, _gon(sl), "%d dòng, %s" % (n, gc)] for (ten, gc), (n, sl) in thieu.items()])
    if sua:
        ghi("SUA_DONG_KHOA", ["MA_DONG", "TEN_SAN_PHAM", "MA_CU", "MA_MOI", "SL_KHO", "LY_DO"], sua)
    ra.save(tep_ra)
    co_ma = sum(1 for d in dong if d[8])
    return "\n".join(["Đã ghi %s: %d dòng có mã, %d dòng CHƯA có mã. Tổng giá trị tồn cuối: %s" % (tep_ra, co_ma, len(dong) - co_ma, format(sum(round(con[t["ma"]] * t["gia"]) for t in ton), ","))]
                     + ["CẢNH BÁO: " + c for c in canh_bao] + ["CHƯA XUẤT ĐƯỢC: %s — %s dòng, số lượng %s (%s)" % (ten, n, _gon(sl), gc) for (ten, gc), (n, sl) in thieu.items()])
# ---------- hết phần chép vào MA_PYTHON ----------


def ma_python():
    """Các dòng mã cho sheet MA_PYTHON — lấy từ chính các hàm trên nên AI và phần mềm luôn trừ tồn cùng một cách."""
    ma = "\n\n".join(inspect.getsource(f) for f in (_so, _chu, _gon, phan_bo, chay))
    for ten, cot in (("__COT_KQ__", COT_KQ), ("__COT_TON_CUOI__", COT_TON_CUOI), ("__COT_ANH_XA__", COT_ANH_XA), ("__COT_RA_SOAT__", COT_RA_SOAT)):
        ma = ma.replace(ten, repr(cot))
    return ma.split("\n")


def ten_goc(ten):
    """Tên mặt hàng bỏ phần sàn/tên shop/mã đơn: 'Gel A - shopee mall shop_x -260101T2Q8C8VH' -> 'Gel A'."""
    s = re.sub(r"\s+", " ", str(ten or "")).strip()
    s = re.sub(r"\s*[-–]\s*(shopee|tiktok|lazada|tiki|sendo)\b.*$", "", s, flags=re.I)
    s = re.sub(r"\s*[-–]\s*(\d{6}[A-Z0-9]{6,}|\d{12,})\s*$", "", s, flags=re.I)
    return s.strip(" -–") or str(ten or "").strip()


def chuan_ban(rows):
    """Dòng bảng Xuất Kho của phần mềm -> dữ liệu cho phan_bo (id = thứ tự dòng, bắt đầu từ 1)."""
    out = []
    for i, r in enumerate(rows, 1):
        ma, ngay = _chu(r.get("ma")), _chu(r.get("ngay")).replace("-", "/").split("/")
        if len(ngay) == 3:
            ngay = "-".join(ngay) if len(ngay[0]) == 4 else "%s-%s-%s" % (ngay[2][:4], ngay[1].zfill(2), ngay[0].zfill(2))
        else:
            ngay = _chu(r.get("ngay"))
        sl_kho = r.get("sl_kho") if r.get("sl_kho") not in (None, "") else r.get("sl")
        out.append({"id": i, "ngay": ngay, "ten_goc": ten_goc(r.get("ten_sp")), "sl": _so(r.get("sl")), "tt": _so(r.get("tt")),
                    "khoa": bool(ma or r.get("khoa_tokhai")), "ma": ma, "sl_kho": _so(sl_kho)})
    return out


def tao_goi(du_lieu):
    """du_lieu: {ten_cty, ton_info (câu mô tả nguồn/thời điểm lấy tồn), ton:[{ma,ten,dvt,ton,gia,gia_tri,dau_ky,kho}], rows:[dòng Xuất Kho],
    anh_xa_cu:[...], goi_y: hàm(tên) -> 'MA1; MA2'}. Trả {tên sheet: danh sách dòng}."""
    ton, rows = du_lieu["ton"], du_lieu["rows"]
    ban = chuan_ban(rows)
    nhom = {}
    for b, r in zip(ban, rows):
        if b["khoa"]:
            continue
        n = nhom.setdefault(b["ten_goc"], {"dvt": [], "n": 0, "sl": 0, "tt": 0})
        dvt = _chu(r.get("dvt")).lower()
        if dvt and dvt not in n["dvt"]:
            n["dvt"].append(dvt)
        n["n"] += 1
        n["sl"] += b["sl"]
        n["tt"] += b["tt"]
    goi_y = du_lieu.get("goi_y") or (lambda t: "")
    ngay = sorted(b["ngay"] for b in ban if b["ngay"])
    so_khoa = sum(1 for b in ban if b["khoa"])
    return {
        "PROMPT": [[x] for x in PROMPT],
        "HUONG_DAN": [["GÓI DỮ LIỆU XUẤT KHO" + (" — " + du_lieu["ten_cty"] if du_lieu.get("ten_cty") else "")],
                      ["Tồn kho: " + (du_lieu.get("ton_info") or "không rõ thời điểm lấy") + " · %d mã" % len(ton)],
                      ["Bán ra: %d dòng, từ %s đến %s · %d mặt hàng cần gắn mã · %d dòng đã gắn mã (giữ nguyên)" % (
                          len(ban), ngay[0] if ngay else "?", ngay[-1] if ngay else "?", len(nhom), so_khoa)],
                      [""], ["Người dùng: tải file này lên Claude/ChatGPT/Gemini và gửi câu: \"" + CAU_LENH + "\""],
                      ["Nhận file kết quả rồi vào phần mềm, màn Xuất Kho, bấm \"📥 Nhập kết quả AI\"."]],
        "TON_KHO": [COT_TON] + [[t["ma"], t["ten"], t["dvt"], _gon(t["ton"]), t["gia"], round(t["gia_tri"]), _gon(t["dau_ky"]), t["kho"]] for t in ton],
        "MAT_HANG_BAN": [COT_MAT_HANG] + [[ten, ", ".join(n["dvt"]), n["n"], _gon(n["sl"]), round(n["tt"]), round(n["tt"] / n["sl"]) if n["sl"] else 0, goi_y(ten)]
                                          for ten, n in sorted(nhom.items(), key=lambda x: -x[1]["tt"])],
        "CT_BAN_RA": [COT_BAN] + [[b["id"], _chu(r.get("sohd")), _chu(r.get("ngay")), _chu(r.get("ten_sp")), b["ten_goc"], _chu(r.get("dvt")), _gon(b["sl"]), _gon(_so(r.get("dgia"))),
                                   _gon(b["tt"]), "X" if b["khoa"] else "", b["ma"], _gon(b["sl_kho"]) if b["khoa"] else ""] for b, r in zip(ban, rows)],
        "ANH_XA_CU": [COT_ANH_XA] + [list(a) for a in du_lieu.get("anh_xa_cu") or []],
        "ANH_XA": [COT_ANH_XA],
        "MA_PYTHON": [[x] for x in ma_python()],
    }


def ghi_xlsx(sheets, duong_dan):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    wb.remove(wb.active)
    for ten, rows in sheets.items():
        ws = wb.create_sheet(ten)
        chu = ten in ("PROMPT", "HUONG_DAN", "MA_PYTHON")
        for r in rows:
            ws.append(list(r))
        if not chu:
            for c in ws[1]:
                c.font = Font(bold=True)
            ws.freeze_panes = "A2"
        for i in range(1, len(rows[0]) + 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = 170 if chu else 48 if str(rows[0][i - 1])[:4] in ("TEN_", "LY_D", "GOI_") else 15
    wb.save(duong_dan)


def dung_lai_bang(duong_dan, rows_ban):
    """Bảng Xuất Kho đang trống / chưa gắn mã nào: dựng lại các dòng theo đúng thứ tự MA_DONG của file AI, đối chiếu với dòng bán phần mềm đang có
    (rows_ban, từ Nhập Liệu). Cộng theo (Số HĐ, tên) thì số lượng + thành tiền mỗi nhóm của file phải bằng phần mềm, lệch là từ chối cả file.
    Trả (rows, số dòng bán có trong phần mềm mà file không có — được thêm vào cuối)."""
    import openpyxl
    wb = openpyxl.load_workbook(duong_dan, data_only=True, read_only=True)
    ws = next((w for w in wb.worksheets if w.title.strip().lower() == "giá thành"), None)
    r = [list(x) for x in ws.iter_rows(values_only=True)] if ws else []
    wb.close()
    cot = [_chu(c).lower() for c in r[0]] if r else []
    if not {"ma_dong", "số hđ", "tên sản phẩm", "số lượng", "thành tiền"} <= set(cot):
        raise ValueError("Bảng Xuất Kho đang trống và file này không có sheet 'Giá thành' đủ cột để dựng lại — hãy bấm \"📤 Xuất dữ liệu cho AI\" lại.")

    def khoa(sohd, ten):
        return re.sub(r"\.0$", "", _chu(sohd)), " ".join(_chu(ten).split())
    dong = {}
    for x in r[1:]:
        d = dict(zip(cot, x))
        if d.get("ma_dong") in (None, ""):
            continue
        i = int(_so(d["ma_dong"]))
        if i not in dong:
            dong[i] = {"sohd": _chu(d.get("số hđ")), "ngay": _chu(d.get("ngày")), "ten_sp": _chu(d.get("tên sản phẩm")), "dvt": _chu(d.get("đvt")),
                       "sl": 0, "dgia": d.get("đơn giá"), "tt": 0}
        dong[i]["sl"] += _so(d.get("số lượng"))
        dong[i]["tt"] += _so(d.get("thành tiền"))
    if not dong or sorted(dong) != list(range(1, len(dong) + 1)):
        raise ValueError("Sheet 'Giá thành' bị thiếu hoặc đã xoá bớt dòng — không dựng lại được bảng Xuất Kho.")
    nguon, tong, tong_file = {}, {}, {}
    for d in rows_ban:
        k = khoa(d.get("sohd"), d.get("ten_sp"))
        nguon.setdefault(k, []).append(d)
        t = tong.setdefault(k, [0, 0])
        t[0] += _so(d.get("sl"))
        t[1] += _so(d.get("tt"))
    for d in dong.values():
        t = tong_file.setdefault(khoa(d["sohd"], d["ten_sp"]), [0, 0])
        t[0] += d["sl"]
        t[1] += d["tt"]
    lech = [k for k, t in tong_file.items() if k not in tong or abs(t[0] - tong[k][0]) > 1e-4 or abs(t[1] - tong[k][1]) > 1]
    if lech:
        raise ValueError("Dữ liệu bán ra ở Nhập Liệu khác với lúc xuất file (%d chỗ lệch, ví dụ: %s) — hãy bấm \"📤 Xuất dữ liệu cho AI\" lại." %
                         (len(lech), "; ".join("HĐ %s - %s" % (k[0], k[1][:40]) for k in lech[:3])))
    rows = []
    for i in range(1, len(dong) + 1):
        d = dong[i]
        goc = nguon[khoa(d["sohd"], d["ten_sp"])][0]
        rows.append(dict(goc, sl=_gon(d["sl"]), tt=_gon(d["tt"]), dgia=d["dgia"], dvt=d["dvt"], ma="", ten_xk="", dvt_xk="", gia_xk="", sl_kho=""))
    them = [dict(x, ma="", ten_xk="", dvt_xk="", gia_xk="", sl_kho="") for k, v in nguon.items() if k not in tong_file for x in v]
    return rows + them, len(them)


def doc_ket_qua(duong_dan, rows, ton):
    """Đọc file AI trả về, đối chiếu với bảng Xuất Kho HIỆN TẠI (rows) và tồn kho (ton). Số bán luôn lấy từ phần mềm, chỉ nhận từ AI: mã hàng + số lượng kho.
    Dòng nào sai (đổi số bán, mã không có thật, vượt tồn) thì để TRỐNG mã và báo, không bao giờ gán vượt tồn. Trả {rows, loi, canh_bao, ton_cuoi, ...}."""
    import openpyxl
    wb = openpyxl.load_workbook(duong_dan, data_only=True)

    def bang(ten, *can):
        for ws in wb.worksheets:
            if ws.title.strip().lower() != ten.lower():
                continue
            r = [list(x) for x in ws.iter_rows(values_only=True)]
            for i, h in enumerate(r[:5]):
                cot = [_chu(c).lower() for c in h]
                if all(c.lower() in cot for c in can):
                    return [dict(zip(cot, x)) for x in r[i + 1:] if any(c not in (None, "") for c in x)]
        return []
    ban = chuan_ban(rows)
    theo_ma, tra = {t["ma"]: t for t in ton}, {t["ma"].upper(): t["ma"] for t in ton}
    con = {t["ma"]: t["ton"] for t in ton}
    anh_xa = [[d.get(c.lower(), "") for c in COT_ANH_XA] for d in bang("ANH_XA", "TEN_GOC", "MA_HANG")]
    gia_thanh = bang("Giá thành", "MA_DONG", "Mã hàng kho", "Số lượng", "Tên Sản Phẩm")
    loi, canh_bao = [], []
    sua, con_khoa = {}, dict(con)                # đổi mã dòng người dùng đã gắn: chỉ nhận dòng ghi rõ trong SUA_DONG_KHOA
    for b in ban:
        if b["khoa"] and b["ma"] in con_khoa:
            con_khoa[b["ma"]] -= b["sl_kho"]
    for d in bang("SUA_DONG_KHOA", "MA_DONG", "TEN_SAN_PHAM", "MA_CU", "MA_MOI", "SL_KHO"):
        i, cu, moi_, sl_moi = int(_so(d["ma_dong"])), _chu(d["ma_cu"]), tra.get(_chu(d["ma_moi"]).upper()), _so(d["sl_kho"])
        b = ban[i - 1] if 0 < i <= len(ban) else None
        if b and (not b["khoa"] or b["ma"] == moi_):
            continue                             # người dùng đã tự gỡ/tự đổi mã rồi
        if not b or _chu(d["ten_san_pham"]) != _chu(rows[i - 1].get("ten_sp")) or cu.upper() != b["ma"].upper():
            ly_do = "dòng này không còn như lúc xuất dữ liệu"
        elif rows[i - 1].get("khoa_tokhai"):
            ly_do = "giá vốn lấy từ tờ khai, không đổi mã được"
        elif not moi_ or sl_moi <= 0:
            ly_do = "mã %s không có trong tồn kho hoặc số lượng kho không hợp lệ" % _chu(d["ma_moi"])
        elif sl_moi > con_khoa[moi_] + 1e-6:
            ly_do = "mã %s vượt tồn (cần %s, còn %s)" % (moi_, _gon(sl_moi), _gon(con_khoa[moi_]))
        else:
            if b["ma"] in con_khoa:
                con_khoa[b["ma"]] += b["sl_kho"]
            con_khoa[moi_] -= sl_moi
            sua[i] = {"dong": i, "ten": b["ten_goc"], "cu": b["ma"], "moi": moi_, "sl_kho": _gon(sl_moi), "ly_do": _chu(d.get("ly_do"))}
            b["ma"], b["sl_kho"] = moi_, sl_moi
            continue
        loi.append({"dong": i, "ten": b["ten_goc"] if b else _chu(d["ten_san_pham"]), "ly_do": "không đổi được mã đã gắn, giữ nguyên: " + ly_do})
    if gia_thanh:
        nguon = "Giá thành"
        nhom = {}
        for d in gia_thanh:
            nhom.setdefault(int(_so(d.get("ma_dong"))), []).append(d)
        co = [b["id"] for b in ban if b["id"] in nhom]
        lech = {i for i in co if _chu(nhom[i][0].get("tên sản phẩm")) != _chu(rows[i - 1].get("ten_sp"))}
        khop = len(co) - len(lech)
        if len(lech) > max(1, len(co) * 0.02) or not co or max(nhom) > len(ban):
            raise ValueError("File kết quả không khớp dữ liệu Xuất Kho đang có (%d/%d dòng khớp tên). Có thể đã chọn nhầm công ty, hoặc dữ liệu đã thay đổi/sắp xếp lại sau khi xuất — "
                             "hãy bấm \"📤 Xuất dữ liệu cho AI\" lại." % (khop, len(ban)))
        kq = {}
        for b, r in zip(ban, rows):
            phan = nhom.get(b["id"])
            if b["khoa"]:
                kq[b["id"]] = None
                continue
            sai = ""
            if not phan:
                sai = "AI bỏ sót dòng này"
            elif b["id"] in lech:
                sai = "tên sản phẩm bị đổi"
            elif abs(sum(_so(d.get("số lượng")) for d in phan) - b["sl"]) > 1e-4 or any(_so(d.get("số lượng")) < 0 for d in phan):
                sai = "số lượng bán bị đổi"
            if sai:
                loi.append({"dong": b["id"], "ten": b["ten_goc"], "ly_do": sai})
                kq[b["id"]] = [{"ma": "", "sl": b["sl"], "tt": b["tt"], "sl_kho": ""}]
                continue
            ds, da_chia = [], 0
            chinh = [d for d in phan if _so(d.get("số lượng"))]
            for d in phan:                       # thành tiền tự chia lại theo số lượng, không lấy số của AI
                sl = _so(d.get("số lượng"))
                tt = 0 if not sl else b["tt"] - da_chia if d is chinh[-1] else round(b["tt"] * sl / b["sl"])
                da_chia += tt
                ma, sl_kho = _chu(d.get("mã hàng kho")), d.get("sl kho")
                ds.append({"ma": ma, "sl": sl, "tt": tt, "sl_kho": _so(sl_kho) if sl_kho not in (None, "") else sl})
            if not chinh:
                ds[0]["tt"] = b["tt"]
            kq[b["id"]] = ds
    elif anh_xa:
        nguon = "ANH_XA"
        kq, _con, canh_bao = phan_bo(ban, [dict(t) for t in ton], anh_xa)
        for b in ban:
            if b["khoa"]:
                kq[b["id"]] = None
    else:
        raise ValueError("Không thấy sheet 'Giá thành' (có cột MA_DONG) hoặc 'ANH_XA' trong file — hãy dùng đúng file AI trả về.")
    for b in ban:                                # dòng đã khoá giữ nguyên, trừ tồn trước
        if b["khoa"] and b["ma"] in con:
            con[b["ma"]] -= b["sl_kho"]
    ra = {}
    for b in sorted((x for x in ban if not x["khoa"]), key=lambda x: (x["ngay"], x["id"])):
        r, ds = rows[b["id"] - 1], []
        for d in kq[b["id"]]:
            ma, sl_kho = tra.get(_chu(d["ma"]).upper(), ""), d["sl_kho"]
            ly_do = ""
            if d["ma"] and not ma:
                ly_do = "mã %s không có trong tồn kho" % d["ma"]
            elif ma and (sl_kho == "" or sl_kho < 0 or (sl_kho == 0 and d["sl"])):      # dòng bán số lượng 0 được giữ mã
                ly_do, ma = "mã %s có số lượng kho không hợp lệ" % ma, ""
            elif ma and sl_kho > con[ma] + 1e-6:
                ly_do, ma = "mã %s vượt tồn (cần %s, còn %s)" % (ma, _gon(sl_kho), _gon(con[ma])), ""
            if ly_do:
                loi.append({"dong": b["id"], "ten": b["ten_goc"], "ly_do": ly_do})
            t = theo_ma.get(ma)
            if t:
                con[ma] -= sl_kho
            ds.append(dict(r, ma=ma, sl=_gon(d["sl"]), tt=_gon(d["tt"]), sl_kho=_gon(sl_kho) if t else "", ten_xk=t["ten"] if t else "", dvt_xk=t["dvt"] if t else "",
                           gia_xk=t["gia"] if t else "", mo_ho=not t, thieu_ton=not t, goi_y=[]))
        ra[b["id"]] = ds
    for i, d in sua.items():
        t = theo_ma[d["moi"]]
        ra[i] = [dict(rows[i - 1], ma=t["ma"], sl_kho=d["sl_kho"], ten_xk=t["ten"], dvt_xk=t["dvt"], gia_xk=t["gia"], mo_ho=False, thieu_ton=False, goi_y=[])]
    moi = []
    for b, r in zip(ban, rows):
        moi.extend(ra.get(b["id"]) or [r])
    chua = {}
    for b in ban:
        for d in ra.get(b["id"]) or []:
            if not d["ma"]:
                c = chua.setdefault(b["ten_goc"], [0, 0])
                c[0] += 1
                c[1] += d["sl"]
    ton_cuoi = [{"ma": t["ma"], "ten": t["ten"], "dvt": t["dvt"], "ton_truoc": _gon(t["ton"]), "da_xuat": _gon(t["ton"] - con[t["ma"]]), "ton_cuoi": _gon(con[t["ma"]]),
                 "gia_tri": round(con[t["ma"]] * t["gia"])} for t in ton]
    da_dung = {b["ten_goc"] for b in ban if not b["khoa"]}
    co_ma = {_chu(a[0]) for a in anh_xa if _chu(a[3]).upper() in tra} | {b["ten_goc"] for b in ban if any(d["ma"] for d in ra.get(b["id"]) or [])}
    return {"rows": moi, "nguon": nguon, "loi": loi, "sua_khoa": list(sua.values()), "canh_bao": canh_bao, "ton_cuoi": ton_cuoi,
            "so_dong": len(moi), "so_co_ma": sum(1 for d in moi if _chu(d.get("ma"))), "so_dong_ban": len(ban),
            "chua_gan": [{"ten": k, "so_dong": v[0], "sl": _gon(v[1]), "ly_do": "hết tồn" if k in co_ma else "chưa có mã"} for k, v in sorted(chua.items(), key=lambda x: -x[1][0])],
            "anh_xa": [a for a in anh_xa if _chu(a[0]) in da_dung and _chu(a[3]).upper() in tra],
            "ra_soat": [[_chu(v) for v in list(d.values())[:4]] for d in bang("RA_SOAT", "NOI_DUNG")][:200],
            "can_xem": [{"ten": _chu(a[0]), "ma": _chu(a[3]), "ly_do": _chu(a[6])} for a in anh_xa if _chu(a[5]).upper().startswith("TRUNG")][:200]}
