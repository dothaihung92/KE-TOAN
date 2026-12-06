import io, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gpkd_soan as g

# Thành viên rời công ty mà KHÔNG chọn "Chuyển phần sang" (ảnh PHẨM LỢI: LẠC TƯ KHIẾT rời, ĐẶNG HOÀ TRÍ vào 3.940.000.000) vẫn phải có Hợp đồng chuyển nhượng.
TV = {"ht": [{"ho_ten": "NINH DIỄM MỸ", "cccd": "079193014177", "von": "60.000.000"},
             {"ho_ten": "LẠC TƯ KHIẾT", "cccd": "079187036516", "von": "3.940.000.000", "bo": True}],
      "moi": [{"ho_ten": "ĐẶNG HOÀ TRÍ", "cccd": "080205003386", "von": "3940000000"}]}
cap = g._cac_cap_chuyen_nhuong(TV)
assert len(cap) == 1 and cap[0][0]["ho_ten"] == "LẠC TƯ KHIẾT" and cap[0][1]["ho_ten"] == "ĐẶNG HOÀ TRÍ", cap
print("PASS 1: rời công ty + 1 thành viên mới -> suy ra Hợp đồng chuyển nhượng LẠC TƯ KHIẾT -> ĐẶNG HOÀ TRÍ.")

# nhiều người mới: chỉ ghép khi đúng 1 người có phần vốn bằng phần vốn của người rời; không khớp thì không đoán
tv2 = {"ht": TV["ht"], "moi": [{"ho_ten": "A", "von": "1.000.000.000"}, {"ho_ten": "B", "von": "3.940.000.000"}]}
c2 = g._cac_cap_chuyen_nhuong(tv2)
assert len(c2) == 1 and c2[0][1]["ho_ten"] == "B", c2
tv3 = {"ht": TV["ht"], "moi": [{"ho_ten": "A", "von": "1.000.000.000"}, {"ho_ten": "B", "von": "2.940.000.000"}]}
assert g._cac_cap_chuyen_nhuong(tv3) == []
# đã chọn chuyển cho ai thì giữ nguyên lựa chọn
tv4 = {"ht": [dict(TV["ht"][0]), dict(TV["ht"][1], chuyen_cho="h0")], "moi": TV["moi"]}
c4 = g._cac_cap_chuyen_nhuong(tv4)
assert len(c4) == 1 and c4[0][1]["ho_ten"] == "NINH DIỄM MỸ", c4
print("PASS 2: nhiều người mới chỉ ghép khi phần vốn khớp duy nhất; đã chọn người nhận thì giữ nguyên.")

du = {"loai": ["chu_so_huu"], "dn": {"ten": "CÔNG TY TNHH THƯƠNG MẠI PHẨM LỢI", "ma_so": "0317009837", "loai_hinh": "Công ty trách nhiệm hữu hạn hai thành viên trở lên", "ngay_lap": "06/12/2026"},
      "hien_tai": {"dd_ho_ten": "LẠC TƯ KHIẾT"}, "thanh_vien": TV}
zb, _, _ = g.tao_ho_so(du, {})
ten = zipfile.ZipFile(io.BytesIO(zb)).namelist()
assert any(n.startswith("Hop_dong_chuyen_nhuong_phan_von_gop_1_") for n in ten), ten
print("PASS 3: gói hồ sơ có Hợp đồng chuyển nhượng phần vốn góp.")
