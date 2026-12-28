"""Hồ sơ TẠM NGỪNG KINH DOANH (doanh nghiệp) — bản NHÁP.

Gồm: (1) Thông báo tạm ngừng kinh doanh điền vào Mẫu số 27 (Thông tư 121/2026/TT-BTC); (2) Quyết định của chủ sở hữu / HĐTV (kèm Biên bản họp) /
HĐQT theo loại hình, bố cục theo bộ hồ sơ thực tế người dùng cung cấp; (3) Giấy ủy quyền (khi được chọn); (4) Danh mục hồ sơ.

Quy tắc ngày (`kiem_tra`): theo thông báo trên trang nộp hồ sơ người dùng cung cấp và Điều 60 NĐ 168/2025 (được NĐ 296/2026 sửa đổi):
báo trước ít nhất 03 ngày làm việc, mỗi lần không quá 12 tháng, tổng thời gian tạm ngừng liên tiếp không quá 24 tháng.
"""

import calendar
import datetime
import os
import re

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

import gpkd_soan as g

MAU27 = "Mau27_TT121_2026.docx"
LY_DO_MAC_DINH = "Hoạt động không tốt"
SO_NGAY_BAO_TRUOC = 3          # ngày LÀM VIỆC nằm giữa ngày nộp và ngày bắt đầu tạm ngừng
SO_NGAY_THONG_BAO = 10         # ngày thông báo cách ngày nộp tối đa
NGAY_LE_CO_DINH = ("01-01", "04-30", "05-01", "09-01", "09-02")
CAC_NGAY = (("ngay_qd", "Ngày quyết định"), ("ngay_tb", "Ngày thông báo"), ("ngay_nop", "Ngày đến nộp"),
            ("tu_ngay", "Tạm ngừng từ ngày"), ("den_ngay", "Tạm ngừng đến ngày"))


def _ngay(v):
    """'6/10/2027' | '06-10-2027' | '2027-10-06' -> date; không đọc được -> None."""
    t = str(v or "").strip()
    m = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$", t)
    if m:
        y, mo, d = m.groups()
    else:
        m = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$", t)
        if not m:
            return None
        d, mo, y = m.groups()
    try:
        return datetime.date(int(y), int(mo), int(d))
    except ValueError:
        return None


def _chu(d):
    return d.strftime("%d/%m/%Y") if d else ""


def _cong_thang(d, so_thang):
    """Ngày cùng số sau `so_thang` tháng (29/02 -> 28/02 khi năm đích không nhuận)."""
    m = d.month - 1 + so_thang
    y, m = d.year + m // 12, m % 12 + 1
    return datetime.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def han_cuoi(tu, so_thang):
    """Ngày cuối cùng được phép của khoảng `so_thang` tháng bắt đầu từ `tu` (01/01/2027 + 12 tháng -> 31/12/2027)."""
    return _cong_thang(tu, so_thang) - datetime.timedelta(days=1)


