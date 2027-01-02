# -*- coding: utf-8 -*-
"""Hồ sơ ĐĂNG KÝ THÀNH LẬP CHI NHÁNH (bản NHÁP) — theo 2 bộ hồ sơ thực tế người dùng cung cấp:
  · công ty TNHH một thành viên: Giấy đề nghị (Mẫu số 17, TT 68/2025) + Quyết định của Chủ sở hữu + Giấy ủy quyền;
  · công ty TNHH từ 2 thành viên: thêm Biên bản họp Hội đồng thành viên, Quyết định do HĐTV.
Ngành nghề lấy theo công ty mẹ, người đứng đầu chi nhánh mặc định là giám đốc/người đại diện. Ô chưa có dữ liệu để dấu chấm; KHÔNG ký thay."""
import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

import gpkd_soan as g
import gpkd_chi_nhanh as cn
import gpkd_chuyen_doi as cd
import gpkd_tam_ngung as tn

_CHAM_NGAN = "……"


def _s(d, k):
    return str((d or {}).get(k) or "").strip()


def thong_tin(du):
    """Gom dữ liệu đã nhập + giá trị mặc định theo bộ hồ sơ mẫu."""
    dn, ht, v = du.get("dn") or {}, du.get("hien_tai") or {}, du.get("lap_cn") or {}
    lh = _s(dn, "loai_hinh")
    loai = du.get("lap_cn_loai")                  # màn hình gửi kèm (tính theo loại hình + số thành viên đang hiện)
    if loai not in ("1tv", "2tv", "cp", "dntn"):
        loai = tn._loai_cty(lh) if lh else "2tv"
    ten_dn = _s(dn, "ten").upper()
    giam_doc = _s(ht, "dd_ho_ten")
    nd = {k[3:]: _s(v, k) for k in ("nd_ho_ten", "nd_ngay_sinh", "nd_gioi_tinh", "nd_cccd", "nd_dia_chi", "nd_dien_thoai", "nd_email")}
    nd["ho_ten"] = nd["ho_ten"] or giam_doc
    nd["ngay_sinh"] = g._ngay_dd_mm_yyyy(nd["ngay_sinh"])
    nd["cccd"] = re.sub(r"\s+", "", nd["cccd"])
    dia_chi = ", ".join(x for x in (_s(v, "so_nha"), _s(v, "xa"), _s(v, "tinh")) if x)
    nganh = [x for x in (du.get("lap_cn_nganh") or du.get("ht_nganh") or []) if _s(x, "ma") or _s(x, "ten")]
    nganh = [dict(x) for x in nganh]
    chinh = [x for x in nganh if x.get("chinh")]
    for x in chinh[1:]:                       # chỉ một ngành chính
        x["chinh"] = False
    tv = [x for x in (du.get("lap_cn_tv") or []) if _s(x, "ho_ten")]
    if not tv:
        from gpkd_giai_the import _thanh_vien_giai_the
        tv = _thanh_vien_giai_the(du)
    chu_so_huu = _s(ht, "chu_so_huu")
    chu_toa = chu_so_huu or giam_doc
    khac = [_s(x, "ho_ten") for x in tv if _s(x, "ho_ten").upper() != chu_toa.upper()]
    thu_ky = _s(v, "thu_ky") or (khac[0] if khac else _s(du.get("uy_quyen"), "ho_ten"))
    hach = _s(v, "hach_toan") or ("Độc lập" if loai == "1tv" else "Phụ thuộc")      # đúng theo bộ mẫu của từng loại công ty
    return {
        "loai": loai, "ten_dn": ten_dn, "ma": _s(dn, "ma_so"), "dia_chi_dn": _s(ht, "dia_chi"),
        "ten": (_s(v, "ten") or (f"CHI NHÁNH {ten_dn}" if ten_dn else "")).upper(), "ten_nn": _s(v, "ten_nn"), "ten_vt": _s(v, "ten_vt"),
        "so_nha": _s(v, "so_nha"), "xa": _s(v, "xa"), "tinh": _s(v, "tinh"), "dien_thoai": _s(v, "dien_thoai"), "email": _s(v, "email"),
        "dia_chi": dia_chi, "nganh": nganh, "nd": nd, "dai_dien": giam_doc, "chu_so_huu": chu_so_huu, "chu_toa": chu_toa, "thu_ky": thu_ky, "tv": tv,
        "ngay": g._ngay_dd_mm_yyyy((_s(v, "ngay_hop") if loai == "2tv" else "") or _s(dn, "ngay_lap")),      # ô ngày/giờ họp chỉ có ở công ty từ 2 thành viên
        "gio": _s(v, "gio_hop") or "10 giờ 00 phút",
        "so_qd": _s(v, "so_qd") or _s(dn, "so_vb"), "so_bb": _s(v, "so_bb") or "01",
        "ngay_dl": g._ngay_dd_mm_yyyy(_s(ht, "ngay_dieu_le") or _s(ht, "ngay_cap_gcn")),
        "kt": {k: _s(v, "kt_" + k) for k in ("ho_ten", "ngay_sinh", "gioi_tinh", "cccd", "dien_thoai")},
        "ngay_bat_dau": _s(v, "ngay_bat_dau"), "lao_dong": _s(v, "lao_dong") or "2", "hach_toan": hach,
        "pp_gtgt": _s(v, "pp_gtgt") or "Khấu trừ", "bhxh": _s(v, "bhxh") or "Hàng tháng",
        "bctc": bool(_s(v, "bctc")) and "phụ" not in hach.lower(),
    }


