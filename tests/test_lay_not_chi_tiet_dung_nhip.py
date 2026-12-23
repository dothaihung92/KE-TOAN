"""Bước "lấy nốt chi tiết dòng hàng": đúng nhịp trang Thuế cho phép, không thử dồn khi bị 429, lưu dần, dừng được; và KHÔNG chạy xen lúc tra danh sách
(ca thật build .647: chi tiết song song làm danh sách bị 429 liên tục, 13 phút chưa xong tháng nào)."""
import os, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

server.DATA_DIR = tempfile.mkdtemp(); server.DB_PATH = os.path.join(server.DATA_DIR, "t.db"); server.init_db()
cn = server.db(); cn.execute("INSERT INTO companies (ten, mst, password) VALUES ('A','0316267842','x')"); cn.commit(); cn.close()
server._tu_dong_ket_xuat_bao_cao = lambda *a, **k: None
server._tu_dong_lay_so_du_dau_ky_va_tinh_vat = lambda *a, **k: (None, None)
server._mo_trinh_duyet_captcha = lambda: None; server._dong_trinh_duyet_captcha = lambda d: None
server.CURRENT_SPEED = "fast"; server._cho_429 = lambda *a, **k: .05
_ngu = time.sleep; server.time.sleep = lambda s: _ngu(min(s, .06))
N = 60


class Client(server.GDTClient):
    def __init__(s, che_do=""):
        super().__init__(); s.token, s.che_do, s.goi, s.xml, s.dang_ds, s.som, s.k = "T", che_do, [], 0, False, 0, threading.Lock()
    def query_invoices(s, tu, den, **k):
        s.dang_ds = True; _ngu(.3); s.dang_ds = False
        return [{"khmshdon": 1, "khhdon": "C26MAA", "shdon": i + 1, "nbmst": "0316267842", "nbten": "A", "tdlap": "2026-10-05T00:00:00", "tthai": 1, "ttxly": 8} for i in range(N)], N, [], []
    def get_detail(s, nbmst, khh, km, sho, ht="query", max_retry=None, cho_khi_429=True, loai=None):
        with s.k:
            s.goi.append((str(sho), ht)); n = len(s.goi); s.som += s.dang_ds
        s._ghi_loi_chi_tiet("")
        if s.che_do == "429" and n % 3 == 0 or s.che_do == "429mai": s._ghi_loi_chi_tiet("HTTP 429: too many"); return None
        if s.che_do == "401" and n == 20: s._token_dead = True
        if s.che_do == "401" and s._token_dead: s._ghi_loi_chi_tiet("HTTP 401"); return None
        if s.che_do == "huy" and n == 30: server.FETCH_JOBS[1]["cancel"] = True
        _ngu(.003)
        return {"nbmst": nbmst, "hdhhdvu": [{"ten": f"Hàng {sho}"}]}
    def download_xml(s, *a, **k): s.xml += 1; return None


def chay(c, xoa=True):
    cn = server.db()
    if xoa: cn.execute("DELETE FROM invoices")
    cn.commit(); cn.close()
    server.get_client = lambda cid: c
    server.FETCH_JOBS[1] = server._new_fetch_job()
    server._run_fetch_job(1, {"tu_ngay": "01/10/2026", "den_ngay": "31/10/2026", "loai_list": ["sold"], "he_thong_list": ["sco-query"]})
    cn = server.db(); co = sum(1 for r in cn.execute("SELECT shdon, detail_json d FROM invoices") if r["d"] and f'Hàng {r["shdon"]}"' in r["d"]); cn.close()
    return co, [str(m.get("text")) for m in server.FETCH_JOBS[1]["messages"]]


c = Client(); co, _ = chay(c)
assert co == N and c.som == 0 and len(c.goi) == N
print("PASS 1: không lấy chi tiết xen lúc tra danh sách; mỗi hóa đơn gọi đúng 1 lần.")

c = Client("429"); co, ms = chay(c)
assert co == N and c.xml == 0 and {h for _, h in c.goi} == {"sco-query"} and len(c.goi) <= N * 1.6, len(c.goi)      # bị giới hạn: chỉ gọi lại đúng lệnh cũ, không đổi hệ thống / tải XML
assert any("giới hạn tốc độ (429)" in m for m in ms if "Đang lấy nốt" in m)
print(f"PASS 2: bị 429 vẫn lấy đủ, không thử dồn ({len(c.goi)} lệnh cho {N} hóa đơn), màn hình ghi rõ số lần bị giới hạn.")

ok_dn = []
def dn(cid, **k): ok_dn.append(1); c.che_do, c._token_dead = "", False; return True, "ok", 1, []
server._tu_dong_dang_nhap = dn
c = Client("401"); co, _ = chay(c)
assert co == N and len(ok_dn) == 1
print("PASS 3: hết phiên giữa chừng -> đăng nhập lại 1 lần rồi lấy tiếp cho đủ.")

c = Client("huy"); co, ms = chay(c)
assert 25 <= co < N and len(c.goi) <= 36 and any("Đã dừng theo yêu cầu" in m for m in ms), (co, len(c.goi), ms[-3:])
c2 = Client(); co2, _ = chay(c2, xoa=False)
assert co2 == N and len(c2.goi) == N - co
print(f"PASS 4: bấm dừng -> ngừng gọi ngay, giữ {co} hóa đơn đã lấy; lần sau chỉ lấy {len(c2.goi)} hóa đơn còn lại.")

n = server._NhipGoi(); server._cho_429 = lambda *a, **k: 2
n.bi_429(); g1 = n.gian; n.bi_429(); assert n.gian == g1 and n.ke_tiep - time.time() > 1.8      # cùng 1 đợt chỉ giãn 1 lần, mọi luồng nghỉ 2 giây
for _ in range(20): n.luc_429 = 0; n.bi_429()
assert n.gian == 4
for _ in range(300): n.duoc()
assert n.gian == 0
print("PASS 5: giữ nhịp — bị giới hạn thì giãn (tối đa 4 giây/lệnh), trôi chảy thì nhanh dần lại.\nALL DONE")