def ngay_lam_viec_o_giua(a, b, ngay_le=()):
    """Số ngày làm việc nằm GIỮA a và b (không tính a, b); bỏ Thứ 7, Chủ nhật, ngày lễ."""
    le = {str(x)[:10] for x in (ngay_le or [])}
    n, d = 0, a + datetime.timedelta(days=1)
    while d < b and n < 400:
        if d.weekday() < 5 and d.isoformat() not in le and d.strftime("%m-%d") not in NGAY_LE_CO_DINH:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def kiem_tra(du, hom_nay=None):
    """Kiểm tra các ngày nhập. Trả (loi[], canh_bao[]) — còn `loi` thì KHÔNG soạn hồ sơ."""
    tn = du.get("tam_ngung") or {}
    hom_nay = hom_nay or datetime.date.today()
    loi, canh_bao, ng = [], [], {}
    for k, nhan in CAC_NGAY:
        v = str(tn.get(k) or "").strip()
        ng[k] = _ngay(v)
        if not v:
            loi.append(f"Chưa nhập {nhan}.")
        elif not ng[k]:
            loi.append(f"{nhan} “{v}” không đúng định dạng dd/mm/yyyy.")
    qd, tb, nop, tu, den = (ng[k] for k, _ in CAC_NGAY)
    if tb and nop:
        if tb > nop:
            loi.append(f"Ngày thông báo ({_chu(tb)}) không được sau Ngày đến nộp ({_chu(nop)}).")
        elif (nop - tb).days > SO_NGAY_THONG_BAO:
            loi.append(f"Ngày thông báo ({_chu(tb)}) cách Ngày đến nộp {(nop - tb).days} ngày — không được quá {SO_NGAY_THONG_BAO} ngày.")
    if qd and tb and qd > tb:
        canh_bao.append(f"Ngày quyết định ({_chu(qd)}) đang sau Ngày thông báo ({_chu(tb)}) — quyết định thường có trước hoặc cùng ngày.")
    if nop and tu:
        le = du.get("ngay_le") or []
        so = ngay_lam_viec_o_giua(nop, tu, le) if tu > nop else 0
        if so < SO_NGAY_BAO_TRUOC:
            loi.append(f"Tạm ngừng từ ngày ({_chu(tu)}) phải sau Ngày đến nộp ({_chu(nop)}) ít nhất {SO_NGAY_BAO_TRUOC} ngày làm việc (hiện có {so} ngày).")
        nam_co_lich = {str(x)[:4] for x in le if str(x)[5:7] in ("01", "02") and str(x)[5:10] != "01-01"}      # năm phần mềm đã có lịch Tết âm
        if any(d.month <= 4 and str(d.year) not in nam_co_lich for d in (nop, tu)):
            canh_bao.append("Phần mềm chưa có lịch nghỉ Tết âm lịch / Giỗ Tổ của năm này — hãy tự trừ các ngày nghỉ đó khi tính 03 ngày làm việc.")
    if tu and den:
        if den < tu:
            loi.append("Tạm ngừng đến ngày phải sau Tạm ngừng từ ngày.")
        elif den > han_cuoi(tu, 12):
            loi.append(f"Mỗi lần tạm ngừng không quá 12 tháng (365 ngày): từ {_chu(tu)} chỉ được đến hết {_chu(han_cuoi(tu, 12))}.")
    truoc_v = str(tn.get("da_tn_tu") or "").strip()
    if truoc_v:
        truoc = _ngay(truoc_v)
        if not truoc:
            loi.append(f"Ô “đã tạm ngừng liên tiếp từ ngày” ({truoc_v}) không đúng định dạng dd/mm/yyyy.")
        elif tu and truoc >= tu:
            loi.append("Ô “đã tạm ngừng liên tiếp từ ngày” phải trước Tạm ngừng từ ngày lần này.")
        elif den and den > han_cuoi(truoc, 24):
            loi.append(f"Không được tạm ngừng liên tiếp quá hai năm: chuỗi bắt đầu {_chu(truoc)} chỉ được đến hết {_chu(han_cuoi(truoc, 24))}.")
    if nop:
        if nop < hom_nay:
            canh_bao.append(f"Ngày đến nộp {_chu(nop)} đã qua — nếu chưa nộp, hãy nhập lại ngày nộp mới.")
        elif nop.weekday() >= 5:
            canh_bao.append(f"Ngày đến nộp {_chu(nop)} là Thứ 7/Chủ nhật.")
        canh_bao.append(f"Nộp hồ sơ đúng Ngày đến nộp đã nhập ({_chu(nop)}); nộp khác ngày thì nhập lại.")
    return loi, canh_bao


# ───────────────────────────── soạn văn bản ─────────────────────────────
def _loai_cty(loai_hinh):
    """'1tv' | '2tv' | 'cp' | 'dntn'."""
    lh = (loai_hinh or "").lower()
    if "cổ phần" in lh:
        return "cp"
    if "tư nhân" in lh:
        return "dntn"
    if "một thành viên" in lh or "1 thành viên" in lh:
        return "1tv"
    if "hai thành viên" in lh or "trách nhiệm hữu hạn" in lh or "hợp danh" in lh:
        return "2tv"
    return "1tv"