def _anh_dai_dien(du, chu_ky, ten):
    return g._anh_ky_nguoi(du, chu_ky, ten, (chu_ky or {}).get("giam_doc"))


_RONG_COT = (Cm(1.4), Cm(9.2), Cm(2.2), Cm(3.4))       # STT | Tên ngành | Mã ngành | Ngành chính


def _rong(tb, rong):
    """Đặt bề rộng cột cho cả Word lẫn LibreOffice (phải sửa cả lưới cột, không chỉ từng ô)."""
    from docx.oxml.ns import qn
    tb.autofit = False
    for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), rong):
        gc.set(qn("w:w"), str(int(w) // 635))
    for r in tb.rows:
        for c, w in zip(r.cells, rong):
            c.width = w


def _chinh_cot(tb):
    """Bảng ngành: cột tên rộng, chữ canh trái cho dễ đọc."""
    _rong(tb, _RONG_COT)
    for i, r in enumerate(tb.rows):
        for k, c in enumerate(r.cells):
            for p in c.paragraphs:
                p.paragraph_format.first_line_indent = p.paragraph_format.left_indent = 0
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (i and k == 1) else WD_ALIGN_PARAGRAPH.CENTER


def _dau_van_ban(d, du, ngay, so):
    g._bang_quoc_hieu(d, dict(du.get("dn") or {}, ngay_lap=ngay), so)
    _rong(d.tables[-1], (Cm(6), Cm(10)))      # quốc hiệu nằm trên một dòng


# ------------------------------------------------------------------ GIẤY ĐỀ NGHỊ (biểu mẫu chính thức Mẫu số 17)
def _thay_ca_doan(p, text):
    if p is not None:
        g._thay_khoang(p, 0, len(g._van(p)), text)


def _tick(p):
    if p is None:
        return
    for r in p.runs:
        if "□" in r.text or "☐" in r.text:
            r.text = re.sub("[□☐]", "☒", r.text, count=1)
            return


def soan_giay_de_nghi(du, chu_ky=None):
    tt = thong_tin(du)
    d = g.cat_mau(17)
    m = g._Mau(d)
    dn = dict(du.get("dn") or {}, ngay_lap=tt["ngay"])

    def moc(mau, mac_dinh=None):
        i = m.chi_so(mau)
        return mac_dinh if i is None else i

    i1, i2, i3 = moc(r"^1\.\s*Tên chi nhánh"), moc(r"^2\.\s*Địa chỉ chi nhánh"), moc(r"^3\.\s*Ngành, nghề")
    i4, i5, i6 = moc(r"^4\.\s*Người đứng đầu"), moc(r"^5\.\s*Chi nhánh chủ quản"), moc(r"^6\.\s*Thông tin đăng ký thuế")
    i7, i8, i_ck = moc(r"^7\.\s*Thông tin về việc đóng bảo hiểm"), moc(r"^8\."), moc(r"^Doanh nghiệp cam kết")
    g._dien_dau(m, dn, i1)
    # tiêu đề + câu dẫn: chỉ còn "chi nhánh"
    p = m.tim(r"^GIẤY ĐỀ NGHỊ", 0, i1)
    if p is not None:
        k = g._van(p).find("Đăng")
        if k >= 0:
            g._thay_khoang(p, k, len(g._van(p)), "Đăng ký hoạt động chi nhánh")
    p = m.tim(r"^Đăng ký hoạt động chi nhánh/", 0, i1)
    _thay_ca_doan(p, "Đăng ký hoạt động chi nhánh với các nội dung sau:")
    # 1. tên chi nhánh
    m.dien(r"viết bằng tiếng Việt", tt["ten"], i1, i2)
    m.dien(r"viết bằng tiếng nước ngoài", tt["ten_nn"], i1, i2)
    m.dien(r"viết tắt", tt["ten_vt"], i1, i2)
    # 2. địa chỉ
    m.dien(r"Số nhà/phòng, ngách/hẻm, ngõ/kiệt, đường/phố/đại lộ, tổ/xóm/ấp/thôn", tt["so_nha"], i2, i3)
    m.dien(r"Xã/Phường/Đặc khu", tt["xa"], i2, i3)
    m.dien(r"Tỉnh/Thành phố trực thuộc trung ương", tt["tinh"], i2, i3)
    m.dien(r"Điện thoại \(nếu có\)", tt["dien_thoai"], i2, i3)
    m.dien(r"Thư điện tử \(nếu có\)", tt["email"], i2, i3)
    # 3. ngành, nghề
    for k in range(i3, i4):
        if g._chu(m.ch[k]).startswith("STT") and tt["nganh"]:
            tb = m.bang(k)
            g._dien_bang_nganh(tb, tt["nganh"], ["ten", "ma", "chinh"])
            _chinh_cot(tb)
            break
    _thay_ca_doan(m.tim(r"^a\)\s*Ngành, nghề kinh doanh", i3, i4), "Ngành, nghề kinh doanh:")
    i_nd = m.chi_so(r"^b\)\s*Nội dung hoạt động", i3)
    # 4. người đứng đầu
    nd = dict(g._chuan_dia_chi({"dia_chi": tt["nd"]["dia_chi"]}), **{k: v for k, v in tt["nd"].items() if k != "dia_chi"})
    cd._dien_nguoi(m, nd, i4, i5, r"Họ, chữ đệm và tên")
    # 6. thuế
    thue = {"kt_" + k: v for k, v in tt["kt"].items()}
    thue.update(ngay_bat_dau=tt["ngay_bat_dau"], hach_toan=tt["hach_toan"], nam_tu="01/01", nam_den="31/12", lao_dong=tt["lao_dong"], pp_gtgt=tt["pp_gtgt"])
    g._dien_thong_tin_thue(m, {"thue": thue}, (i6, i7))
    ps = m.doan(i6, i7)
    if tt["bctc"]:
        _tick(next((p for p in ps if g._van(p).strip().startswith("Có báo cáo tài chính hợp nhất")), None))
    i_bot = next((k for k, p in enumerate(ps) if "BOT" in g._van(p)), None)
    if i_bot is not None:      # chi nhánh mới: không phải dự án BOT…
        _tick(next((p for p in ps[i_bot:i_bot + 5] if g._van(p).strip().startswith("Không")), None))
    # 7. bảo hiểm xã hội
    so = re.search(r"\d+", tt["bhxh"])
    nhan = {"3": "03 tháng", "6": "06 tháng"}.get(str(int(so.group(0))) if so else "", "Hàng tháng")
    for p in m.doan(i7, i8):
        t = g._van(p)
        if nhan in t and ("□" in t or "☐" in t):
            _tick(p)
            break
    # bỏ phần không dùng cho chi nhánh, đánh lại số mục như bộ mẫu
    for i, moi in ((i6, "5."), (i7, "6.")):
        if i is not None and i < len(m.ch):
            for p in m.doan(i, i + 1):
                if re.match(r"^\s*[67]\.", g._van(p)):
                    g._thay_khoang(p, g._van(p).index(g._van(p).strip()[0]), g._van(p).index(".") + 1, moi)
                    break
    m.xoa_phan(i8, i_ck)
    m.xoa_phan(i5, i6)
    if i_nd is not None:
        m.xoa_phan(i_nd, i4)
    # chữ ký
    if tt["dai_dien"]:
        for tb in d.tables:
            c = next((c for r in tb.rows for c in r.cells if "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT CỦA DOANH NGHIỆP" in c.text), None)
            if c is not None:
                g._khoi_ky(c, "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT\nCỦA DOANH NGHIỆP", tt["dai_dien"], _anh_dai_dien(du, chu_ky, tt["dai_dien"]))
                g._giu_mot_trang(tb)
                break
    g._lam_sach_mau(m)
    cn._don_gian_ten_don_vi(d, "chi_nhanh")
    for p in cn._moi_doan(d):
        t = g._van(p)
        if t.startswith("- chi nhánh"):       # đầu câu viết hoa
            g._thay_khoang(p, 2, 3, "C")
        elif (dn.get("co_quan") or "").strip() and t.startswith("Kính gửi:"):
            _thay_ca_doan(p, f"Kính gửi: {dn['co_quan'].strip()}")
    cn._bo_ngat_trang_mau(d)
    cn._bo_trang_trang_cuoi(d)
    return d


# ------------------------------------------------------------------ nội dung chi nhánh dùng chung cho Quyết định + Biên bản
def _bang_nganh(d, ds):
    tb = d.add_table(rows=1, cols=4)
    tb.style = "Table Grid"
    for c, t in zip(tb.rows[0].cells, ("STT", "Tên ngành", "Mã ngành", "Ngành, nghề kinh doanh chính (đánh dấu X)")):
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraphs[0].add_run(t).bold = True
    for i, x in enumerate(ds or [{}], 1):
        cs = tb.add_row().cells
        cs[0].paragraphs[0].add_run(str(i) if ds else "")
        cs[1].paragraphs[0].add_run(_s(x, "ten"))
        ct = _s(x, "chi_tiet")
        if ct:
            cs[1].add_paragraph().add_run(ct if re.match(r"(?i)chi tiết\s*:", ct) else "Chi tiết: " + ct).italic = True
        cs[2].paragraphs[0].add_run(_s(x, "ma"))
        cs[3].paragraphs[0].add_run("X" if x.get("chinh") else "")
    _chinh_cot(tb)
    return tb


def _noi_dung_chi_nhanh(d, tt):
    nd = tt["nd"]
    g._doan(d, f"1. Tên chi nhánh viết bằng tiếng Việt: {tt['ten'] or _CHAM_NGAN}", thut=True, can="deu", sau=2)
    g._doan(d, f"Tên chi nhánh viết bằng tiếng nước ngoài (nếu có): {tt['ten_nn']}", sau=2)
    g._doan(d, f"Tên chi nhánh viết tắt (nếu có): {tt['ten_vt']}", sau=2)
    g._doan(d, f"2. Địa chỉ chi nhánh: {tt['dia_chi'] or _CHAM_NGAN}", thut=True, sau=2)
    g._doan(d, "3. Ngành, nghề kinh doanh của chi nhánh:", thut=True, sau=4)
    _bang_nganh(d, tt["nganh"])
    g._doan(d, "4. Thông tin người đứng đầu chi nhánh:", thut=True, sau=2).paragraph_format.space_before = Pt(6)
    p = g._doan(d, "Họ, chữ đệm và tên ", sau=2)
    p.add_run("(ghi bằng chữ in hoa)").italic = True
    p.add_run(f": {nd['ho_ten'].upper() or _CHAM_NGAN}")
    g._doan(d, f"Ngày, tháng, năm sinh: {nd['ngay_sinh'] or _CHAM_NGAN}", sau=2)
    g._doan(d, f"Giới tính: {nd['gioi_tinh'] or _CHAM_NGAN}", sau=2)
    g._doan(d, f"Số định danh cá nhân: {nd['cccd'] or _CHAM_NGAN}", sau=2)
    g._doan(d, f"Địa chỉ liên lạc: {nd['dia_chi'] or _CHAM_NGAN}", sau=2)
    g._doan(d, f"Điện thoại (nếu có): {nd['dien_thoai']}        Thư điện tử (nếu có): {nd['email']}", sau=2)
    p = g._doan(d, "Trường hợp không có số định danh cá nhân hoặc việc kết nối giữa Cơ sở dữ liệu quốc gia về đăng ký doanh nghiệp với Cơ sở dữ liệu "
                   "quốc gia về dân cư bị gián đoạn thì đề nghị kê khai các thông tin cá nhân dưới đây:", nghieng=True, can="deu", sau=2)
    for r in p.runs:
        r.font.size = Pt(11)
    kt = d.add_table(rows=1, cols=1)
    kt.style = "Table Grid"
    c = kt.rows[0].cells[0]
    c.paragraphs[0].add_run("Dân tộc:                    Quốc tịch:")
    for t in ("Số Hộ chiếu (đối với cá nhân Việt Nam không có số định danh cá nhân)/Số Hộ chiếu nước ngoài hoặc giấy tờ có giá trị thay thế hộ chiếu "
              "nước ngoài (đối với cá nhân là người nước ngoài):", "Ngày cấp:              Nơi cấp:", "Nơi thường trú:"):
        c.add_paragraph(t)


# ------------------------------------------------------------------ QUYẾT ĐỊNH
def _dieu(d, so, noi_dung):
    p = g._doan(d, "", can="deu", sau=4)
    r = p.add_run(f"Điều {so}")
    r.bold = r.underline = True
    p.add_run(f": {noi_dung}")
    return p


def soan_quyet_dinh(du, chu_ky=None):
    tt = thong_tin(du)
    mot = tt["loai"] == "1tv"
    d = g._van_ban_moi()
    _dau_van_ban(d, du, tt["ngay"], tt["so_qd"])
    g._doan(d, "QUYẾT ĐỊNH", dam=True, can="giua", sau=0)
    g._doan(d, "Về việc đăng ký hoạt động chi nhánh", dam=True, can="giua", sau=8)
    g._doan(d, "CHỦ SỞ HỮU" if mot else "HỘI ĐỒNG THÀNH VIÊN", dam=True, can="giua", sau=8)
    ten = tt["ten_dn"] or _CHAM_NGAN
    ngay_dl = tt["ngay_dl"] or _CHAM_NGAN
    if mot:
        g._doan(d, f"- Căn cứ Điều lệ {ten} đã được thông qua ngày {ngay_dl};", can="deu", sau=0)
        g._doan(d, "- Căn cứ nhu cầu hoạt động của công ty.", sau=8)
    else:
        g._doan(d, f"- Căn cứ Điều lệ {ten} đã được các thành viên thông qua ngày {ngay_dl};", can="deu", sau=0)
        g._doan(d, f"- Căn cứ Biên bản họp Hội đồng thành viên thông qua ngày {tt['ngay'] or _CHAM_NGAN} về việc thành lập chi nhánh và bổ nhiệm "
                   "người đứng đầu chi nhánh của công ty.", can="deu", sau=8)
    g._doan(d, "QUYẾT ĐỊNH", dam=True, can="giua", sau=0)
    g._doan(d, "ĐĂNG KÝ THÀNH LẬP CHI NHÁNH", dam=True, can="giua", sau=8)
    _dieu(d, 1, "Thành lập chi nhánh của công ty:")
    _noi_dung_chi_nhanh(d, tt)
    g._doan(d, "", sau=0)
    _dieu(d, 2, f"Ông/Bà {(tt['dai_dien'] or _CHAM_NGAN).upper()} (người đại diện theo pháp luật) có trách nhiệm tiến hành các thủ tục đăng ký "
                "doanh nghiệp theo quy định của pháp luật.")
    _dieu(d, 3, "Người đại diện theo pháp luật của công ty, người đứng đầu chi nhánh công ty có trách nhiệm thi hành Quyết định này.")
    _dieu(d, 4, "Quyết định này có hiệu lực kể từ ngày ký.")
    tk = d.add_table(rows=1, cols=2)
    a, b = tk.rows[0].cells
    _rong(tk, (Cm(6.5), Cm(9.5)))
    r = a.paragraphs[0].add_run("Nơi nhận:")
    r.bold = r.italic = True
    for t in ("- Như Điều 3 (để thực hiện);", "- Phòng ĐKKD (để đăng ký);", "- Lưu."):
        a.add_paragraph(t)
    ky_ten = tt["chu_toa"]
    so_cccd = re.sub(r"\D", "", _s(du.get("hien_tai"), "chu_so_huu_cccd"))
    anh = g._anh_ky_nguoi(du, chu_ky, ky_ten, (chu_ky or {}).get("cccd:" + so_cccd) if len(so_cccd) >= 9 else None,
                          (chu_ky or {}).get("chu_so_huu")) if ky_ten else None
    g._khoi_ky(b, "CHỦ SỞ HỮU" if mot else "TM. Hội đồng thành viên\nCHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN", ky_ten, anh)
    g._giu_mot_trang(tk, 4)
    return d


# ------------------------------------------------------------------ BIÊN BẢN HỌP HĐTV
def soan_bien_ban(du, chu_ky=None):
    tt = thong_tin(du)
    d = g._van_ban_moi()
    _dau_van_ban(d, du, tt["ngay"], tt["so_bb"])
    g._doan(d, "BIÊN BẢN HỌP HỘI ĐỒNG THÀNH VIÊN", dam=True, can="giua", sau=0)
    g._doan(d, "Về việc thành lập chi nhánh", dam=True, can="giua", sau=8)
    dia_chi = tt["dia_chi_dn"] or _CHAM_NGAN
    g._doan(d, f"{tt['ten_dn'] or _CHAM_NGAN}, mã số doanh nghiệp: {tt['ma'] or _CHAM_NGAN}, địa chỉ trụ sở chính: {dia_chi} tiến hành họp "
               "Hội đồng thành viên về việc thành lập chi nhánh theo chương trình như sau:", thut=True, can="deu", sau=4)
    g._doan(d, f"- Thời gian bắt đầu: vào lúc {tt['gio']}, ngày {tt['ngay'] or _CHAM_NGAN}", sau=2)
    g._doan(d, f"- Địa điểm họp: {dia_chi}", can="deu", sau=2)
    g._doan(d, "- Thành phần tham dự:", sau=2)
    chu_toa, thu_ky = tt["chu_toa"], tt["thu_ky"]
    tv = sorted(tt["tv"], key=lambda x: 0 if _s(x, "ho_ten").upper() == chu_toa.upper() else 1) or ([{"ho_ten": chu_toa}] if chu_toa else [])
    tong = sum(g._gia_tri_von(x) for x in tv)
    tb = d.add_table(rows=0, cols=2)
    for x in tv:
        ten_tv = _s(x, "ho_ten").upper()
        von = g._gia_tri_von(x)
        pct = f"{von * 100 / tong:.3f}".replace(".", ",") if (von and tong) else _CHAM_NGAN
        vai = "– Chủ tịch hội đồng thành viên – Chủ tọa cuộc họp sở hữu" if ten_tv == chu_toa.upper() else "– Thành viên góp vốn sở hữu"
        cs = tb.add_row().cells
        cs[0].paragraphs[0].add_run(ten_tv)
        cs[1].paragraphs[0].add_run(f"{vai} {(f'{von:,}'.replace(',', '.') if von else _CHAM_NGAN)}VND chiếm tỷ lệ {pct} % vốn điều lệ. "
                                    f"Giấy chứng nhận phần vốn góp số 01, Cấp ngày {g._ngay_dd_mm_yyyy(x.get('thoi_han')) or _CHAM_NGAN}")
    cs = tb.add_row().cells
    cs[0].paragraphs[0].add_run((thu_ky or _CHAM_NGAN).upper())
    cs[1].paragraphs[0].add_run("– Người ghi biên bản họp")
    _rong(tb, (Cm(5), Cm(11)))
    g._doan(d, "- Vắng mặt: 0", sau=2)
    g._doan(d, f"Ông/Bà {(chu_toa or _CHAM_NGAN).upper()} (chủ tọa cuộc họp) tuyên bố số thành viên dự họp đạt 100% vốn điều lệ đủ điều kiện tiến hành "
               "họp hội đồng thành viên.", thut=True, can="deu", sau=4)
    g._doan(d, "A. Nội dung cuộc họp:", dam=True, sau=2)
    g._doan(d, "Hội đồng thành viên lấy ý kiến của các thành viên dự họp về việc: Thành lập chi nhánh của công ty:", thut=True, can="deu", sau=4)
    _noi_dung_chi_nhanh(d, tt)
    g._doan(d, "", sau=0)
    p = g._doan(d, "B. Ý kiến phát biểu của thành viên dự họp: ", dam=True, can="deu", sau=4)
    p.add_run("Hoàn toàn đồng ý với việc thành lập chi nhánh tại mục A nêu trên.").bold = False
    n = len(tv) or _CHAM_NGAN
    g._doan(d, "C. Biểu quyết:", dam=True, sau=2)
    for t in (f"- Tổng số phiếu biểu quyết hợp lệ: {n} phiếu", "- Tổng số phiếu biểu quyết không hợp lệ: 0 phiếu",
              f"- Số phiếu tán thành: {n} phiếu/{n} phiếu, đạt tỷ lệ 100% trên tổng số phiếu biểu quyết của thành viên dự họp",
              "- Số phiếu không tán thành: 0 phiếu", "- Không có ý kiến: 0 phiếu"):
        g._doan(d, t, sau=0)
    g._doan(d, "D. Hội đồng thành viên quyết định", dam=True, sau=2)
    g._doan(d, "- Thông qua việc thành lập chi nhánh tại mục A nêu trên với 100% tổng số phiếu biểu quyết tán thành.", can="deu", sau=0)
    g._doan(d, f"- Giao cho ông/bà {(tt['dai_dien'] or _CHAM_NGAN).upper()} tiến hành các thủ tục cần thiết theo quy định của pháp luật.", can="deu", sau=2)
    g._doan(d, "Cuộc họp kết thúc cùng ngày.", sau=6)
    tk = d.add_table(rows=1, cols=2)
    for cell, tieu_de, ten in ((tk.rows[0].cells[0], "Chủ tọa cuộc họp", chu_toa), (tk.rows[0].cells[1], "Thư ký", thu_ky)):
        x = next((x for x in tv if _s(x, "ho_ten").upper() == (ten or "").upper()), {"ho_ten": ten})
        if tieu_de == "Chủ tọa cuộc họp" and not _s(x, "cccd"):
            x = dict(x, cccd=_s(du.get("hien_tai"), "chu_so_huu_cccd"))
        anh = g._anh_nguoi(du, chu_ky, x) if ten else None
        if not anh and ten and ten.upper() == _s(du.get("uy_quyen"), "ho_ten").upper():
            anh = (chu_ky or {}).get("ben_b")
        g._khoi_ky(cell, tieu_de, ten, anh)
    g._giu_mot_trang(tk, 5)
    return d


# ------------------------------------------------------------------ GÓI HỒ SƠ
def _canh_bao(du, tt):
    cb = []
    if not tt["ten_dn"]:
        cb.append("Chưa có tên doanh nghiệp.")
    if not tt["ma"]:
        cb.append("Chưa có mã số doanh nghiệp/MST.")
    if not (tt["so_nha"] and tt["xa"] and tt["tinh"]):
        cb.append("Địa chỉ chi nhánh chưa đủ (số nhà/đường, xã/phường, tỉnh/thành phố).")
    nd = tt["nd"]
    thieu = [n for k, n in (("ho_ten", "họ tên"), ("ngay_sinh", "ngày sinh"), ("gioi_tinh", "giới tính"), ("cccd", "số CCCD"), ("dia_chi", "địa chỉ liên lạc")) if not nd[k]]
    if thieu:
        cb.append("Người đứng đầu chi nhánh còn thiếu: " + ", ".join(thieu) + " — hồ sơ để dấu chấm.")
    if not tt["dai_dien"]:
        cb.append("Chưa có tên người đại diện theo pháp luật (mục 1b).")
    if not tt["nganh"]:
        cb.append("Chưa có ngành, nghề — gom hồ sơ công ty mẹ (tab Lấy thông tin GPKD) hoặc thêm ngành ở mục thành lập chi nhánh.")
    else:
        if not any(x.get("chinh") for x in tt["nganh"]):
            cb.append("Chưa đánh dấu ngành, nghề kinh doanh chính của chi nhánh.")
        cu = [_s(x, "ma") for x in tt["nganh"] if x.get("mau")]
        if cu:
            cb.append("Mã ngành " + ", ".join(cu) + " của công ty mẹ đang theo danh mục cũ (QĐ 27/2018) — kiểm tra, đổi sang mã QĐ 36/2025 trước khi nộp.")
    if tt["loai"] in ("1tv", "2tv") and not tt["ngay_dl"]:
        cb.append("Chưa có ngày thông qua Điều lệ — Quyết định để dấu chấm.")
    if tt["loai"] == "2tv":
        if len(tt["tv"]) < 2:
            cb.append("Công ty từ 2 thành viên nhưng danh sách thành viên dự họp chưa đủ — thêm thành viên ở mục thành lập chi nhánh.")
        elif any(not g._gia_tri_von(x) for x in tt["tv"]):
            cb.append("Có thành viên chưa nhập phần vốn góp — Biên bản để dấu chấm.")
    if tt["loai"] not in ("1tv", "2tv"):
        cb.append("Chỉ có bộ mẫu cho công ty TNHH (1 thành viên và từ 2 thành viên): loại hình này chỉ soạn Giấy đề nghị, chưa soạn Quyết định/Biên bản.")
    if not _s(du.get("dn"), "loai_hinh") and not du.get("lap_cn_loai"):
        cb.append("Chưa có loại hình doanh nghiệp — đang soạn theo công ty TNHH từ 2 thành viên.")
    return cb


def soan_danh_muc(tt, ds_file, canh_bao):
    import docx
    d = docx.Document()
    d.add_heading("HỒ SƠ ĐĂNG KÝ THÀNH LẬP CHI NHÁNH (BẢN NHÁP)", level=1)
    d.add_paragraph(f"Doanh nghiệp: {tt['ten_dn'] or _CHAM_NGAN} — MST: {tt['ma'] or _CHAM_NGAN}")
    d.add_paragraph(f"Chi nhánh: {tt['ten'] or _CHAM_NGAN} — {tt['dia_chi'] or _CHAM_NGAN}")
    d.add_heading("I. Văn bản đã soạn (người có thẩm quyền ký — phần mềm không ký thay)", level=2)
    for t in ds_file:
        d.add_paragraph(t, style="List Bullet")
    if canh_bao:
        d.add_heading("II. Lưu ý khi soạn", level=2)
        for t in canh_bao:
            d.add_paragraph(t, style="List Bullet")
    return d


def tao_ho_so_lap_cn(du, chu_ky=None, xuat_pdf=False):
    """Trả (bytes zip, tên file zip, cảnh báo[])."""
    du = dict(du)
    du["dn"] = dict(du.get("dn") or {})
    tt = thong_tin(du)
    du["dn"]["ngay_lap"] = tt["ngay"]
    canh_bao = _canh_bao(du, tt)
    ma = re.sub(r"\D", "", tt["ma"]) or "DN"
    tep = [(f"1_Giay_de_nghi_dang_ky_hoat_dong_chi_nhanh_{ma}.docx", g._luu_bytes(soan_giay_de_nghi(du, chu_ky)))]
    ds_file = ["Giấy đề nghị đăng ký hoạt động chi nhánh — Mẫu số 17 (Thông tư 68/2025/TT-BTC)"]
    if tt["loai"] in ("1tv", "2tv"):
        mot = tt["loai"] == "1tv"
        ten_file = "Quyet_dinh_chu_so_huu" if mot else "Quyet_dinh_hoi_dong_thanh_vien"
        tep.append((f"2_{ten_file}_thanh_lap_chi_nhanh_{ma}.docx", g._luu_sach(soan_quyet_dinh(du, chu_ky))))
        ds_file.append("Quyết định của " + ("Chủ sở hữu" if mot else "Hội đồng thành viên") + " về việc đăng ký hoạt động chi nhánh")
    if tt["loai"] == "2tv":
        tep.append((f"3_Bien_ban_hop_hoi_dong_thanh_vien_thanh_lap_chi_nhanh_{ma}.docx", g._luu_sach(soan_bien_ban(du, chu_ky))))
        ds_file.append("Biên bản họp Hội đồng thành viên về việc thành lập chi nhánh")
    if du.get("tao_uy_quyen"):
        tep.append((f"{len(tep) + 1}_Giay_uy_quyen_nop_ho_so_{ma}.docx", g._luu_sach(g.soan_giay_uy_quyen(du, chu_ky))))
        ds_file.append("Giấy ủy quyền nộp hồ sơ và nhận kết quả")
        uq = du.get("uy_quyen") or {}
        for k, nhan in (("ho_ten", "họ tên"), ("ngay_sinh", "ngày sinh"), ("so_giay_to", "số chứng thực/CCCD"), ("ngay_cap", "ngày cấp"), ("noi_cap", "nơi cấp"), ("cho_o", "chỗ ở hiện tại")):
            if not _s(uq, k):
                canh_bao.append(f"Giấy ủy quyền — bên nhận ủy quyền thiếu {nhan}")
    khac = set(du.get("loai") or []) - {"lap_cn"}
    if khac:
        canh_bao.append("Mục “Đăng ký thành lập chi nhánh” soạn riêng: các mục khác đang tick chưa được soạn — bỏ tick mục này rồi soạn lại.")
    tep.append(("00_Danh_muc_ho_so_thanh_lap_chi_nhanh.docx", g._luu_bytes(soan_danh_muc(tt, ds_file, canh_bao))))
    if chu_ky and any(chu_ky.values()):
        canh_bao.append("Đã gắn chữ ký từ Kho chữ ký (chỉ chữ ký đã được người đó xác nhận đồng ý). Người ký vẫn cần kiểm tra nội dung trước khi nộp.")
    return g.dong_goi_zip(tep, xuat_pdf, canh_bao), f"Ho_so_thanh_lap_chi_nhanh_{ma}.zip", canh_bao
