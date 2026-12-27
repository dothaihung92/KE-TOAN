# Hóa đơn in ngày lập 01/10 bị ghi 30/09: trang Thuế trả ngày theo giờ quốc tế (17:00 hôm trước), phần mềm cắt chuỗi mà không đổi múi giờ.
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

f = server._tdlap_vn
assert f("2026-09-30T17:00:00Z") == "2026-10-01T00:00:00" and f("2025-12-31T17:00:00.000Z") == "2026-01-01T00:00:00"
assert f("2026-09-30T17:00:00+00:00") == "2026-10-01T00:00:00" and f("2026-09-30T17:00:00") == "2026-10-01T00:00:00"
assert f("2026-07-01T00:00:00Z") == "2026-07-01T07:00:00" and f("2026-09-30T00:00:00") == "2026-09-30T00:00:00"      # không đổi ngày
assert f("2026-10-01T00:00:00+07:00")[:10] == "2026-10-01" and f("2026-10-01") == "2026-10-01" and f(None) is None and f("") == ""
assert f("2026-09-29T23:30:00")[:10] == "2026-09-29"                                                                # giờ thường không múi: giữ
print("PASS 1: đổi giờ quốc tế sang giờ Việt Nam, ngày không kèm múi giờ giữ nguyên.")

# dữ liệu đã lưu từ trước được sửa khi mở phần mềm; chạy lại không đổi gì
tmp = tempfile.mkdtemp(); server.DB_PATH = os.path.join(tmp, "t.db"); server.init_db()
cn = server.db()
for i, t in enumerate(("2026-09-30T17:00:00Z", "2026-09-30T00:00:00", "2026-10-05T00:00:00", "2026-08-31T17:00:00")):
    cn.execute("INSERT INTO invoices (company_id, loai, khhdon, shdon, tdlap) VALUES (1,'purchase','K26TAN',?,?)", (str(i), t))
cn.commit(); cn.close()
server.init_db()
cn = server.db(); ds = [r[0][:10] for r in cn.execute("SELECT tdlap FROM invoices ORDER BY CAST(shdon AS INT)")]
assert ds == ["2026-10-01", "2026-09-30", "2026-10-05", "2026-09-01"], ds
assert server._sua_tdlap_gio_vn(cn) == 0
cn.close()
print("PASS 2: hóa đơn đã lưu được đổi ngày đúng, chạy lại không đổi thêm.")

# chi tiết hóa đơn (không mã, không có file XML) cũng ra ngày Việt Nam
rows = server._parse_detail_json({"khhdon": "K26TAN", "shdon": "2233014", "tdlap": "2026-09-30T17:00:00Z", "nbmst": "0300555450",
                                  "hdhhdvu": [{"ten": "Dầu", "thtien": 1000000}]})
assert rows and str(rows[0]["ngay"]).startswith("2026-10-01"), rows[:1]
src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py"), encoding="utf-8").read()
assert '_tdlap_vn(inv.get("tdlap")),' in src, "lúc lưu kết quả tra cứu phải đổi ngày"
print("PASS 3: chi tiết hóa đơn và lúc lưu kết quả tra cứu dùng ngày Việt Nam.\nALL DONE")
