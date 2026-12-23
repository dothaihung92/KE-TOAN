"""Lấy chi tiết dòng hàng NGAY trong lúc danh sách hóa đơn đang về (ca thật: 10.166 HĐ máy tính tiền, xong danh sách mới bắt đầu lấy 6.855 chi tiết)."""
import json, os, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

server.DATA_DIR = tempfile.mkdtemp(); server.DB_PATH = os.path.join(server.DATA_DIR, "t.db"); server.init_db()
cn = server.db(); cn.execute("INSERT INTO companies (ten, mst, password) VALUES ('A','0316267842','x')"); cn.commit(); cn.close()
server._tu_dong_ket_xuat_bao_cao = lambda *a, **k: None
server._tu_dong_lay_so_du_dau_ky_va_tinh_vat = lambda *a, **k: (None, None)
server._mo_trinh_duyet_captcha = lambda: None; server._dong_trinh_duyet_captcha = lambda d: None
server._cho_429 = lambda *a, **k: 0.05
server.CURRENT_SPEED = "fast"
N, MOI_TRANG = 60, 10


class Tra:
    def __init__(s, ma, d): s.status_code, s._d, s.text, s.headers, s.content = ma, d, json.dumps(d), {}, b""
    def json(s): return s._d
    def raise_for_status(s): pass


class Client(server.GDTClient):
    """Trang Thuế giả ở tầng HTTP: danh sách phân trang (mỗi trang chờ như lúc chờ captcha), chi tiết từng hóa đơn."""
    def __init__(s, cho_trang=0.25, che_do=""):
        super().__init__()
        s.token, s.cho_trang, s.che_do = "T1", cho_trang, che_do
        s.nk, s.k, s.dang_ds, s.som = {}, threading.Lock(), [False], [0]
        s.session = s.Phien(s)

    class Phien:
        headers = {}
        def __init__(s, c): s.c = c
        def close(s): pass
        def get(s, url, params=None, headers=None, timeout=None):
            c = s.c
            if "/invoices/detail" in url:
                time.sleep(0.02)
                so = params["shdon"]
                with c.k:
                    c.nk[so] = c.nk.get(so, 0) + 1
                    c.som[0] += c.dang_ds[0]
                if c.dang_ds[0] and c.che_do == "429": return Tra(429, {"message": "too many"})
                if c.dang_ds[0] and c.che_do == "ngat": raise ConnectionError("Connection reset by peer")
                if c.che_do == "401" and c.token == "T1": return Tra(401, {})
                return Tra(200, {"nbmst": "0316267842", "shdon": so, "hdhhdvu": [{"ten": "Hàng " + str(so)}]})
            trang = int(url.split("state=")[1]) if "state=" in url else 0
            c.dang_ds[0] = True
            time.sleep(c.cho_trang)
            if c.che_do == "401" and trang == 3: c.token = "T2"      # luồng danh sách vừa đăng nhập lại xong
            ds = [{"khmshdon": 1, "khhdon": "C26MAA", "shdon": i + 1, "nbmst": "0316267842", "nbten": "CTY A", "tdlap": "2026-10-05T00:00:00", "tthai": 1, "ttxly": 8,
                   "tgtcthue": 100, "tgtthue": 8, "tgtttbso": 108} for i in range(trang * MOI_TRANG, min(N, (trang + 1) * MOI_TRANG))]
            sau = trang + 1
            if sau * MOI_TRANG >= N: c.dang_ds[0] = False
            return Tra(200, {"datas": ds, "total": N, "state": sau if sau * MOI_TRANG < N else None})

    def _phien_mot_lan(s): return s.session
    def _ban_sao_phien_moi(s): 
        import copy
        return copy.copy(s)
    def query_invoices(s, tu, den, loai="sold", he_thong="query", progress=None, cancel_check=None, **k):
        ds, tong = s._fetch_paginated(f"https://x/api/{he_thong}/invoices/{loai}", "tdlap=ge=x", "a", MOI_TRANG, want_total=True, progress=progress, cancel_check=cancel_check)
        return ds, tong, [], []


