import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gpkd_soan as g

# Phòng ĐKKD: hồ sơ TNHH 2TV đổi người đại diện phải kèm "Quyết định của HĐTV về việc THAY ĐỔI NGƯỜI ĐẠI DIỆN theo pháp luật" (Điều 43 NĐ 168/2025), không phải "bầu Chủ tịch HĐTV".
moi = {"ho_ten": "ĐẶNG HOÀ TRÍ", "cccd": "080205003386", "ngay_sinh": "13/02/2005", "gioi_tinh": "Nam", "ngay_cap": "20/03/2021", "noi_cap": "Bộ Công An",
       "so_nha": "38 Đường số 5", "xa": "Phường An Lạc", "tinh": "TP Hồ Chí Minh", "chuc_danh": "Giám đốc"}
du = {"loai": ["chu_so_huu", "dai_dien"], "dn": {"ten": "CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI", "ma_so": "0317009837", "loai_hinh": "Công ty trách nhiệm hữu hạn hai thành viên trở lên",
      "ngay_lap": "06/12/2026", "dia_danh": "TP. Hồ Chí Minh"},
      "hien_tai": {"dd_ho_ten": "LẠC TƯ KHIẾT", "dd_chuc_danh": "Chủ tịch Hội đồng thành viên kiêm Giám đốc", "chu_so_huu": "LẠC TƯ KHIẾT"},
      "dai_dien": [moi], "chu_tich_moi": "m0", "thanh_vien": {"ht": [{"ho_ten": "LẠC TƯ KHIẾT", "cccd": "1", "gioi_tinh": "Nữ", "von": "1.000.000", "bo": True}], "moi": [dict(moi, von="1.000.000")]}}
t = lambda d: [p.text for p in d.paragraphs if p.text.strip()]
tx = t(g.soan_quyet_dinh(du, {}))
assert "Về việc bầu Chủ tịch Hội đồng thành viên và thay đổi người đại diện theo pháp luật" in tx, tx[:8]
assert any("(Điều 43)" in x for x in tx)
assert "Điều 1: Bầu Chủ tịch Hội đồng thành viên" in "\n".join(tx) and any("Thay đổi người đại diện theo pháp luật của Công ty" in x and x.startswith("Điều ") for x in tx)
assert any("thôi làm người đại diện" in x and "ĐẶNG HOÀ TRÍ" in x for x in tx)
# chỉ đổi người đại diện (không chọn Chủ tịch mới): tiêu đề "thay đổi người đại diện theo pháp luật"
tx_dd = t(g.soan_quyet_dinh(dict(du, chu_tich_moi=""), {}))
assert "Về việc thay đổi người đại diện theo pháp luật" in tx_dd
print("PASS 1: TNHH 2TV đổi người đại diện -> Quyết định 'bầu Chủ tịch HĐTV và thay đổi người đại diện theo pháp luật' (tiêu đề có cả bầu Chủ tịch HĐTV khi có chọn Chủ tịch mới), căn cứ Điều 43 NĐ 168/2025.")
# không đổi người đại diện: vẫn quyết định bầu Chủ tịch như cũ
du2 = dict(du, loai=["chu_so_huu"]); tx2 = t(g.soan_quyet_dinh(du2, {}))
assert "Về việc bầu Chủ tịch Hội đồng thành viên" in tx2 and not any("(Điều 43)" in x for x in tx2)
print("PASS 2: không đổi người đại diện thì giữ Quyết định bầu Chủ tịch HĐTV.")