def thong_tin(du):
    dn, ht, tn = du.get("dn") or {}, du.get("hien_tai") or {}, du.get("tam_ngung") or {}
    v = lambda k: str(tn.get(k) or "").strip()
    return {"qd": _ngay(v("ngay_qd")), "tb": _ngay(v("ngay_tb")), "tu": _ngay(v("tu_ngay")), "den": _ngay(v("den_ngay")),
            "ly_do": v("ly_do").rstrip(". ") or LY_DO_MAC_DINH, "dien_thoai": v("dien_thoai"), "email": v("email"),
            "ten": (dn.get("ten") or "").strip().upper(), "so": (dn.get("so_vb") or "").strip() or "01",
            "dai_dien": (ht.get("dd_ho_ten") or "").strip() or (ht.get("chu_so_huu") or "").strip(),
            "chu": (ht.get("chu_so_huu") or "").strip() or (ht.get("dd_ho_ten") or "").strip()}


def _anh_chu(du, chu_ky):
    so = re.sub(r"\D", "", (du.get("hien_tai") or {}).get("chu_so_huu_cccd") or "")
    ck = chu_ky or {}
    return (ck.get("cccd:" + so) if len(so) >= 9 else None) or ck.get("chu_so_huu")


def soan_thong_bao(du, chu_ky=None):
    """Mẫu số 27 — giữ mục tạm ngừng của doanh nghiệp (1a), bỏ chi nhánh/VPĐD (1b, 1c) và mục tiếp tục kinh doanh (2)."""
    d = docx.Document(os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "gpkd", MAU27))
    m = g._Mau(d)
    tt = thong_tin(du)
    dn = dict(du.get("dn") or {}, so_vb=tt["so"], ngay_lap=_chu(tt["tb"]))
    i1 = m.chi_so(r"^1\.\s*Trường hợp tạm ngừng")
    i_a = m.chi_so(r"^a\)\s*Đối với doanh nghiệp", i1 or 0)
    i_b = m.chi_so(r"^b\)\s*Đối với chi nhánh", i1 or 0)
    i_k = m.chi_so(r"^Doanh nghiệp cam kết hoàn toàn", i1 or 0)
    if None in (i1, i_a, i_b, i_k):
        raise ValueError("Mẫu số 27 không đúng cấu trúc (thiếu mục tạm ngừng của doanh nghiệp)")
    g._dien_dau(m, dn, i1)

    def viet(p, text):
        if p is not None:
            g._thay_khoang(p, 0, len(g._van(p)), text)

    p_mau = m.tim(r"^Mẫu số 27$", 0, i1)
    if p_mau is not None:          # bản nộp thực tế không ghi dòng "Mẫu số 27" ở đầu trang
        p_mau._p.getparent().remove(p_mau._p)
    viet(m.tim(r"^Về việc tạm ngừng kinh doanh", 0, i1), "Về việc tạm ngừng kinh doanh")
    if (dn.get("co_quan") or "").strip():
        viet(m.tim(r"^Kính gửi", 0, i1), "Kính gửi: " + dn["co_quan"].strip())
    cham = "……………………"
    viet(m.tim(r"^Thông báo tạm ngừng kinh doanh kể từ ngày", i_a, i_b),
         f"Thông báo tạm ngừng kinh doanh kể từ ngày {_chu(tt['tu']) or cham} đến hết ngày {_chu(tt['den']) or cham}")
    viet(m.tim(r"^Lý do tạm ngừng", i_a, i_b), f"Lý do tạm ngừng: {tt['ly_do']}")
    viet(m.tim(r"^Thông tin người đại diện theo pháp luật", i_a, i_b), "Thông tin người đại diện theo pháp luật của doanh nghiệp:")
    viet(m.tim(r"Họ, chữ đệm và tên", i_a, i_b), f"Họ, chữ đệm và tên: {tt['dai_dien'].upper() or cham}")
    viet(m.tim(r"^Số điện thoại", i_a, i_b), f"Số điện thoại: {tt['dien_thoai'] or cham}")
    viet(m.tim(r"^Địa chỉ thư điện tử", i_a, i_b), f"Địa chỉ thư điện tử: {tt['email'] or cham}")
    m.xoa_phan(i_b, i_k)          # chi nhánh, văn phòng đại diện, tiếp tục kinh doanh
    m.xoa_phan(i1, i_a + 1)       # hai dòng đề mục "1. ..." / "a) ..."
    for tb in d.tables:
        c = next((c for r in tb.rows for c in r.cells if "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT" in c.text), None)
        if c is None:
            continue
        for p in c.paragraphs:
            for r in p.runs:
                if r.font.superscript and r.text.strip() == "6":
                    r.text = ""
                elif "/ NGƯỜI ĐỨNG ĐẦU CHI NHÁNH" in r.text:
                    r.text = r.text.replace("/ NGƯỜI ĐỨNG ĐẦU CHI NHÁNH", "")
        _bo_chu_chi_nhanh(c)
        if tt["dai_dien"]:
            g._dong_trong_ky(c)
            pk = c.add_paragraph()
            pk.alignment = g.WD_ALIGN_PARAGRAPH.CENTER
            pk.add_run(tt["dai_dien"].upper()).bold = True
            g._gan_chu_ky(pk, (chu_ky or {}).get("giam_doc"))
        g._giu_mot_trang(tb)
        break
    import gpkd_chi_nhanh as cn
    cn._bo_ngat_trang_mau(d)
    cn._bo_trang_trang_cuoi(d)
    return d


