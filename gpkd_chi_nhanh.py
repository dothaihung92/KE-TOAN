# -*- coding: utf-8 -*-
"""Hồ sơ thay đổi nội dung đăng ký hoạt động CHI NHÁNH / VĂN PHÒNG ĐẠI DIỆN / ĐỊA ĐIỂM KINH DOANH (bản NHÁP) — Mẫu số 19 (Thông tư 68/2025/TT-BTC).
Chỉ điền thông tin người dùng đã nhập/đã gom; ô thiếu giữ dấu chấm; KHÔNG ký thay (chữ ký chỉ gắn từ Kho chữ ký khi người đó đã đồng ý)."""
import re
import docx
from docx.oxml.ns import qn

import gpkd_soan as g
import gpkd_chuyen_doi as cd

TEN_DON_VI = {"chi_nhanh": "chi nhánh", "vpdd": "văn phòng đại diện", "ddkd": "địa điểm kinh doanh"}
LOAI_THAY_DOI_CN = {"tiep_tuc": "Đăng ký hoạt động trở lại / tiếp tục kinh doanh trước thời hạn đã thông báo (Mẫu số 27)", "ten": "Thay đổi tên", "dia_chi": "Thay đổi địa chỉ", "nganh": "Thay đổi ngành, nghề kinh doanh / nội dung hoạt động",
                    "dai_dien": "Thay đổi người đứng đầu", "thue": "Thay đổi thông tin đăng ký thuế", "bo_sung": "Bổ sung, cập nhật thông tin đăng ký hoạt động (mục B)"}
_MARKER = [("A", r"^A\.\s*ĐĂNG KÝ THAY ĐỔI NỘI DUNG"), ("TEN", r"^ĐĂNG KÝ THAY ĐỔI TÊN"), ("DIA_CHI", r"^ĐĂNG KÝ THAY ĐỔI ĐỊA CHỈ"),
           ("NGANH", r"^ĐĂNG KÝ THAY ĐỔI NGÀNH, NGHỀ"), ("NGUOI", r"^ĐĂNG KÝ THAY ĐỔI NGƯỜI ĐỨNG ĐẦU"), ("CHU_QUAN", r"^ĐĂNG KÝ THAY ĐỔI CHI NHÁNH CHỦ QUẢN"),
           ("THUE", r"^ĐĂNG KÝ THAY ĐỔI THÔNG TIN ĐĂNG KÝ THUẾ"), ("B", r"^B\.\s*BỔ SUNG"), ("C", r"^C\.\s*ĐỀ NGHỊ HIỆU ĐÍNH"),
           ("KET", r"^Doanh nghiệp cam kết hoàn toàn chịu trách nhiệm")]
_GIU = {"ten": "TEN", "dia_chi": "DIA_CHI", "nganh": "NGANH", "dai_dien": "NGUOI", "thue": "THUE", "bo_sung": "B"}
_CHUNG = re.compile(r"chi\s+nhánh/\s*văn\s+phòng\s+đại\s+diện/\s*địa\s+điểm\s+kinh\s+doanh", re.I)
_CHUNG2 = re.compile(r"chi\s+nhánh/\s*văn\s+phòng\s+đại\s+diện", re.I)


def _don_gian_ten_don_vi(d, loai):
    """Đổi cụm 'chi nhánh/văn phòng đại diện/địa điểm kinh doanh' trong biểu mẫu thành đúng loại đơn vị đang làm hồ sơ."""
    ten = TEN_DON_VI[loai]
    for p in _moi_doan(d):
        for _ in range(6):
            t = g._van(p)
            m = _CHUNG.search(t) or _CHUNG2.search(t)
            if not m:
                break
            viet = ten.upper() if m.group(0).isupper() else ten
            g._thay_khoang(p, m.start(), m.end(), viet)


def _moi_doan(d):
    from docx.text.paragraph import Paragraph
    kq = [Paragraph(p, d._body) for p in d.element.body.iter(qn("w:p"))]
    return kq


