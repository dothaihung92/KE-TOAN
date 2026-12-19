import io, os, sys, zipfile
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import docx
import gpkd_soan as g

# Giải thể BƯỚC 1: Quyết định giải thể theo mẫu thực tế (9 Điều) + danh mục hồ sơ + thông tin nhập cổng. DỮ LIỆU GIẢ.
def van_ban(d):
    t = [p.text for p in d.paragraphs]
    for b in d.tables:
        for r in b.rows:
            t += [c.text for c in r.cells]
    return "\n".join(t)

def tao(du, ck=None):
    z, ten, cb = g.tao_ho_so(du, ck, False)
    zf = zipfile.ZipFile(io.BytesIO(z))
    return {n: docx.Document(io.BytesIO(zf.read(n))) for n in zf.namelist()}, cb, ten

DU = {"loai": ["giai_the"], "dn": {"ten": "CÔNG TY TNHH GIẢ ABC", "ma_so": "0300000001", "loai_hinh": "Công ty TNHH một thành viên", "dia_danh": "TP.HCM", "so_vb": "01", "ngay_lap": "24/08/2026"},
      "hien_tai": {"chu_so_huu": "NGUYỄN VĂN A", "chu_so_huu_cccd": "079000000001", "ngay_cap_gcn": "27/03/2018", "noi_cap_gcn": "Sở Kế hoạch Đầu tư thành phố Hồ Chí Minh",
                   "dia_chi": "Số 4 Phan Kế Bính, Phường Đa Kao, Quận 1, Thành phố Hồ Chí Minh, Việt Nam"},
      "giai_the": {"so_qd": "01/QĐ", "ngay_qd": "24/08/2026", "ly_do": "Không hoạt động nữa"}}
f, cb, ten = tao(DU)
assert ten == "Ho_so_giai_the_0300000001.zip", ten
assert sorted(f) == ["00_Danh_muc_ho_so_giai_the.docx", "1_Quyet_dinh_giai_the_doanh_nghiep_0300000001.docx"], sorted(f)
qd = van_ban(f["1_Quyet_dinh_giai_the_doanh_nghiep_0300000001.docx"])
for s in ("CÔNG TY TNHH GIẢ ABC", "Số: 01/QĐ", "TP.HCM, ngày 24 tháng 8 năm 2026", "Về việc giải thể doanh nghiệp", "CHỦ SỞ HỮU", "Căn cứ tình hình hoạt động của doanh nghiệp",
          "Điều 1: Giải thể doanh nghiệp: CÔNG TY TNHH GIẢ ABC", "Mã số doanh nghiệp 0300000001 ngày cấp 27/03/2018 nơi cấp Sở Kế hoạch Đầu tư thành phố Hồ Chí Minh",
          "Địa chỉ trụ sở: Số 4 Phan Kế Bính", "Điều 2: Lý do giải thể: Không hoạt động nữa", "Điều 3: Thời hạn, thủ tục thanh lý các hợp đồng đã ký kết:", "Không có hợp đồng ký kết",
          "không ký kết hợp đồng mới", "Điều 4: Thời hạn, thủ tục thanh toán các khoản nợ:", "Không có các khoản nợ phát sinh", "không huy động vốn dưới mọi hình thức",
          "Điều 5: Xử lý các nghĩa vụ phát sinh từ hợp đồng lao động:", "Doanh nghiệp sử dụng 0 lao động.", "Điều 6: Thanh lý tài sản", "Không có tài sản",
          "Điều 7: Ông/bà NGUYỄN VĂN A chủ sở hữu phải liên đới chịu trách nhiệm", "05 năm kể từ ngày nộp hồ sơ giải thể", "Điều 8: Quyết định này phải được đăng trên Cổng thông tin quốc gia",
          "Điều 9: Quyết định này có hiệu lực từ ngày ký.", "Nơi nhận:", "Như điều 8;", "(Ký, ghi rõ họ và tên)", "NGUYỄN VĂN A"):
    assert s in qd, (s, qd[:1500])
dm = van_ban(f["00_Danh_muc_ho_so_giai_the.docx"])
assert "Số quyết định: 01/QĐ" in dm and "Ngày quyết định: 24/08/2026" in dm and "Lý do giải thể: Không hoạt động nữa" in dm, dm[:800]
print("PASS 1: Quyết định giải thể (công ty 1 TV) đủ 9 Điều theo mẫu; danh mục hồ sơ ghi 3 thông tin nhập cổng.")