def _bo_chu_chi_nhanh(o):
    """Ô ký của Mẫu 27 ghi thêm '/ NGƯỜI ĐỨNG ĐẦU CHI NHÁNH' (có thể bị tách thành nhiều run) — hồ sơ doanh nghiệp thì bỏ."""
    for p in o.paragraphs:
        van = g._van(p)
        i = van.find("/")
        if i >= 0 and "NGƯỜI ĐỨNG ĐẦU" in van[i:]:
            j = van.find("CHI NHÁNH", i) + len("CHI NHÁNH")
            g._thay_khoang(p, i, j, "")


def _khung_ky(d, trai, chuc, ten, anh):
    """Bảng 2 cột: bên trái 'Nơi nhận', bên phải chức danh người ký + chữ ký trong kho (nếu có)."""
    tb = d.add_table(rows=1, cols=2)
    a, b = tb.rows[0].cells
    for i, t in enumerate(trai):
        p = a.paragraphs[0] if i == 0 else a.add_paragraph()
        r = p.add_run(t)
        if i == 0:
            r.bold, r.italic = True, True
    p = b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run(chuc).bold = True
    p2 = b.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.add_run("(Ký, ghi rõ họ tên)").italic = True
    if ten:
        g._dong_trong_ky(b)
        pk = b.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pk.add_run(ten.upper()).bold = True
        g._gan_chu_ky(pk, anh)
    g._giu_mot_trang(tb, 3)
    return tb


def _quyet_dinh_cua(loai):
    """(tên loại văn bản, chủ thể ban hành, chức danh ký)."""
    if loai == "cp":
        return "NGHỊ QUYẾT", "HỘI ĐỒNG QUẢN TRỊ", "CHỦ TỊCH HỘI ĐỒNG QUẢN TRỊ"
    if loai == "2tv":
        return "QUYẾT ĐỊNH", "HỘI ĐỒNG THÀNH VIÊN", "CHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN"
    return "QUYẾT ĐỊNH", "CHỦ SỞ HỮU", "CHỦ SỞ HỮU"