def soan_mau19(du, chu_ky=None):
    d = g.cat_mau(19)
    m = g._Mau(d)
    loai = set(du.get("loai") or [])
    dn = du.get("dn") or {}
    cn = du.get("cn") or {}
    kieu = cn.get("kieu") if cn.get("kieu") in TEN_DON_VI else "chi_nhanh"
    mk = {}
    for ten, mau in _MARKER:
        i = m.chi_so(mau)
        if i is not None:
            mk[ten] = i
    thu_tu = sorted(mk.items(), key=lambda kv: kv[1])
    cac = {t: (i, (thu_tu[k + 1][1] if k + 1 < len(thu_tu) else len(m.ch))) for k, (t, i) in enumerate(thu_tu)}
    dau_a = mk.get("A", len(m.ch))
    # ---- phần đầu: doanh nghiệp + đơn vị trực thuộc
    g._dien_dau(m, dn, dau_a)
    m.dien(r"Tên chi nhánh/văn phòng đại diện/địa điểm kinh doanh \(ghi bằng chữ in hoa\)", (cn.get("ten") or "").upper(), 0, dau_a)
    p = m.tim(r"Mã số chi nhánh/văn phòng đại diện/địa điểm kinh doanh hoặc mã số thuế", 0, dau_a)
    if p is not None and (cn.get("ma_so") or "").strip():
        t = g._van(p)
        k = t.index(":") + 1 if ":" in t else len(t)
        g._thay_khoang(p, k, len(t), " " + cn["ma_so"].strip())           # dòng có 2 nhóm dấu chấm -> thay cả cụm bằng mã số
    # ---- các mục thay đổi
    if "ten" in loai and "TEN" in cac:
        t = du.get("ten") or {}
        lo, hi = cac["TEN"]
        for nhan, k in ((r"viết bằng tiếng Việt sau khi thay đổi", "viet"), (r"viết bằng tiếng nước ngoài sau khi thay đổi", "nuoc_ngoai"), (r"viết tắt sau khi thay đổi", "viet_tat")):
            v = (t.get(k) or "").strip()
            if v:
                m.dien(nhan, v.upper() if k == "viet" else v, lo, hi)
    if "dia_chi" in loai and "DIA_CHI" in cac:
        a = du.get("dia_chi") or {}
        lo, hi = cac["DIA_CHI"]
        m.dien(r"Số nhà/phòng, ngách/hẻm, ngõ/kiệt, đường/phố/đại lộ, tổ/xóm/ấp/thôn", a.get("so_nha"), lo, hi)
        m.dien(r"Xã/Phường/Đặc khu", a.get("xa"), lo, hi)
        m.dien(r"Tỉnh/Thành phố trực thuộc trung ương", a.get("tinh"), lo, hi)
        m.dien(r"Điện thoại \(nếu có\)", a.get("dien_thoai"), lo, hi)
        m.dien(r"Số fax \(nếu có\)", a.get("fax"), lo, hi)
        m.dien(r"Thư điện tử \(nếu có\)", a.get("email"), lo, hi)
        m.dien(r"Website \(nếu có\)", a.get("website"), lo, hi)
    if "nganh" in loai and "NGANH" in cac:
        lo, hi = cac["NGANH"]
        i_ng = m.chi_so(r"^Ngành, nghề kinh doanh sau khi thay đổi", lo)
        i_nd = m.chi_so(r"^Nội dung hoạt động sau khi thay đổi", lo)
        ds = [x for x in ((du.get("nganh") or {}).get("ds") or []) if (x.get("ten") or x.get("ma"))]
        if kieu == "vpdd":
            if i_ng is not None and i_nd is not None and i_ng < i_nd:
                m.xoa_phan(i_ng, i_nd)                            # văn phòng đại diện: bỏ bảng ngành, chỉ ghi nội dung hoạt động
            nd = str((du.get("nganh") or {}).get("noi_dung") or "").strip()
            if nd:
                for c in m.ch[(i_nd or 0):hi]:
                    if c.getparent() is not None and c.tag == qn("w:p") and re.fullmatch(r"[…\.\s]+", g._chu(c) or ""):
                        from docx.text.paragraph import Paragraph
                        ps = Paragraph(c, d._body)
                        g._thay_khoang(ps, 0, len(g._van(ps)), nd) if ps.runs else ps.add_run(nd)
                        break
        else:
            if i_nd is not None:
                j = next((k for k in range(i_nd + 1, hi) if m.ch[k].tag == qn("w:p") and re.fullmatch(r"[…\.\s]+", g._chu(m.ch[k]) or "")), i_nd)
                m.xoa_phan(i_nd, j + 1)                           # chi nhánh/địa điểm: bỏ phần "Nội dung hoạt động" (chỉ dùng cho văn phòng đại diện)
            if i_ng is not None and ds:
                for k in range(i_ng + 1, min(len(m.ch), i_ng + 4)):
                    if m.ch[k].tag == qn("w:tbl"):
                        g._dien_bang_nganh(m.bang(k), ds, ["ten", "ma", "chinh"])
                        break
    if "dai_dien" in loai and "NGUOI" in cac:
        lo, hi = cac["NGUOI"]
        n = g._chuan_dia_chi((du.get("dai_dien") or [{}])[0])
        cd._dien_nguoi(m, n, lo, hi, r"Họ, chữ đệm và tên")
        if (n.get("ho_ten") or "").strip():
            p = m.tim(r"^Dân tộc", lo, hi)
            if p is not None:
                g.dien_cham(p, r"Dân tộc", (n.get("dan_toc") or "Kinh").strip())
                g.dien_cham(p, r"Quốc tịch", (n.get("quoc_tich") or "Việt Nam").strip())
    if "thue" in loai and "THUE" in cac:
        g._dien_thong_tin_thue(m, du, cac["THUE"])
    if "bo_sung" in loai and "B" in cac:
        lo, hi = cac["B"]
        trong = [c for c in m.ch[lo:hi] if c.tag == qn("w:p") and re.fullmatch(r"[…\.\s]+", g._chu(c) or "")]
        dong = [x.strip() for x in re.split(r"[\n;]+", str((du.get("bo_sung") or {}).get("noi_dung") or "")) if x.strip()]
        from docx.text.paragraph import Paragraph
        dong_cn = g._dong_cap_nhat(du, chi_dai_dien=True) if trong else []      # mục B: "Cập nhật địa chỉ trụ sở chính (theo đơn vị hành chính mới)" + "Cập nhật thông tin đại diện pháp luật"
        if dong_cn:
            g._chen_cap_nhat_muc_b(trong[0], dong_cn)
            if not dong:                                                       # chỉ có phần cập nhật: bỏ các dòng chấm của mục B
                for c in trong:
                    c.getparent().remove(c)
                trong = []
        for c, t in zip(trong, dong):
            ps = Paragraph(c, d._body)
            g._thay_khoang(ps, 0, len(g._van(ps)), t) if ps.runs else ps.add_run(t)
        if dong:
            for c in trong[len(dong):]:                                        # dòng chấm còn thừa sau khi đã điền: bỏ cho gọn
                if c.getparent() is not None:
                    c.getparent().remove(c)
    # ---- bỏ phần không dùng
    giu = {_GIU[k] for k in loai if k in _GIU}
    con_lai = {"A", "KET"} | giu
    for ten, (lo, hi) in sorted(cac.items(), key=lambda kv: -kv[1][0]):
        if ten not in con_lai:
            m.xoa_phan(lo, hi)
    cd._xoa_den_truoc(m, r"^Chi nhánh chủ quản \(chỉ kê khai", r"^A\.\s*ĐĂNG KÝ THAY ĐỔI NỘI DUNG")      # chi nhánh chủ quản chỉ dùng cho địa điểm kinh doanh trực thuộc chi nhánh (chưa hỗ trợ)
    # ---- chữ ký: người đại diện theo pháp luật của doanh nghiệp (không ký thay; ảnh chỉ khi trong Kho chữ ký)
    ten_ky = ((du.get("hien_tai") or {}).get("dd_ho_ten") or "").strip()
    if ten_ky:
        for tb in d.tables:
            c = next((c for r in tb.rows for c in r.cells if "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT CỦA DOANH NGHIỆP" in c.text), None)
            if c is not None:
                tieu_de = "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT CỦA DOANH NGHIỆP"           # người ký là người đại diện theo pháp luật của doanh nghiệp
                g._khoi_ky(c, tieu_de, ten_ky, (chu_ky or {}).get("giam_doc"))
                g._giu_mot_trang(tb)
                break
    g._lam_sach_mau(m)
    _don_gian_ten_don_vi(d, kieu)
    _bo_ngat_trang_mau(d)
    _bo_trang_trang_cuoi(d)
    return d


MAU27 = "Mau27_TT121_2026.docx"          # Mẫu số 27 (Thông báo tạm ngừng kinh doanh / tiếp tục kinh doanh trước thời hạn) — bản do người dùng cung cấp


def _ngay_ddmmyyyy_3(v):
    """'6/10/2025' | '06-10-2025' | '2025-10-06' -> ('06','10','2025'); không đọc được -> None."""
    t = str(v or "").strip()
    m = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$", t)
    if m:
        return f"{int(m.group(3)):02d}", f"{int(m.group(2)):02d}", m.group(1)
    m = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$", t)
    return (f"{int(m.group(1)):02d}", f"{int(m.group(2)):02d}", m.group(3)) if m else None