# tuỳ chỉnh: hợp đồng/nợ/lao động/tài sản; công ty 2 TV: Nghị quyết/Quyết định của HĐTV, ký TM. HĐTV; Giấy ủy quyền kèm theo
du2 = dict(DU, dn=dict(DU["dn"], loai_hinh="Công ty TNHH hai thành viên trở lên"), tao_uy_quyen=True,
           uy_quyen={"ho_ten": "TRẦN THỊ B", "so_giay_to": "079000000002"},
           giai_the={"so_qd": "02/QĐ-HĐTV", "ngay_qd": "25/08/2026", "ly_do": "Hết thời hạn hoạt động", "hop_dong": "Hợp đồng thuê văn phòng thanh lý trước 30/09/2026",
                     "no": "Nợ phải trả người bán 20.000.000 đồng, thanh toán trước 30/09/2026", "lao_dong": "3 người", "tai_san": "Thanh lý máy tính, chia theo tỷ lệ vốn góp"})
f2, cb2, _t = tao(du2, {"chu_so_huu": None})
assert any("Giay_uy_quyen" in n for n in f2), sorted(f2)
q2 = van_ban(next(v for k, v in f2.items() if k.startswith("1_")))
for s in ("Số: 02/QĐ-HĐTV", "HỘI ĐỒNG THÀNH VIÊN", "Điều 2: Lý do giải thể: Hết thời hạn hoạt động", "Hợp đồng thuê văn phòng thanh lý", "Nợ phải trả người bán 20.000.000 đồng",
          "Doanh nghiệp sử dụng 3 lao động.", "Thanh lý máy tính", "TM. HỘI ĐỒNG THÀNH VIÊN", "CHỦ TỊCH HỘI ĐỒNG THÀNH VIÊN", "các thành viên công ty phải liên đới"):
    assert s in q2, (s, q2[:2500])
assert any("Biên bản họp" in c for c in cb2) or any("2 thành viên" in c for c in cb2), cb2
# công ty 2 TV: bước 1 gồm Quyết định HĐTV (Chủ tịch HĐTV ký) + Biên bản họp HĐTV + Giấy ủy quyền (theo yêu cầu của Phòng ĐKKD)
assert sorted(f2) == ["00_Danh_muc_ho_so_giai_the.docx", "1_Quyet_dinh_giai_the_doanh_nghiep_0300000001.docx", "2_Bien_ban_hop_hoi_dong_thanh_vien_giai_the_0300000001.docx",
                      "3_Giay_uy_quyen_nop_ho_so_0300000001.docx"], sorted(f2)
bb = van_ban(f2["2_Bien_ban_hop_hoi_dong_thanh_vien_giai_the_0300000001.docx"])
for s in ("BIÊN BẢN HỌP HỘI ĐỒNG THÀNH VIÊN", "chúng tôi gồm:", "CÔNG TY TNHH GIẢ ABC", "Chủ tịch hội đồng thành viên – Chủ tọa cuộc họp", "Vắng mặt: 0", "đủ điều kiện tiến hành họp hội đồng thành viên",
          "A. Lấy ý kiến thông qua các nội dung:", "2. Lý do giải thể: Hết thời hạn hoạt động", "Hợp đồng thuê văn phòng thanh lý", "Doanh nghiệp sử dụng 3 lao động.",
          "7. Các thành viên phải liên đới", "8. Nghị quyết, quyết định này phải được đăng", "B. Ý kiến đóng góp của thành viên dự họp:", "Hoàn toàn đồng ý với nội dung giải thể của công ty.",
          "C. Biểu quyết:", "đạt tỷ lệ 100% trên tổng số phiếu biểu quyết", "Số phiếu không tán thành: 0 phiếu", "D. Hội đồng thành viên quyết định", "Buổi họp kết thúc cùng ngày.",
          "người ghi biên bản và chủ tọa cuộc họp"):
    assert s in bb, (s, bb[:2500])
