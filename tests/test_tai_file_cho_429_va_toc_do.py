import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

class R:
    def __init__(s, c, h=None): s.status_code = c; s.headers = h or {}; s.content = b"PK\x03\x04"; s.text = ""
    def json(s): return {"shdon": "1"}
def client(ds):
    ds = list(ds)
    class P:
        def get(s, *a, **k):
            x = ds.pop(0)
            if isinstance(x, Exception): raise x
            return x
        def close(s): pass
    c = server.GDTClient.__new__(server.GDTClient); c._http11 = True; c._phien_mot_lan = lambda: P(); return c
ngu = []; goc = server.time.sleep; server.time.sleep = ngu.append
try:
    # 12 lần 429 liên tiếp (nhiều hơn retry_max) -> mỗi lần nghỉ ĐÚNG 2 giây, không theo Retry-After, KHÔNG bỏ sót file
    c = client([R(429, {"Retry-After": "60"})] * 12 + [R(200)])
    assert c.download_xml("1", "C", 1, "1") == b"PK\x03\x04" and ngu == [2] * 12, ngu
    assert c.thong_ke_tai()["429"] == 12 and c.thong_ke_tai()["ok"] == 1
    ngu.clear(); c = client([R(429)] * 12 + [R(200)])
    assert c.get_detail("1", "C", 1, "1") == {"shdon": "1"} and ngu == [2] * 12, ngu
    # bên gọi giới hạn max_retry -> vẫn dừng đúng số lượt; chế độ nhanh vẫn bỏ ngay
    ngu.clear(); assert client([R(429)] * 5).download_xml("1", "C", 1, "1", max_retry=2) is None and ngu == [2, 2]
    ngu.clear(); assert client([R(429)] * 5).get_detail("1", "C", 1, "1", max_retry=2) is None and ngu == [2, 2]
    ngu.clear(); assert client([R(429)]).get_detail("1", "C", 1, "1", cho_khi_429=False) is None and ngu == []
    # rớt kết nối: giữ cách chờ tăng dần (không dồn dập), có giới hạn số lần
    ngu.clear(); c = client([ConnectionError("x")] * 3 + [R(500), R(200)])
    assert c.download_xml("1", "C", 1, "1") and ngu == sorted(ngu[:3]) + ngu[3:] and len(set(ngu[:3])) == 3, ngu
    assert c.thong_ke_tai()["mang"] == 3 and c.thong_ke_tai()["http"] == 1
    n = server.SP()["retry_max"]; assert client([R(500)] * (n + 5)).download_xml("1", "C", 1, "1") is None
    # 429 mãi -> dừng theo tổng thời gian, không treo
    gio = [1000.0]; g_t = server.time.time; server.time.time = lambda: gio[0]
    server.time.sleep = lambda s: gio.__setitem__(0, gio[0] + s)
    try: assert client([R(429)] * 500).download_xml("1", "C", 1, "1") is None and 150 < gio[0] - 1000 < 160
    finally: server.time.time = g_t
finally:
    server.time.sleep = goc
k0 = {"ok": 0, "giay_ok": 0.0, "429": 0, "mang": 0, "http": 0}
t = server._mo_ta_toc_do_tai([(0, 0), (60, 46)], k0, {"ok": 46, "giay_ok": 920.0, "429": 7, "mang": 0, "http": 0})
assert "46 file/phút" in t and "mất 20.0 giây" in t and "(429) 7 lần" in t and "rớt" not in t, t
assert server._mo_ta_toc_do_tai([(0, 0)], k0, k0) == ""
print("PASS: tải file/chi tiết gặp 429 nghỉ đúng 2 giây, không bỏ sót file, có điểm dừng; dòng tiến độ nói rõ tốc độ và nguyên nhân chậm.")
