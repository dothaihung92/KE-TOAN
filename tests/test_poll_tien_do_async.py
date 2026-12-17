import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s

# Thanh tiến độ tra cứu / hộp captcha: đường dẫn API chạy async (không xếp hàng chờ luồng chung khi máy chủ bận); hàm đồng bộ giữ nguyên để gọi trực tiếp.
for path, ep in (("/api/fetch-status/{cid}", s.fetch_status_api), ("/api/tra-cuu-captcha", s.tra_cuu_captcha_dang_cho_api),
                 ("/api/tra-cuu-captcha/{cid}", s.tra_cuu_captcha_tra_loi_api)):
    r = [x for x in s.app.routes if getattr(x, "path", "") == path and getattr(x, "endpoint", None) is ep]
    assert len(r) == 1 and inspect.iscoroutinefunction(ep), path
assert s.fetch_status(987654)["no_job"] and not inspect.iscoroutinefunction(s.fetch_status)
print("PASS: fetch-status / tra-cuu-captcha chạy async; hàm đồng bộ vẫn gọi trực tiếp được.")
