import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# Hộp Save As của Chrome (Chrome bật "Hỏi vị trí lưu từng tệp"): phần mềm tự bấm Save, lưu ra Desktop. Kiểm thử bằng đối tượng giả (không cần Windows).
class Gia:
    def __init__(self, cua_so): self.cs, self.log = cua_so, []
    def cua_so_cao_nhat(self): return list(self.cs)
    def lop(self, h): return self.cs[h]["lop"]
    def tieu_de(self, h): return self.cs[h]["tieu_de"]
    def duong_dan_exe(self, h): return self.cs[h]["exe"]
    def con(self, h): return self.cs[h]["con"]
    def dat_chu(self, h, t): self.log.append(("chu", h, t))
    def nut_save(self, h): return self.cs[h].get("nut", 0)
    def bam(self, n): self.log.append(("bam", n))
    def gui_enter(self, h): self.log.append(("enter", h))

def hop(exe="C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe", tieu_de="Save As", ten="Tất cả đơn hàng-2026-12-20-19_46.xlsx", lop="#32770", nut=77):
    return {"lop": lop, "tieu_de": tieu_de, "exe": exe, "nut": nut, "con": [(5, "Button", "&Save"), (6, "Edit", ten), (7, "Edit", "Search Desktop")]}

dt = tempfile.mkdtemp()
# 1) hộp Save As của Chrome, file Excel -> đổi đường dẫn về Desktop rồi bấm Save
server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
a = Gia({100: hop()})
assert server._bam_save_chrome_neu_co(dt, a) == "Tất cả đơn hàng-2026-12-20-19_46.xlsx"
assert a.log == [("chu", 6, os.path.join(dt, "Tất cả đơn hàng-2026-12-20-19_46.xlsx")), ("bam", 77)], a.log
# 2) vừa bấm hộp này rồi (Chrome chưa kịp đóng) -> không bấm lại
assert server._bam_save_chrome_neu_co(dt, a) is None and len(a.log) == 2
# 3) KHÔNG đụng hộp của phần mềm khác (Word/Excel...), hộp không phải Save As, hoặc file không phải Excel/CSV
for ten_loi, c in (("khác chrome", hop(exe="C:\\\\Program Files\\\\Microsoft Office\\\\WINWORD.EXE")), ("không phải Save As", hop(tieu_de="Open")),
                   ("file .docx", hop(ten="Bao cao.docx"))):
    server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
    g = Gia({200: c})
    assert server._bam_save_chrome_neu_co(dt, g) is None and g.log == [], (ten_loi, g.log)
# 4) tiêu đề tiếng Việt
server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
g = Gia({300: hop(tieu_de="Lưu thành", ten="a.csv")})
assert server._bam_save_chrome_neu_co(dt, g) == "a.csv"
# 5) không tìm thấy nút Save (GetDlgItem trả 0, không có Button tên Save) -> gửi phím Enter vào ô tên file; tìm nút theo tên khi ID không khớp
server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
g = Gia({400: hop(nut=0)}); g.cs[400]["con"] = [(6, "Edit", "a.xlsx")]
assert server._bam_save_chrome_neu_co(dt, g) == "a.xlsx" and g.log[-1] == ("enter", 6), g.log
server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
g = Gia({401: hop(nut=0)}); g.cs[401]["con"] = [(5, "Button", "&Lưu"), (6, "Edit", "a.xlsx")]
assert server._bam_save_chrome_neu_co(dt, g) == "a.xlsx" and g.log[-1] == ("bam", 5), g.log
# 6) chẩn đoán: có thông tin hộp tìm thấy (kể cả hộp bị bỏ qua) để hỗ trợ khi không tự bấm được
g = Gia({500: hop(exe="C:\\\\x\\\\other.exe")})
server._BAM_SAVE_GAN_NHAT.update(hwnd=None, luc=0.0)
assert server._bam_save_chrome_neu_co(dt, g) is None and server._BAM_SAVE_GAN_NHAT["chan_doan"][0]["exe"].endswith("other.exe")
print("PASS: tự bấm Save hộp Save As của Chrome (file Excel/CSV), lưu ra Desktop; không đụng hộp của phần mềm khác.")