def chay(c, body=None, xoa=True):
    if xoa:
        cn = server.db(); cn.execute("DELETE FROM invoices"); cn.commit(); cn.close()
    server.CLIENTS[1] = c; server.get_client = lambda cid: c
    server.FETCH_JOBS[1] = server._new_fetch_job()
    t = time.time()
    server._run_fetch_job(1, dict({"tu_ngay": "01/10/2026", "den_ngay": "31/10/2026", "loai_list": ["sold"], "he_thong_list": ["sco-query"]}, **(body or {})))
    cn = server.db(); r = cn.execute("SELECT shdon, detail_json FROM invoices").fetchall(); cn.close()
    ms = [str(m.get("text")) for m in server.FETCH_JOBS[1]["messages"]]
    assert not any(m.get("stage") == "error" for m in server.FETCH_JOBS[1]["messages"]), ms[-5:]
    assert len(r) == N and all(json.loads(x["detail_json"])["hdhhdvu"][0]["ten"] == "Hàng " + x["shdon"] for x in r), "phải đủ và ĐÚNG chi tiết từng hóa đơn"
    assert getattr(c, "hd_moi_cb", None) is None
    return time.time() - t, ms


server.time.sleep, _ngu = (lambda s, g=time.sleep: g(min(s, 0.25))), time.sleep      # rút ngắn các quãng nghỉ cố định
goc = f_so = server._so_luong_chi_tiet_som
server._so_luong_chi_tiet_som = lambda b, d: 0
cu, _ = chay(Client()); server._so_luong_chi_tiet_som = goc
c = Client(); moi, ms = chay(c)
assert c.som[0] >= N * .6 and max(c.nk.values()) == 1, (c.som, max(c.nk.values()))      # phần lớn lấy ngay lúc tra cứu, không hóa đơn nào lấy 2 lần
assert any("Đã lấy sẵn chi tiết dòng hàng của" in m for m in ms) and moi < cu, (cu, moi)
print(f"PASS 1: lấy ngay lúc tra cứu, không trùng ({c.som[0]}/{N} lấy trong lúc chờ danh sách; {cu:.1f}s -> {moi:.1f}s).")

for che_do, chu in (("429", "429"), ("ngat", "bị ngắt")):
    c = Client(che_do=che_do); _, ms = chay(c)
    assert any("ngừng sớm" in m and chu in m for m in ms) and c.som[0] <= 12, (c.som, ms[-6:])
    assert f_so({}, {}) == 0 and f_so({"batch": True}, {}) == 0      # vừa bị chặn: công ty kế tiếp / đang chạy song song cũng không lấy sẵn
    server._LayChiTietSom.CHAN["toi"] = 0
         # ngừng ngay, không dội thêm lệnh; bước lấy nốt vẫn lấy đủ
print("PASS 2: bị giới hạn tốc độ / ngắt kết nối -> tự ngừng sớm, danh sách không hỏng, bước lấy nốt vẫn đủ.")

c = Client(che_do="401"); chay(c)
assert not getattr(c, "_token_dead", False)
print("PASS 3: phiên hết hạn -> chờ luồng tra cứu đăng nhập lại rồi lấy tiếp, không đánh dấu phiên chính là chết.")

f = server._so_luong_chi_tiet_som
assert f({"loai_list": ["sold"]}, {"purchase": ["xml"], "sold": []}) == 4 and f({"loai_list": ["sold"]}, {"sold": ["xml"]}) == 0      # có tải XML -> không xen 2 loại lệnh (từng bị chặn IP)
assert f({"batch": True}, {}) == 2 and f({"batch": True, "loai_list": ["sold"]}, {"sold": ["xml"]}) == 0 and f({"chi_danh_sach": True}, {}) == 0
server.CURRENT_SPEED = "safe"; assert f({}, {}) == 0; server.CURRENT_SPEED = "fast"
print("PASS 4: không chạy khi có tải file XML / chỉ lấy danh sách / chế độ chậm & an toàn.")