def soan_mau27(du, chu_ky=None):
    """Mẫu số 27 — THÔNG BÁO TIẾP TỤC KINH DOANH/HOẠT ĐỘNG TRƯỚC THỜI HẠN đã thông báo (chi nhánh / địa điểm kinh doanh / văn phòng đại diện hoạt động trở lại).
    Làm theo bản người dùng đã nộp: bỏ mục 1 (tạm ngừng), giữ mục tiếp tục kinh doanh (a/b/c) — chỉ điền phần b) (chi nhánh/địa điểm kinh doanh) hoặc c) (văn phòng đại diện)
    theo loại đơn vị; ký bởi người đại diện theo pháp luật (không ký thay; ảnh chỉ khi có trong Kho chữ ký)."""
    import os
    from docx.text.paragraph import Paragraph
    duong_dan = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "gpkd", MAU27)
    d = docx.Document(duong_dan)
    m = g._Mau(d)
    dn, cn, tt = du.get("dn") or {}, du.get("cn") or {}, du.get("tiep_tuc") or {}
    kieu = cn.get("kieu") if cn.get("kieu") in TEN_DON_VI else "chi_nhanh"
    i1 = m.chi_so(r"^1\.\s*Trường hợp tạm ngừng")
    i2 = m.chi_so(r"^2\.\s*Trường hợp tiếp tục")
    if i1 is None or i2 is None:
        raise ValueError("Mẫu số 27 không đúng cấu trúc (thiếu mục 1/2)")
    g._dien_dau(m, dn, i1)                                                   # tên DN, Số, Kính gửi, MST, địa danh + ngày lập
    m.xoa_phan(i1, i2)                                                       # bỏ mục 1 (tạm ngừng)
    # tiêu đề mục: bỏ "2." (còn một mục), chú thích 5 -> 4
    ph = Paragraph(m.ch[i2], d._body) if m.ch[i2].tag == qn("w:p") else None
    if ph is not None and ph.runs:
        ph.runs[0].text = re.sub(r"^2\.\s*", "", ph.runs[0].text)
        for r in ph.runs[1:]:
            if r.font.superscript and "5" in r.text:
                r.text = r.text.replace("5", "4")
    if (dn.get("co_quan") or "").strip():                                     # "Kính gửi: <cơ quan đăng ký kinh doanh>" (thay cả chú thích "(Cơ quan đăng ký kinh doanh cấp tỉnh) ....")
        p_kg = m.tim(r"^Kính gửi", 0, i2)
        if p_kg is not None:
            g._thay_khoang(p_kg, 0, len(g._van(p_kg)), "Kính gửi: " + dn["co_quan"].strip())
    i_b = m.chi_so(r"^b\)\s*Đối với chi nhánh", i2)
    i_c = m.chi_so(r"^c\)\s*Đối với văn phòng đại diện", i2)
    i_k = m.chi_so(r"^Doanh nghiệp cam kết hoàn toàn", i2)
    ngay = _ngay_ddmmyyyy_3(tt.get("ngay"))
    ly_do = (tt.get("ly_do") or "").strip() or "Hoạt động kinh doanh trở lại"
    ten_cn = (cn.get("ten") or "").strip().upper()
    ma_cn = (cn.get("ma_so") or "").strip()

    def viet_dong(p, text):
        if p is not None:
            g._thay_khoang(p, 0, len(g._van(p)), text)

    if kieu == "vpdd":
        lo, hi = i_c, i_k
        if ngay:
            viet_dong(m.tim(r"^Thông báo tiếp tục hoạt động kể từ ngày", lo, hi), f"Thông báo tiếp tục hoạt động kể từ ngày {ngay[0]} tháng {ngay[1]} năm {ngay[2]} đối với văn phòng đại diện sau:")
        m.dien(r"Tên văn phòng đại diện", ten_cn, lo, hi)
        m.dien(r"Mã số văn phòng đại diện/Mã số thuế của văn phòng đại diện", ma_cn, lo, hi)
        m.dien(r"Lý do tiếp tục hoạt động", ly_do, lo, hi)
    else:
        lo, hi = i_b, i_c
        if ngay:
            viet_dong(m.tim(r"^Thông báo tiếp tục kinh doanh kể từ ngày", lo, hi), f"Thông báo tiếp tục kinh doanh kể từ ngày {ngay[0]} tháng {ngay[1]} năm {ngay[2]} đối với chi nhánh/địa điểm kinh doanh sau:")
        m.dien(r"Tên chi nhánh/địa điểm kinh doanh", ten_cn, lo, hi)
        m.dien(r"Mã số chi nhánh/địa điểm kinh doanh/Mã số thuế của chi nhánh", ma_cn, lo, hi)
        cq = cn.get("chu_quan") or {}                                        # chi nhánh chủ quản: chỉ khi địa điểm kinh doanh trực thuộc chi nhánh (để trống như bản đã nộp)
        if (cq.get("ten") or "").strip():
            m.dien(r"^Tên chi nhánh\s*:", cq["ten"].strip().upper(), lo, hi)
            m.dien(r"^Mã số chi nhánh/Mã số thuế của chi nhánh", (cq.get("ma_so") or "").strip(), lo, hi)
        m.dien(r"Lý do tiếp tục kinh doanh", ly_do, lo, hi)
    # chữ ký: người đại diện theo pháp luật của doanh nghiệp; chú thích 6 -> 5
    ten_ky = ((du.get("hien_tai") or {}).get("dd_ho_ten") or "").strip()
    for tb in d.tables:
        c = next((c for r in tb.rows for c in r.cells if "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT" in c.text), None)
        if c is None:
            continue
        for p in c.paragraphs:
            for r in p.runs:
                if r.font.superscript and r.text.strip() == "6":
                    r.text = "5"
        if ten_ky:
            g._dong_trong_ky(c)
            pk = c.add_paragraph()
            pk.alignment = g.WD_ALIGN_PARAGRAPH.CENTER
            pk.add_run(ten_ky.upper()).bold = True
            g._gan_chu_ky(pk, (chu_ky or {}).get("giam_doc"))
        g._giu_mot_trang(tb)
        break
    _bo_ngat_trang_mau(d)
    _bo_trang_trang_cuoi(d)
    return d


def _ngay_chu_lap(dn):
    import datetime
    mm = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", g._ngay_dd_mm_yyyy(dn.get("ngay_lap") or ""))
    d_, m_, y_ = (int(mm.group(1)), int(mm.group(2)), mm.group(3)) if mm else (datetime.date.today().day, datetime.date.today().month, str(datetime.date.today().year))
    return f"{(dn.get('dia_danh') or '').strip() or '…………..'}, Ngày {d_} tháng {m_} năm {y_}"