def soan_quyet_dinh(du, chu_ky=None):
    """Quyết định/Nghị quyết về việc tạm ngưng hoạt động doanh nghiệp — 4 Điều theo bản người dùng cung cấp."""
    dn, ht = du.get("dn") or {}, du.get("hien_tai") or {}
    tt = thong_tin(du)
    loai = _loai_cty(dn.get("loai_hinh"))
    loai_vb, chu_the, chuc_ky = _quyet_dinh_cua(loai)
    ten = tt["ten"] or "……"
    ngay_dl = g._ngay_dd_mm_yyyy(ht.get("ngay_dieu_le") or ht.get("ngay_cap_gcn") or "") or "……"
    d = g._van_ban_moi()
    g._bang_quoc_hieu(d, dict(dn, ngay_lap=_chu(tt["qd"])), tt["so"])
    g._doan(d, loai_vb, dam=True, can="giua", sau=4)
    g._doan(d, "Về việc tạm ngưng hoạt động doanh nghiệp", dam=True, can="giua", sau=8)
    g._doan(d, chu_the, dam=True, can="giua", sau=6)
    g._doan(d, f"- Căn cứ Điều lệ {ten} đã được thông qua ngày {ngay_dl}.", can="deu")
    if loai in ("2tv", "cp"):
        g._doan(d, f"- Căn cứ Biên bản họp {'Hội đồng thành viên' if loai == '2tv' else 'Hội đồng quản trị'} ngày {_chu(tt['qd']) or '……'}.", can="deu")
    g._doan(d, "QUYẾT NGHỊ" if loai_vb == "NGHỊ QUYẾT" else "QUYẾT ĐỊNH", dam=True, can="giua", sau=8)

    def dieu(so, noi_dung="", sau=6):
        p = d.add_paragraph()
        r = p.add_run(f"Điều {so}")
        r.bold, r.underline = True, True
        p.add_run(": " + noi_dung if noi_dung else ":")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = g.Pt(sau)

    nay = "Nghị quyết" if loai_vb == "NGHỊ QUYẾT" else "Quyết định"
    dieu(1)
    g._doan(d, f"Thông báo tạm ngừng kinh doanh kể từ ngày {_chu(tt['tu']) or '……'} đến hết ngày {_chu(tt['den']) or '……'}")
    g._doan(d, f"Lý do tạm ngưng hoạt động: {tt['ly_do']}")
    dieu(2, f"Giao cho Ông/Bà {tt['dai_dien'].upper() or '……'} (người đại diện theo pháp luật) tiến hành các thủ tục cần thiết theo quy định của pháp luật.")
    nguoi_thi_hanh = "các cổ đông" if loai == "cp" else "các thành viên công ty"
    dieu(3, f"Người đại diện theo pháp luật của công ty, {nguoi_thi_hanh} có trách nhiệm thi hành {nay} này.")
    dieu(4, f"{nay} này có hiệu lực kể từ ngày ký.", sau=10)
    _khung_ky(d, ["Nơi nhận:", "- Như điều 3;", "- Lưu."], chuc_ky, tt["chu"], _anh_chu(du, chu_ky))
    return d