# thư ký (người ghi biên bản) mặc định = người được ủy quyền làm hồ sơ (uy_quyen.ho_ten)
assert "TRẦN THỊ B" in bb.split("Thư ký")[0][-300:] or "TRẦN THỊ B" in bb, bb[:1500]
assert "– Thư ký" in bb and bb.count("TRẦN THỊ B") >= 2, bb.count("TRẦN THỊ B")      # dòng thành phần dự họp + dưới phần ký
# giờ họp mặc định = 10 giờ 00 phút; cấp ngày = thời điểm góp vốn (thoi_han) trên GPKD; chữ ký thư ký = bên nhận ủy quyền (ben_b)
import re as _re
dm_ = dict(du2, thanh_vien={"ht": [{"ho_ten": "Nguyễn Văn A", "von": "800.000.000", "thoi_han": "2021-05-15"}, {"ho_ten": "Trần Thị B", "von": "200.000.000", "thoi_han": "15/05/2021"}]})
dm_["giai_the"] = {k: v for k, v in du2["giai_the"].items() if k not in ("gio_hop", "thu_ky")}
PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
z_, _n, _c = g.tao_ho_so(dm_, {"ben_b": PNG})
zz = zipfile.ZipFile(io.BytesIO(z_))
nm = next(n for n in zz.namelist() if n.startswith("2_Bien_ban"))
bb_ = van_ban(docx.Document(io.BytesIO(zz.read(nm))))
assert "vào lúc 10 giờ 00 phút" in bb_, bb_[:300]      # giờ họp mặc định 10 giờ 00 phút
assert bb_.count("Cấp ngày 15/05/2021") == 2, bb_[:1200]
assert zz.read(nm).count(b"") and zipfile.ZipFile(io.BytesIO(zz.read(nm))).read("word/document.xml").decode("utf8").count("<w:drawing") >= 1      # thư ký có ảnh chữ ký ben_b
# có danh sách thành viên + giờ họp + thư ký: ghi vốn, tỷ lệ, thư ký như bản biên bản mẫu
du3 = dict(du2, thanh_vien={"ht": [{"ho_ten": "Nguyễn Văn A", "von": "800.000.000"}, {"ho_ten": "Trần Thị B", "von": "200.000.000"}]},
           giai_the=dict(du2["giai_the"], gio_hop="21 giờ 14 phút", thu_ky="Đỗ Thái Hưng"))
f3b, _c, _t = tao(du3, {"chu_so_huu": None})
bb3 = van_ban(next(v for k, v in f3b.items() if k.startswith("2_Bien_ban")))
assert "Giấy chứng nhận phần vốn góp số 01, Cấp ngày ……" in bb3      # số mặc định 01; chưa có thời điểm góp vốn -> dấu chấm
for s in ("vào lúc 21 giờ 14 phút", "NGUYỄN VĂN A", "800.000.000VND chiếm tỷ lệ 80,000 % vốn điều lệ", "Thành viên góp vốn sở hữu 200.000.000VND chiếm tỷ lệ 20,000 %", "ĐỖ THÁI HƯNG", "Thư ký",
          "Số phiếu tán thành: 2 phiếu/2 phiếu"):
    assert s in bb3, (s, bb3[:2000])
# 2 thành viên không tạo giấy ủy quyền riêng khi 1TV (không thay đổi): 1 TV vẫn như cũ
assert not any(k.startswith("2_Bien_ban") for k in f)
# 2 TV không đánh dấu tao_uy_quyen: vẫn kèm Giấy ủy quyền
f2b, _c, _t = tao(dict(du2, tao_uy_quyen=False), {"chu_so_huu": None})
assert any(k.startswith("3_Giay_uy_quyen") for k in f2b) and any(k.startswith("2_Bien_ban") for k in f2b), sorted(f2b)
print("PASS 2: công ty 2 TV: Quyết định của HĐTV, nội dung tuỳ chỉnh, ký TM. HĐTV, kèm Giấy ủy quyền, cảnh báo biên bản họp.")

# thiếu thông tin -> cảnh báo, ô trống giữ dấu chấm (không lỗi)
f3, cb3, _t = tao({"loai": ["giai_the"], "dn": {"ten": "CÔNG TY GIẢ"}})
assert any("Số quyết định" in c for c in cb3) and any("ngày cấp" in c for c in cb3), cb3
print("PASS 3: thiếu thông tin vẫn soạn được, có cảnh báo.")

# công ty 2 TV xuất PDF: Quyết định + Biên bản họp GỘP CHUNG 1 file PDF (cần LibreOffice/Word + pymupdf; máy không có thì bỏ qua)
if g._timn_trinh_chuyen_pdf():
    zb, _tn, cbp = g.tao_ho_so(du3, {"chu_so_huu": None}, True)
    zf = zipfile.ZipFile(io.BytesIO(zb))
    pdfs = [n for n in zf.namelist() if n.lower().endswith(".pdf")]
    gop = [n for n in pdfs if "Quyet_dinh_va_Bien_ban_hop" in n]
    assert len(gop) == 1, (pdfs, cbp)
    assert not [n for n in pdfs if n.split("/")[-1].startswith(("1_Quyet_dinh_giai_the", "2_Bien_ban"))], pdfs       # không còn PDF rời của 2 file này
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    nd = pymupdf.open(stream=zf.read(gop[0]), filetype="pdf")
    txt_pages = len(nd)
    assert txt_pages >= 3, txt_pages
    print("PASS 4: công ty 2 TV: Quyết định + Biên bản họp HĐTV gộp 1 file PDF (%d trang)." % txt_pages)
print("\nALL DONE")