def soan_giay_de_nghi_ddkd_nguoi_dung_dau(du, chu_ky=None):
    """GIẤY ĐỀ NGHỊ đăng ký thay đổi nội dung đăng ký hoạt động ĐỊA ĐIỂM KINH DOANH — THAY ĐỔI NGƯỜI ĐỨNG ĐẦU, theo bố cục bộ hồ sơ thực tế người dùng cung cấp
    (người đứng đầu mới: họ tên, ngày sinh, giới tính, số định danh, địa chỉ liên lạc, điện thoại/thư điện tử + khung kê khai khi không có số định danh).
    Chỉ ghi dữ liệu đã nhập; ô thiếu giữ dấu chấm. KHÔNG ký thay."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, Cm
    dn, cn = du.get("dn") or {}, du.get("cn") or {}
    n = g._chuan_dia_chi((du.get("dai_dien") or [{}])[0])
    d = g._van_ban_moi()
    ten_dn = (dn.get("ten") or "").strip().upper() or "……………………"
    tb = d.add_table(rows=1, cols=2)
    a, b = tb.rows[0].cells
    pa = a.paragraphs[0]
    pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pa.add_run(ten_dn).bold = True
    pa2 = a.add_paragraph()
    pa2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pa2.add_run("Số: …………..")
    pb = b.paragraphs[0]
    pb.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pb.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM").bold = True
    pb2 = b.add_paragraph()
    pb2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = pb2.add_run("Độc lập - Tự do - Hạnh phúc")
    r.bold, r.underline = True, True
    pb3 = b.add_paragraph()
    pb3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pb3.add_run(_ngay_chu_lap(dn)).italic = True
    g._doan(d, "", sau=2)
    g._doan(d, "GIẤY ĐỀ NGHỊ", dam=True, can="giua", sau=0)
    g._doan(d, "Đăng ký thay đổi nội dung đăng ký hoạt động địa điểm kinh doanh", dam=True, can="giua", sau=8)
    p = g._doan(d, "Kính gửi: ", thut=True, sau=2)
    p.add_run("- " + ((dn.get("co_quan") or "").strip() or "Phòng Đăng ký kinh doanh ……………………") + ".")

    def dong(nhan, gt, nghieng=None, thut=True, sau=2):
        p = g._doan(d, nhan, thut=thut, sau=sau)
        if nghieng:
            r = p.add_run(nghieng)
            r.italic = True
        p.add_run(gt)
        return p
    p = g._doan(d, "Tên doanh nghiệp ", thut=True, sau=2); p.add_run("(ghi bằng chữ in hoa)").italic = True; p.add_run(f": {ten_dn}")
    dong("Mã số doanh nghiệp/Mã số thuế: ", (dn.get("ma_so") or "").strip() or "……………")
    g._doan(d, "Đăng ký thay đổi nội dung đăng ký hoạt động của địa điểm kinh doanh sau:", dam=True, can="giua", sau=2)
    p = g._doan(d, "Tên địa điểm kinh doanh ", sau=2); p.add_run("(ghi bằng chữ in hoa)").italic = True; p.add_run(f": {(cn.get('ten') or '').strip().upper() or '……………………'}")
    g._doan(d, f"Mã số địa điểm kinh doanh: {(cn.get('ma_so') or '').strip() or '……………'}", sau=6)
    g._doan(d, "A. ĐĂNG KÝ THAY ĐỔI NỘI DUNG ĐĂNG KÝ HOẠT ĐỘNG ĐỊA ĐIỂM KINH DOANH", dam=True, can="giua", sau=4)
    g._doan(d, "ĐĂNG KÝ THAY ĐỔI NGƯỜI ĐỨNG ĐẦU", thut=True, sau=2)
    g._doan(d, "Người đứng đầu địa điểm kinh doanh sau khi thay đổi:", thut=True, sau=2)
    ten_moi = (n.get("ho_ten") or "").strip().upper() or "……………………"
    p = g._doan(d, "Họ, chữ đệm và tên", thut=True, sau=2); p.add_run("(ghi bằng chữ in hoa)").italic = True; p.add_run(f": {ten_moi}")
    dong("Ngày, tháng, năm sinh: ", g._ngay_dd_mm_yyyy(n.get("ngay_sinh")) or "……/……/……")
    dong("Giới tính: ", (n.get("gioi_tinh") or "").strip() or "……")
    dong("Số định danh cá nhân: ", re.sub(r"\s+", "", n.get("cccd") or "") or "……………………")
    dia_chi = (n.get("dia_chi") or g._dia_chi_nguoi(n) or "").strip() or "……………………………………"
    dong("Địa chỉ liên lạc: ", dia_chi)
    p = g._doan(d, "Điện thoại ", thut=True, sau=2); p.add_run("(nếu có)").italic = True; p.add_run(f": {(n.get('dien_thoai') or '').strip() or '…………………'}   Thư điện tử "); p.add_run("(nếu có)").italic = True; p.add_run(f": {(n.get('email') or '').strip() or '………………'}")
    p = g._doan(d, "Trường hợp không có số định danh cá nhân hoặc việc kết nối giữa Cơ sở dữ liệu quốc gia về đăng ký doanh nghiệp với Cơ sở dữ liệu quốc gia về dân cư bị gián đoạn thì đề nghị kê khai các thông tin cá nhân dưới đây:", nghieng=True, can="deu", thut=True, sau=2)
    # khung kê khai (chỉ điền khi người đứng đầu không có số định danh)
    khong_cccd = not re.sub(r"\D", "", n.get("cccd") or "")
    kt = d.add_table(rows=1, cols=1)
    kt.style = "Table Grid"
    c = kt.rows[0].cells[0]
    c.paragraphs[0].add_run("Dân tộc: " + ((n.get("dan_toc") or "Kinh") if khong_cccd and (n.get("ho_ten") or "").strip() else "") + "    Quốc tịch: " + ((n.get("quoc_tich") or "Việt Nam") if khong_cccd and (n.get("ho_ten") or "").strip() else ""))
    p2 = c.add_paragraph()
    p2.add_run("Số Hộ chiếu ")
    p2.add_run("(đối với cá nhân Việt Nam không có số định danh cá nhân)").italic = True
    p2.add_run("/Số Hộ chiếu nước ngoài hoặc giấy tờ có giá trị thay thế hộ chiếu nước ngoài ")
    p2.add_run("(đối với cá nhân là người nước ngoài)").italic = True
    p2.add_run(": " + (re.sub(r"\s+", "", n.get("so_ho_chieu") or "") if khong_cccd else ""))
    c.add_paragraph("Ngày cấp: " + (g._ngay_dd_mm_yyyy(n.get("ngay_cap")) if khong_cccd else "") + "  Nơi cấp: " + ((n.get("noi_cap") or "") if khong_cccd else ""))
    c.add_paragraph("Nơi thường trú: " + (dia_chi if khong_cccd and (n.get("ho_ten") or "").strip() else ""))
    g._doan(d, "", sau=10)
    g._doan(d, "Doanh nghiệp cam kết hoàn toàn chịu trách nhiệm trước pháp luật về tính hợp pháp, chính xác và trung thực của nội dung Giấy đề nghị này.", can="deu", thut=True, sau=2)
    g._doan(d, "Người ký tại Giấy đề nghị này cam kết là người có quyền và nghĩa vụ thực hiện thủ tục đăng ký doanh nghiệp theo quy định của pháp luật và Điều lệ công ty.", can="deu", thut=True, sau=8)
    tk = d.add_table(rows=1, cols=2)
    tk.autofit = False
    tk.rows[0].cells[0].width, tk.rows[0].cells[1].width = Cm(5.5), Cm(10.5)      # ô ký đủ rộng để tiêu đề "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT" không bị bẻ dòng
    ten_ky = ((du.get("hien_tai") or {}).get("dd_ho_ten") or "").strip()
    cell = tk.rows[0].cells[1]
    g._khoi_ky(cell, "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT\nCỦA DOANH NGHIỆP", ten_ky, (chu_ky or {}).get("giam_doc"))
    g._giu_mot_trang(tk, 2)
    return d


def _bo_ngat_trang_mau(d):
    """Mẫu 19 gốc có sẵn các dấu NGẮT TRANG giữa phần A / B / cam kết (vì khi để đủ các mục thì dài nhiều trang). Hồ sơ chỉ giữ vài mục nên nội dung ngắn,
    còn dấu ngắt trang khiến mỗi phần nằm một trang riêng, cách quãng rất dài -> bỏ các dấu ngắt trang cứng để các phần nối liền nhau (Word/PDF tự ngắt khi hết trang)."""
    for br in list(d.element.body.iter(qn("w:br"))):
        if br.get(qn("w:type")) == "page":
            br.getparent().remove(br)
    for ppr in d.element.body.iter(qn("w:pageBreakBefore")):
        ppr.set(qn("w:val"), "0")


def _bo_trang_trang_cuoi(d):
    """Các đoạn trống sau khối ký đẩy Mẫu 19 sang một TRANG TRẮNG cuối (chỉ có số trang): bỏ các đoạn trống cuối, giữ 1 đoạn nhỏ 1pt (Word cần 1 đoạn sau bảng)."""
    body = d.element.body
    while True:
        cac = [e for e in body if e.tag != qn("w:sectPr")]
        if len(cac) > 1 and cac[-1].tag == qn("w:p") and not g._chu(cac[-1]).strip() and not cac[-1].xpath(".//w:br | .//w:drawing | .//w:pict"):
            body.remove(cac[-1])
        else:
            break
    cac = [e for e in body if e.tag != qn("w:sectPr")]
    if cac and cac[-1].tag == qn("w:tbl"):
        from docx.text.paragraph import Paragraph
        sect = body.find(qn("w:sectPr"))
        el = d.add_paragraph()._p                                          # đoạn trống cuối bảng, thu nhỏ để không tràn sang trang mới
        pf = Paragraph(el, d._body)
        pf.paragraph_format.space_before = pf.paragraph_format.space_after = 0
        pf.paragraph_format.line_spacing = 0.01
        r = pf.add_run("")
        r.font.size = docx.shared.Pt(1)


# ============================================================ GIẢI THỂ (chấm dứt hoạt động) chi nhánh / VPĐD / địa điểm kinh doanh
# Theo bộ hồ sơ thực tế người dùng cung cấp (CÔNG TY TNHH BIOGREEN): Thông báo chấm dứt hoạt động + Quyết định + Giấy ủy quyền.
_QD_AI = {"1tv": ("CHỦ SỞ HỮU", ("CHỦ SỞ HỮU",)),
          "2tv": ("HỘI ĐỒNG THÀNH VIÊN", ("TM. Hội đồng thành viên", "CHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN")),
          "cp": ("HỘI ĐỒNG QUẢN TRỊ", ("TM. Hội đồng quản trị", "CHỦ TỊCH HỘI ĐỒNG QUẢN TRỊ"))}


def _noi_dia_chi(v):
    if isinstance(v, dict):
        v = ", ".join(str(v.get(k)).strip() for k in ("so_nha", "xa", "tinh") if str(v.get(k) or "").strip())
        if v and "việt nam" not in v.lower():
            v += ", Việt Nam"
    return str(v or "").strip()


def thong_tin_cham_dut(du):
    """Gom dữ liệu giải thể đơn vị trực thuộc; ô trống lấy từ hồ sơ đã gom, thiếu nữa thì giữ dấu chấm."""
    dn, cn, cd_, ht = dict(du.get("dn") or {}), du.get("cn") or {}, du.get("cham_dut") or {}, du.get("hien_tai") or {}
    v = lambda k: str(cd_.get(k) or "").strip()
    lh = (dn.get("loai_hinh") or "").lower()
    loai_cty = v("loai_cty") or ("1tv" if "một thành viên" in lh else "cp" if "cổ phần" in lh else "2tv")
    dc_cty = v("cty_dia_chi") or _noi_dia_chi(ht.get("dia_chi"))
    hcm = "hồ chí minh" in (dc_cty + " " + _noi_dia_chi(cn.get("dia_chi")) + " " + v("dia_chi")).lower()
    if hcm:
        dn["dia_danh"] = (dn.get("dia_danh") or "").strip() or "TP. Hồ Chí Minh"
        dn["co_quan"] = (dn.get("co_quan") or "").strip() or "Phòng Đăng ký kinh doanh Thành phố Hồ Chí Minh"
    kieu = cn.get("kieu") if cn.get("kieu") in TEN_DON_VI else "chi_nhanh"
    return {"dn": dn, "kieu": kieu, "don_vi": TEN_DON_VI[kieu], "loai_cty": loai_cty if loai_cty in _QD_AI else "2tv",
            "ten_dn": (dn.get("ten") or "").strip().upper() or "……", "mst": (dn.get("ma_so") or "").strip() or "……",
            "ten": (cn.get("ten") or "").strip().upper() or "……", "ma": (cn.get("ma_so") or "").strip() or "……",
            "dia_chi": v("dia_chi") or _noi_dia_chi(cn.get("dia_chi")) or "……", "ngay_cap": g._ngay_dd_mm_yyyy(v("ngay_cap")) or "……/……/……",
            "noi_cap": v("noi_cap") or "Phòng Đăng ký kinh doanh", "ly_do": v("ly_do") or "Không hoạt động nữa",
            "dien_thoai": v("dien_thoai"), "email": v("email"), "so_qd": v("so_qd"), "nguoi_qd": v("nguoi_qd") or (ht.get("chu_so_huu") or "").strip(),
            "cty_dia_chi": dc_cty, "cty_ngay_cap": g._ngay_dd_mm_yyyy(v("cty_ngay_cap") or ht.get("ngay_cap_gcn") or ""),
            "dd": (ht.get("dd_ho_ten") or "").strip()}


def _dam(p, text, nghieng=False):
    r = p.add_run(text)
    r.bold, r.italic = not nghieng, nghieng
    return p


def _rong_cot(tb, *cm):
    """Đặt bề rộng cột ở cả lưới bảng lẫn từng ô (LibreOffice đọc lưới, Word đọc ô)."""
    tb.autofit = False
    for i, w in enumerate(cm):
        tb.columns[i].width = g.Cm(w)
        for r in tb.rows:
            r.cells[i].width = g.Cm(w)


def _van_ban_mot_trang():
    """Văn bản cỡ chữ 12, dãn đoạn gọn — Thông báo/Quyết định nằm gọn 1 trang như bản thực tế."""
    d = g._van_ban_moi()
    st = d.styles["Normal"]
    st.font.size = docx.shared.Pt(12)
    st.paragraph_format.space_after = docx.shared.Pt(2)
    st.paragraph_format.line_spacing = 1.0
    for sec in d.sections:
        sec.top_margin = sec.bottom_margin = g.Cm(1.5)
        sec.left_margin, sec.right_margin = g.Cm(2.5), g.Cm(1.8)
    return d


def soan_thong_bao_cham_dut(du, chu_ky=None):
    tt = thong_tin_cham_dut(du)
    dv = tt["don_vi"]
    d = _van_ban_mot_trang()
    g._bang_quoc_hieu(d, tt["dn"], (tt["dn"].get("so_vb") or "").strip())
    _rong_cot(d.tables[-1], 6, 10.7)
    g._doan(d, "THÔNG BÁO", dam=True, can="giua", sau=0)
    g._doan(d, f"Về việc chấm dứt hoạt động {dv}", dam=True, can="giua", sau=4)
    g._doan(d, f"Kính gửi: {(tt['dn'].get('co_quan') or '').strip() or 'Phòng Đăng ký kinh doanh ……'}", can="giua", sau=6)
    g._doan(d, f"Tên doanh nghiệp: {tt['ten_dn']}", sau=2)
    g._doan(d, f"Mã số doanh nghiệp: {tt['mst']}", sau=2)
    g._doan(d, f"Thông báo chấm dứt hoạt động {dv} sau:", dam=True, sau=2)
    _dam(g._doan(d, sau=0), f"1. Tên {dv}: {tt['ten']}")
    g._doan(d, f"Mã số {dv}: {tt['ma']}", sau=2)
    p = _dam(g._doan(d, sau=2, can="deu"), f"2. Địa chỉ {dv}: ")
    p.add_run(tt["dia_chi"])
    for a, x, b, y in (("Điện thoại", tt["dien_thoai"], "Số fax", ""), ("Thư điện tử", tt["email"], "Website", "")):
        p = g._doan(d, a + " ", sau=2)
        p.paragraph_format.tab_stops.add_tab_stop(g.Cm(8.5))
        p.add_run("(nếu có)").italic = True
        p.add_run(f": {x}\t{b} ")
        p.add_run("(nếu có)").italic = True
        p.add_run(f": {y}")
    p = _dam(g._doan(d, sau=2), "3. Lý do chấm dứt hoạt động: ")
    p.add_run(tt["ly_do"])
    g._doan(d, "Doanh nghiệp cam kết:", sau=2)
    g._doan(d, "- Chịu trách nhiệm thực hiện các hợp đồng, thanh toán các khoản nợ, nghĩa vụ tài sản khác, tiếp tục sử dụng lao động hoặc giải quyết đủ quyền lợi "
               "hợp pháp cho người lao động đã làm việc tại chi nhánh/văn phòng đại diện/địa điểm kinh doanh;", can="deu", sau=2)
    g._doan(d, "- Hoàn toàn chịu trách nhiệm trước pháp luật về tính hợp pháp, chính xác, trung thực của nội dung Thông báo này.", can="deu", sau=2)
    g._doan(d, "Người ký tại Thông báo này cam kết là người có quyền và nghĩa vụ thực hiện thủ tục đăng ký doanh nghiệp theo quy định của pháp luật và Điều lệ công ty.", can="deu", sau=8)
    tb = d.add_table(rows=1, cols=2)
    g._khoi_ky(tb.rows[0].cells[1], "NGƯỜI ĐẠI DIỆN THEO PHÁP LUẬT\nCỦA DOANH NGHIỆP", tt["dd"], (chu_ky or {}).get("giam_doc"))
    _rong_cot(tb, 6, 10.7)
    g._giu_mot_trang(tb, 2)
    return d


def soan_quyet_dinh_cham_dut(du, chu_ky=None):
    tt = thong_tin_cham_dut(du)
    dv = tt["don_vi"]
    chu_the, ky = _QD_AI[tt["loai_cty"]]
    d = _van_ban_mot_trang()
    g._bang_quoc_hieu(d, tt["dn"], tt["so_qd"] or "……/QĐ")
    _rong_cot(d.tables[-1], 6, 10.7)
    g._doan(d, "QUYẾT ĐỊNH", dam=True, can="giua", sau=0)
    g._doan(d, f"Về việc chấm dứt hoạt động {dv}", dam=True, can="giua", sau=8)
    g._doan(d, chu_the, dam=True, can="giua")
    g._doan(d, f"- Căn cứ tình hình hoạt động sản xuất kinh doanh của {dv} và doanh nghiệp;", thut=True, sau=8)
    g._doan(d, "QUYẾT ĐỊNH", dam=True, can="giua")

    def dieu(so, nd):
        p = _dam(g._doan(d, sau=4, can="deu", thut=True), f"Điều {so}: ")
        p.add_run(nd)
    dieu(1, f"Chấm dứt hoạt động {dv}: {tt['ten']}")
    for x in (f"- Mã số {dv}: {tt['ma']}", f"- Ngày cấp {tt['ngay_cap']} nơi cấp {tt['noi_cap']}", f"- Địa chỉ {dv}: {tt['dia_chi']}"):
        g._doan(d, x, thut=True, sau=2, can="deu")
    dieu(2, f"Lý do chấm dứt hoạt động: {tt['ly_do']}")
    dieu(3, f"Công ty chịu trách nhiệm thực hiện các hợp đồng, thanh toán các khoản nợ, gồm cả nợ thuế của {dv} và tiếp tục sử dụng lao động hoặc giải quyết đủ "
            f"quyền lợi hợp pháp cho người lao động đã làm việc tại {dv} theo quy định của pháp luật.")
    dieu(4, "Quyết định này có hiệu lực từ ngày ký.")
    tb = d.add_table(rows=1, cols=2)
    _rong_cot(tb, 6, 10.7)
    a, b = tb.rows[0].cells
    r = a.paragraphs[0].add_run("Nơi nhận:")
    r.bold = r.italic = True
    for t in ("- Như điều 3;", "- Lưu."):
        a.add_paragraph(t)

    def giua(text="", dam=False, nghieng=False, p=None):
        p = p or b.add_paragraph()
        p.alignment = g.WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.bold, r.italic = dam, nghieng
        return p
    giua(ky[0], dam=True, p=b.paragraphs[0])
    for t in ky[1:]:
        giua(t, dam=True)
    giua("(Ký, ghi rõ họ và tên)", nghieng=True)
    g._dong_trong_ky(b)
    pk = giua(tt["nguoi_qd"].upper(), dam=True)
    ht, ck = du.get("hien_tai") or {}, chu_ky or {}
    n = tt["nguoi_qd"].upper()
    anh = ck.get("chu_so_huu") if n and n == (ht.get("chu_so_huu") or "").strip().upper() else ck.get("giam_doc") if n and n == tt["dd"].upper() else None
    g._gan_chu_ky(pk, anh)
    g._giu_mot_trang(tb, 2)
    return d


def tao_ho_so_cham_dut(du, chu_ky=None, xuat_pdf=False):
    """Bộ hồ sơ giải thể chi nhánh/VPĐD/địa điểm kinh doanh. Trả (bytes zip, tên zip, cảnh báo[])."""
    tt = thong_tin_cham_dut(du)
    dv, ht = tt["don_vi"], du.get("hien_tai") or {}
    ma = re.sub(r"\D", "", tt["ma"]) or re.sub(r"\D", "", tt["mst"]) or "CN"
    thieu = [n for n, x in (("Tên doanh nghiệp", tt["ten_dn"]), ("Mã số doanh nghiệp/MST", tt["mst"]), (f"Tên {dv}", tt["ten"]), (f"Mã số {dv}", tt["ma"]),
                            (f"Địa chỉ {dv}", tt["dia_chi"]), (f"Ngày cấp đăng ký hoạt động {dv}", tt["ngay_cap"].strip("./…"))) if x in ("", "……")]
    if not tt["dd"]:
        thieu.append("Người đại diện theo pháp luật của doanh nghiệp (người ký)")
    tep = [(f"1_Thong_bao_cham_dut_hoat_dong_{ma}.docx", g._luu_sach(soan_thong_bao_cham_dut(du, chu_ky))),
           (f"2_Quyet_dinh_cham_dut_hoat_dong_{ma}.docx", g._luu_sach(soan_quyet_dinh_cham_dut(du, chu_ky)))]
    ds = [f"Thông báo về việc chấm dứt hoạt động {dv}", f"Quyết định về việc chấm dứt hoạt động {dv}"]
    if du.get("tao_uy_quyen"):
        # Bên A theo bản thực tế: người đại diện của CÔNG TY (địa chỉ trụ sở, GCN công ty), không phải người đứng đầu chi nhánh
        ht2 = dict(ht, dd_chuc_danh=(ht.get("dd_chuc_danh") or "").strip().capitalize() or "Giám đốc", dia_chi=tt["cty_dia_chi"], ngay_cap_gcn=tt["cty_ngay_cap"])
        du2 = dict(du, la_chi_nhanh=False, loai=[], dn=dict(tt["dn"], loai_hinh=""), hien_tai=ht2)
        tep.append((f"3_Giay_uy_quyen_{ma}.docx", g._luu_sach(g.soan_giay_uy_quyen(du2, chu_ky))))
        ds.append("Giấy ủy quyền nộp hồ sơ và nhận kết quả")
        if not ((du.get("uy_quyen") or {}).get("ho_ten") or "").strip():
            thieu.append("Người nhận ủy quyền (Bên B)")
        if not tt["cty_dia_chi"]:
            thieu.append("Địa chỉ trụ sở chính công ty (Giấy ủy quyền)")
    d = docx.Document()
    d.add_heading(f"DANH MỤC HỒ SƠ CHẤM DỨT HOẠT ĐỘNG {dv.upper()} (BẢN NHÁP)", level=1)
    d.add_paragraph(f"Doanh nghiệp: {tt['ten_dn']} — MST: {tt['mst']}")
    d.add_paragraph(f"{dv.capitalize()}: {tt['ten']} — Mã số: {tt['ma']}")
    d.add_heading("I. Biểu mẫu đã soạn (phần mềm KHÔNG ký thay)", level=2)
    for t in ds:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("II. Cần làm thêm — kế toán kiểm tra", level=2)
    d.add_paragraph(f"Hoàn tất thủ tục thuế của {dv} (quyết toán, nghĩa vụ còn nợ, mã số thuế) với cơ quan thuế.", style="List Bullet")
    if thieu:
        d.add_heading("III. Thông tin còn THIẾU (ô tương ứng giữ dấu chấm)", level=2)
        for t in thieu:
            d.add_paragraph(t, style="List Bullet")
    tep.append(("00_Danh_muc_ho_so.docx", g._luu_bytes(d)))
    canh_bao = ["Còn thiếu thông tin: " + "; ".join(thieu)] if thieu else []
    if set(du.get("loai") or []) - {"cham_dut"}:
        canh_bao.append("Đã chọn giải thể nên các nội dung thay đổi khác đang tick bị bỏ qua.")
    if chu_ky and any(chu_ky.values()):
        canh_bao.append("Đã gắn chữ ký từ Kho chữ ký. Người ký vẫn cần kiểm tra nội dung trước khi nộp.")
    return g.dong_goi_zip(tep, xuat_pdf, canh_bao), f"Ho_so_giai_the_{'chi_nhanh' if tt['kieu'] == 'chi_nhanh' else tt['kieu']}_{ma}.zip", canh_bao


def tao_ho_so_chi_nhanh(du, chu_ky=None, xuat_pdf=False):
    """Trả (bytes zip, tên file zip, cảnh báo[])."""
    import datetime
    du = dict(du)
    du["dn"] = dn = dict(du.get("dn") or {})
    loai = set(du.get("loai") or [])
    if "cham_dut" in loai:
        if not (dn.get("ngay_lap") or "").strip():
            du["dn"] = dict(dn, ngay_lap=datetime.date.today().strftime("%d/%m/%Y"))
        return tao_ho_so_cham_dut(du, chu_ky, xuat_pdf)
    if not loai and not du.get("tao_uy_quyen"):
        raise ValueError("Chưa chọn nội dung thay đổi nào")
    if not (dn.get("ngay_lap") or "").strip():
        dn["ngay_lap"] = datetime.date.today().strftime("%d/%m/%Y")
    cn = dict(du.get("cn") or {})
    du["cn"] = cn
    ma = re.sub(r"\D", "", cn.get("ma_so") or dn.get("ma_so") or "") or "CN"
    canh_bao, thieu, tep, ds_file = [], [], [], []
    if not (dn.get("ten") or "").strip():
        thieu.append("Tên doanh nghiệp")
    if not (dn.get("ma_so") or "").strip():
        thieu.append("Mã số doanh nghiệp/MST")
    if not (cn.get("ten") or "").strip():
        thieu.append("Tên chi nhánh/văn phòng đại diện/địa điểm kinh doanh")
    if not (cn.get("ma_so") or "").strip():
        thieu.append("Mã số chi nhánh/văn phòng đại diện (mã số thuế)")
    if not (dn.get("co_quan") or "").strip():
        thieu.append("Cơ quan đăng ký kinh doanh nhận hồ sơ (ô 'Kính gửi')")
    if "ten" in loai and not ((du.get("ten") or {}).get("viet") or "").strip():
        thieu.append("Tên mới")
    if "dia_chi" in loai and not any(((du.get("dia_chi") or {}).get(k) or "").strip() for k in ("so_nha", "xa", "tinh")):
        thieu.append("Địa chỉ mới")
    if "dai_dien" in loai and not (((du.get("dai_dien") or [{}])[0]).get("ho_ten") or "").strip():
        thieu.append("Người đứng đầu mới")
    if not ((du.get("hien_tai") or {}).get("dd_ho_ten") or "").strip():
        thieu.append("Người đại diện theo pháp luật của doanh nghiệp (người ký)")
    tiep_tuc = "tiep_tuc" in loai
    loai19 = loai - {"tiep_tuc"}                                     # Mẫu 19 chỉ xử lý các nội dung thay đổi khác; "tiếp tục kinh doanh" dùng Mẫu 27 riêng
    if tiep_tuc:
        if not _ngay_ddmmyyyy_3((du.get("tiep_tuc") or {}).get("ngay")):
            thieu.append("Ngày tiếp tục kinh doanh/hoạt động trở lại (dd/mm/yyyy)")
        m27 = soan_mau27(du, chu_ky)
        g._bo_dong_trong_thua(m27)
        tep.append((f"Mau27_Thong_bao_tiep_tuc_kinh_doanh_{ma}.docx", g._luu_bytes(m27)))
        ds_file.append("Mẫu số 27 — Thông báo tiếp tục kinh doanh/hoạt động trước thời hạn đã thông báo (chi nhánh/văn phòng đại diện/địa điểm kinh doanh hoạt động trở lại)")
    if tiep_tuc and not loai19:
        pass                                                         # chỉ hoạt động trở lại: không cần Mẫu 19
    elif cn.get("kieu") == "ddkd" and loai19 == {"dai_dien"}:      # địa điểm kinh doanh chỉ đổi người đứng đầu: theo bố cục bộ hồ sơ thực tế
        gdn = soan_giay_de_nghi_ddkd_nguoi_dung_dau(du, chu_ky)
        g._bo_dong_trong_thua(gdn)
        tep.append((f"Giay_de_nghi_thay_doi_nguoi_dung_dau_dia_diem_kinh_doanh_{ma}.docx", g._luu_bytes(gdn)))
        ds_file.append("Giấy đề nghị đăng ký thay đổi nội dung đăng ký hoạt động địa điểm kinh doanh — thay đổi người đứng đầu (bố cục theo bộ hồ sơ thực tế)")
    else:
        mau = soan_mau19(dict(du, loai=sorted(loai19)), chu_ky)
        g._bo_dong_trong_thua(mau)
        tep.append((f"Mau19_Thay_doi_noi_dung_dang_ky_hoat_dong_chi_nhanh_{ma}.docx", g._luu_bytes(mau)))
        ds_file.append("Mẫu số 19 — Giấy đề nghị đăng ký thay đổi nội dung đăng ký hoạt động chi nhánh/văn phòng đại diện/địa điểm kinh doanh — Thông tư 68/2025/TT-BTC")
    if du.get("tao_uy_quyen"):
        tep.append((f"Giay_uy_quyen_nop_ho_so_{ma}.docx", g._luu_sach(g.soan_giay_uy_quyen(du, chu_ky))))
        ds_file.append("Giấy ủy quyền nộp hồ sơ và nhận kết quả (phần mềm soạn theo mẫu)")
    d = docx.Document()
    d.add_heading("DANH MỤC HỒ SƠ THAY ĐỔI ĐĂNG KÝ HOẠT ĐỘNG CHI NHÁNH/VĂN PHÒNG ĐẠI DIỆN/ĐỊA ĐIỂM KINH DOANH (BẢN NHÁP)", level=1)
    d.add_paragraph(f"Doanh nghiệp: {(dn.get('ten') or '').upper()} — MST: {dn.get('ma_so') or '……'}")
    d.add_paragraph(f"{TEN_DON_VI.get(cn.get('kieu'), 'Chi nhánh').capitalize()}: {(cn.get('ten') or '').upper()} — Mã số: {cn.get('ma_so') or '……'}")
    d.add_paragraph("Nội dung đề nghị thay đổi: " + "; ".join(LOAI_THAY_DOI_CN[k] for k in LOAI_THAY_DOI_CN if k in loai))
    d.add_heading("I. Biểu mẫu đã soạn (phần mềm KHÔNG ký thay)", level=2)
    for t in ds_file:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("II. Giấy tờ thường kèm theo — gợi ý để kiểm tra (cần kế toán/luật sư xác nhận)", level=2)
    kem = [] if (tiep_tuc and not loai19) else ["Quyết định/Nghị quyết của chủ sở hữu/Hội đồng thành viên/cấp có thẩm quyền của công ty về việc thay đổi nội dung hoạt động của chi nhánh/văn phòng đại diện/địa điểm kinh doanh (theo Điều lệ công ty)."]
    kem.append("Văn bản ủy quyền (nếu người nộp hồ sơ không phải người đại diện theo pháp luật) kèm giấy tờ pháp lý của người được ủy quyền.")
    if tiep_tuc:
        kem.append("Thông báo tiếp tục kinh doanh (Mẫu 27) nộp theo hình thức thông báo; thời điểm tiếp tục kinh doanh phải nằm trước thời hạn tạm ngừng đã thông báo.")
    if "dai_dien" in loai:
        kem.append("Giấy tờ pháp lý của người đứng đầu mới (chỉ cần khi không khai thác được qua số định danh cá nhân).")
    if "dia_chi" in loai:
        kem.append("Giấy tờ chứng minh quyền sử dụng hợp pháp địa chỉ mới (nếu cơ quan đăng ký yêu cầu).")
    for t in kem:
        d.add_paragraph(t, style="List Bullet")
    if thieu:
        d.add_heading("III. Thông tin còn THIẾU (ô tương ứng giữ dấu chấm)", level=2)
        for t in thieu:
            d.add_paragraph(t, style="List Bullet")
    tep.append(("00_Danh_muc_ho_so_chi_nhanh.docx", g._luu_bytes(d)))
    if thieu:
        canh_bao.append("Còn thiếu thông tin: " + "; ".join(thieu))
    if "dai_dien" in loai and cn.get("kieu") == "ddkd":
        canh_bao.append("Địa điểm kinh doanh trực thuộc chi nhánh (mục 'Chi nhánh chủ quản') chưa được phần mềm điền — bổ sung trực tiếp vào biểu mẫu nếu cần.")
    if chu_ky and any(chu_ky.values()):
        canh_bao.append("Đã gắn chữ ký từ Kho chữ ký (chỉ chữ ký đã được người đó xác nhận đồng ý). Người ký vẫn cần kiểm tra nội dung trước khi nộp.")
    return g.dong_goi_zip(tep, xuat_pdf, canh_bao), f"Ho_so_chi_nhanh_{ma}.zip", canh_bao