c = Client(); chay(c, xoa=False)
assert sum(c.nk.values()) == 0
print("PASS 5: tra cứu lại, trạng thái không đổi -> không lấy lại chi tiết nào.")

# dừng giữa chừng: phần đã lấy được giữ cho lần sau
c = Client(); server.CLIENTS[1] = c; server.get_client = lambda cid: c
cn = server.db(); cn.execute("DELETE FROM invoices"); cn.commit(); cn.close()
server.FETCH_JOBS[1] = server._new_fetch_job()
threading.Timer(.9, lambda: server.FETCH_JOBS[1].update(cancel=True)).start()
server._run_fetch_job(1, {"tu_ngay": "01/10/2026", "den_ngay": "31/10/2026", "loai_list": ["sold"], "he_thong_list": ["sco-query"]})
da = sum(c.nk.values()); c2 = Client(); chay(c2)
assert da > 0 and sum(c2.nk.values()) <= N - da + 4, (da, sum(c2.nk.values()))
cn = server.db(); assert cn.execute("SELECT COUNT(*) FROM chi_tiet_som").fetchone()[0] == 0; cn.close()
print(f"PASS 6: dừng giữa chừng sau {da} hóa đơn -> lần sau chỉ lấy {sum(c2.nk.values())} hóa đơn còn lại.")

# HÀNG LOẠT: 3 công ty cùng lúc -> đều lấy sẵn, tổng số lệnh chi tiết cùng lúc vẫn <= 4
dang, dinh, kk = [0], [0], threading.Lock()
class C2(Client):
    def get_detail(s, *a, **k):
        with kk: dang[0] += 1; dinh[0] = max(dinh[0], dang[0])
        try: return super().get_detail(*a, **k)
        finally:
            with kk: dang[0] -= 1
cn = server.db()
for i in (2, 3): cn.execute("INSERT INTO companies (ten, mst, password) VALUES (?,?,'x')", (f"CTY{i}", "0316267842"))
cn.execute("DELETE FROM invoices"); cn.commit(); cn.close()
cs = {i: C2(cho_trang=.3) for i in (1, 2, 3)}; server.get_client = lambda cid: cs[cid]
dam_bao, server._dam_bao_du_chi_tiet_hoa_don = server._dam_bao_du_chi_tiet_hoa_don, lambda *a, **k: []      # chỉ đo phần lấy sẵn
server.BATCH_JOBS[5] = {"running": True, "total": 3, "done": 0, "current_list": [], "order": [1, 2, 3], "items": {i: {"cid": i, "ten": f"CTY{i}", "status": "wait"} for i in cs}}
server._batch_luu_db = lambda *a, **k: None
server._run_batch(5, [1, 2, 3], {"tu_ngay": "01/10/2026", "den_ngay": "31/10/2026", "loai_list": ["sold"], "he_thong_list": ["sco-query"], "batch": True, "so_luong": 3})
server._dam_bao_du_chi_tiet_hoa_don = dam_bao
cn = server.db(); r = {x[0]: x[1] for x in cn.execute("SELECT company_id, COUNT(detail_json) FROM invoices GROUP BY company_id")}; cn.close()
assert set(r) == {1, 2, 3} and min(r.values()) >= N * .4 and 2 <= dinh[0] <= 4, (r, dinh)
assert any("chi tiết dòng hàng" in k for k in server.FETCH_JOBS[2].get("tien_do", {}))      # màn hàng loạt hiện dòng tiến độ này cho từng công ty
print(f"PASS 7: hàng loạt 3 công ty cùng lúc — lấy sẵn {r}, cùng lúc cao nhất {dinh[0]} lệnh chi tiết.")
print("ALL DONE")