def soan_bien_ban(du, chu_ky=None):
    """Biên bản họp HĐTV (công ty TNHH 2 thành viên trở lên) thông qua việc tạm ngừng kinh doanh."""
    import gpkd_giai_the as gt
    dn, ht = du.get("dn") or {}, du.get("hien_tai") or {}
    tt = thong_tin(du)
    ten, ngay = tt["ten"] or "……", _chu(tt["qd"]) or "……"
    chu_toa = tt["chu"]
    d = g._van_ban_moi()
    g._bang_quoc_hieu(d, dict(dn, ngay_lap=_chu(tt["qd"])), tt["so"])
    g._doan(d, "BIÊN BẢN HỌP HỘI ĐỒNG THÀNH VIÊN", dam=True, can="giua", sau=4)
    g._doan(d, "Về việc tạm ngừng kinh doanh", dam=True, can="giua", sau=8)
    g._doan(d, f"Hôm nay, ngày {ngay}, tại trụ sở {ten}, địa chỉ {(ht.get('dia_chi') or '').strip() or '……'}, Hội đồng thành viên công ty họp gồm:", can="deu", thut=True)
    tv = gt._thanh_vien_giai_the(du)
    tong = sum(g._gia_tri_von(x) for x in tv)
    tv = tv or ([{"ho_ten": chu_toa}] if chu_toa else [])
    for i, x in enumerate(tv, 1):
        von = g._gia_tri_von(x)
        phan = f" — vốn góp {von:,}".replace(",", ".") + " đồng" if von else ""
        if von and tong:
            phan += f", tỷ lệ {von * 100 / tong:.2f}%".replace(".", ",")
        g._doan(d, f"{i}. {(x.get('ho_ten') or '').upper()}{phan}", sau=2)
    g._doan(d, f"Chủ tọa: {(chu_toa or '……').upper()}. Số thành viên dự họp đại diện …… % vốn điều lệ, đủ điều kiện tiến hành họp.", can="deu")
    g._doan(d, "Nội dung thông qua:", dam=True)
    g._doan(d, f"1. Tạm ngừng kinh doanh {ten} (MST {dn.get('ma_so') or '……'}) kể từ ngày {_chu(tt['tu']) or '……'} đến hết ngày {_chu(tt['den']) or '……'}.", can="deu")
    g._doan(d, f"2. Lý do tạm ngừng: {tt['ly_do']}.", can="deu")
    g._doan(d, f"3. Giao Ông/Bà {(tt['dai_dien'] or '……').upper()} (người đại diện theo pháp luật) thực hiện thủ tục theo quy định.", can="deu")
    g._doan(d, "Biểu quyết: tán thành …… %; không tán thành …… %; không có ý kiến …… %. Cuộc họp kết thúc cùng ngày.", can="deu", sau=10)
    tb = d.add_table(rows=1, cols=2)
    thu_ky = ((du.get("uy_quyen") or {}).get("ho_ten") or "").strip() if du.get("tao_uy_quyen") else ""
    for cell, chuc, ten_k, anh in ((tb.rows[0].cells[0], "Người ghi biên bản", thu_ky, (chu_ky or {}).get("ben_b")),
                                   (tb.rows[0].cells[1], "Chủ tọa", chu_toa, _anh_chu(du, chu_ky))):
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(chuc).bold = True
        g._dong_trong_ky(cell)
        pk = cell.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pk.add_run((ten_k or "……………………").upper()).bold = True
        if ten_k:
            g._gan_chu_ky(pk, anh)
    g._giu_mot_trang(tb, 4)
    return d


def soan_danh_muc(du, ds_file, canh_bao):
    dn, tt = du.get("dn") or {}, thong_tin(du)
    d = docx.Document()
    d.add_heading("HỒ SƠ TẠM NGỪNG KINH DOANH (BẢN NHÁP)", level=1)
    d.add_paragraph(f"Doanh nghiệp: {tt['ten']} — MST: {dn.get('ma_so') or '……'}")
    d.add_paragraph(f"Thời gian tạm ngừng: từ ngày {_chu(tt['tu'])} đến hết ngày {_chu(tt['den'])}. "
                    f"Ngày đến nộp: {_chu(_ngay((du.get('tam_ngung') or {}).get('ngay_nop')))}.")
    d.add_heading("I. Văn bản đã soạn (người có thẩm quyền ký — phần mềm không ký thay)", level=2)
    for t in ds_file:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("II. Cần nhớ", level=2)
    for t in ("Nộp đúng ngày đến nộp đã nhập và chậm nhất 03 ngày làm việc trước ngày tạm ngừng.",
              "Mỗi lần tạm ngừng không quá 12 tháng; tổng thời gian tạm ngừng liên tiếp không quá 24 tháng.",
              "Muốn tạm ngừng tiếp: nộp thông báo mới chậm nhất 03 ngày làm việc trước ngày tiếp tục tạm ngừng.",
              "Khi hết thời hạn tạm ngừng: kiểm tra thủ tục xác nhận tiếp tục kinh doanh theo Nghị định 296/2026/NĐ-CP.",
              "Trước khi tạm ngừng: rà soát nghĩa vụ thuế, bảo hiểm xã hội, hóa đơn và hợp đồng còn hiệu lực."):
        d.add_paragraph(t, style="List Bullet")
    if canh_bao:
        d.add_heading("III. Lưu ý khi soạn", level=2)
        for t in canh_bao:
            d.add_paragraph(t, style="List Bullet")
    return d


def tao_ho_so_tam_ngung(du, chu_ky=None, xuat_pdf=False):
    """Trả (bytes zip, tên file zip, cảnh báo[]). Ngày không đúng quy định -> ValueError, không soạn."""
    du = dict(du)
    du["dn"] = dn = dict(du.get("dn") or {})
    loi, canh_bao = kiem_tra(du)
    if loi:
        raise ValueError("Chưa đúng quy định tạm ngừng kinh doanh: " + " ".join(loi))
    tt = thong_tin(du)
    ma = re.sub(r"\D", "", dn.get("ma_so") or "") or "DN"
    loai = _loai_cty(dn.get("loai_hinh"))
    if not tt["ten"]:
        canh_bao.append("Chưa có tên doanh nghiệp.")
    if not tt["dai_dien"]:
        canh_bao.append("Chưa có tên người đại diện theo pháp luật (mục 1b).")
    if not tt["dien_thoai"] or not tt["email"]:
        canh_bao.append("Chưa đủ số điện thoại / thư điện tử của người đại diện — Thông báo còn để dấu chấm.")
    tep = [(f"1_Thong_bao_tam_ngung_kinh_doanh_{ma}.docx", g._luu_bytes(soan_thong_bao(du, chu_ky)))]
    ds_file = ["Thông báo tạm ngừng kinh doanh — Mẫu số 27 (Thông tư 121/2026/TT-BTC)"]
    if loai != "dntn":
        loai_vb, chu_the, _ = _quyet_dinh_cua(loai)
        ten_file = {"1tv": "Quyet_dinh_chu_so_huu", "2tv": "Quyet_dinh_hoi_dong_thanh_vien", "cp": "Nghi_quyet_hoi_dong_quan_tri"}[loai]
        tep.append((f"2_{ten_file}_tam_ngung_{ma}.docx", g._luu_sach(soan_quyet_dinh(du, chu_ky))))
        ds_file.append(f"{loai_vb.capitalize()} của {chu_the.capitalize()} về việc tạm ngừng kinh doanh")
    if loai == "2tv":
        tep.append((f"3_Bien_ban_hop_hoi_dong_thanh_vien_tam_ngung_{ma}.docx", g._luu_sach(soan_bien_ban(du, chu_ky))))
        ds_file.append("Biên bản họp Hội đồng thành viên về việc tạm ngừng kinh doanh")
        canh_bao.append("Biên bản họp: điền tỷ lệ vốn dự họp và tỷ lệ biểu quyết vào chỗ dấu chấm trước khi ký.")
    if loai == "cp":
        canh_bao.append("Công ty cổ phần: cần kèm Biên bản họp Hội đồng quản trị — phần mềm chưa soạn biên bản này; kiểm tra tên Chủ tịch HĐQT ở phần ký.")
    if du.get("tao_uy_quyen"):
        du_uq = dict(du, dn=dict(dn, ngay_lap=_chu(tt["tb"])))
        tep.append((f"{len(tep) + 1}_Giay_uy_quyen_nop_ho_so_{ma}.docx", g._luu_sach(g.soan_giay_uy_quyen(du_uq, chu_ky))))
        ds_file.append("Giấy ủy quyền nộp hồ sơ và nhận kết quả")
        uq = du.get("uy_quyen") or {}
        for k, nhan in (("ho_ten", "họ tên"), ("ngay_sinh", "ngày sinh"), ("so_giay_to", "số chứng thực/CCCD"), ("ngay_cap", "ngày cấp"), ("noi_cap", "nơi cấp"), ("cho_o", "chỗ ở hiện tại")):
            if not (uq.get(k) or "").strip():
                canh_bao.append(f"Giấy ủy quyền — bên nhận ủy quyền thiếu {nhan}")
    tep.append(("00_Danh_muc_ho_so_tam_ngung.docx", g._luu_bytes(soan_danh_muc(du, ds_file, canh_bao))))
    if chu_ky and any(chu_ky.values()):
        canh_bao.append("Đã gắn chữ ký từ Kho chữ ký (chỉ chữ ký đã được người đó xác nhận đồng ý). Người ký vẫn cần kiểm tra nội dung trước khi nộp.")
    return g.dong_goi_zip(tep, xuat_pdf, canh_bao), f"Ho_so_tam_ngung_kinh_doanh_{ma}.zip", canh_bao
