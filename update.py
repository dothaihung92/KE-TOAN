# -*- coding: utf-8 -*-
"""
Tu dong cap nhat phan mem tu GitHub (repo Public).
- Tai TUNG FILE trong danh sach FILES ben duoi qua raw.githubusercontent.com,
  so byte voi file dang co tren may -> KHAC thi ghi de, GIONG thi bo qua.
- Danh sach FILES la co dinh (khong doi ten file goc). Neu sau nay them file
  moi vao du an, phai them duong dan file do vao FILES ben duoi.
- CHI dung raw.githubusercontent.com (khong dung api.github.com) vi
  raw.githubusercontent.com la CDN phuc vu file tinh, KHONG bi gioi han
  "60 request/gio" ma api.github.com ap dung cho may khong dang nhap - tranh
  loi "403 rate limit exceeded" hay gap khi khoi dong nhieu lan lien tuc.
- Khong bao gio lam treo phan mem: moi loi mang deu bo qua va chay tiep.

Tra ve exit code 10 neu start.bat bi thay doi (de start.bat tu khoi dong lai).
"""
import os, sys, ssl, urllib.request

OWNER  = "dothaihung92"
REPO   = "ke-toan"
BRANCH = "claude/invoice-retrieval-software-jidehw"

BASE = os.path.dirname(os.path.abspath(__file__))
RAW  = "https://raw.githubusercontent.com"

# Cac file cua phan mem lay tu repo (KHONG gom du lieu nguoi dung: data/,
# *.db, .env...). Sua/them file moi vao day khi du an co file moi.
FILES = [
    "update.py",
    "server.py",
    "requirements.txt",
    "start.bat",
    "start.sh",
    ".gitattributes",
    "static/index.html",
    "van_ban_lao_dong.py",
    "cccd_doc.py",
    "gpkd_soan.py",
    "gpkd_chuyen_doi.py",
    "gpkd_dieu_le.py",
    "gpkd_chi_nhanh.py",
    "gpkd_giai_the.py",
    "gpkd_tam_ngung.py",
    "gpkd_lap_cn.py",
    "sao_ke_nh.py",
    "goi_claude_cong_no.py",
    "goi_ai_xuat_kho.py",
    "thong_ke.py",
    "san_tmdt.py",
    "tien_ich_chrome/xuat_don_tmdt/manifest.json",
    "tien_ich_chrome/xuat_don_tmdt/dau.js",
    "tien_ich_chrome/xuat_don_tmdt/chay.js",
    "tien_ich_chrome/xuat_don_tmdt/tu_dong.js",
    "tien_ich_chrome/xuat_don_tmdt/nen2.js",
    "tien_ich_chrome/xuat_don_tmdt/misa.js",
    "tien_ich_chrome/xuat_don_tmdt/import_hd.js",
    "tien_ich_chrome/xuat_don_tmdt/import_hd_main.js",
    "tien_ich_chrome/xuat_don_tmdt/giu_blob.js",
    "tien_ich_chrome/xuat_don_tmdt/ngan_hang.js",
    "tien_ich_chrome/xuat_don_tmdt/thong_ke.js",
    "tien_ich_chrome/xuat_don_tmdt/thong_ke_trang.js",
    "tien_ich_chrome/xuat_don_tmdt/easyinvoice.js",
    "tien_ich_chrome/xuat_don_tmdt/easyinvoice_nhap.js",
    "templates/gpkd/TT121_2026_PL1.docx",
    "templates/gpkd/TT68_2025_PL1.docx",
    "templates/gpkd/Mau27_TT121_2026.docx",
    "templates/gpkd/Mau6_TT68_2025.docx",
    "templates/gpkd/nganh_cap4_QD27_2018.json",
    "templates/gpkd/nganh_cap4_QD36_2025.json",
    "templates/gpkd/dien_cong.js",
    "static/doi_chieu_ngan_hang.html",
    "templates/htkk_01gtgt_template.xml",
    "templates/htkk_05tncn_template.xml",
    "templates/htkk_01gtgt_tt89_template.xml",      # mẫu 01/GTGT Thông tư 89/2026 (từ kỳ Q4/2026)
    "templates/htkk_05tncn_tt89_template.xml",      # mẫu 05/KK-TNCN Thông tư 89/2026 (từ kỳ Q4/2026)
    "templates/cqt_catalogue.txt",
    "templates/cqt_dia_ban.txt",
    "license_core.py",
    "cap_phep_admin.py",
]

# raw.githubusercontent.com khong bi gioi han nhu api.github.com nen KHONG can
# cooldown de "tranh goi mang qua day" - truoc day co cooldown 180s khien
# nguoi dung tat/mo lai phan mem de kiem tra ban cap nhat (vd sau khi bao loi)
# trong vong 3 phut se bi BO QUA kiem tra, ngo la da chay ban moi nhung thuc
# te van dang chay ban CU -> gay nham lan kho chuan doan. Nay LUON kiem tra
# moi lan khoi dong cho chac chan.


_DUNG_CONG_CU_WINDOWS = bool(os.environ.get("HDDT_UPDATE_FORCE_CURL"))   # sau lan loi SSL dau tien: chuyen thang sang curl/PowerShell cho cac file con lai


def _ctx_ssl():
    """Uu tien truststore (kiem tra chung chi bang kho chung chi CUA WINDOWS, tu tai chung chi trung gian/goc con thieu) -
    may Windows cu hay bao 'CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate' voi ssl mac dinh cua Python."""
    try:
        import truststore
        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except Exception:
        return ssl.create_default_context()


def _tai_bang_curl(url, timeout):
    import shutil, subprocess
    exe = shutil.which("curl.exe") or shutil.which("curl")
    if not exe:
        raise RuntimeError("khong co curl")
    r = subprocess.run([exe, "-fsSL", "--max-time", str(timeout), url], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("curl loi %s" % r.returncode)
    return r.stdout


def _tai_bang_powershell(url, timeout):
    import subprocess, tempfile
    tmp = os.path.join(tempfile.gettempdir(), "hddt_update_%d.tmp" % os.getpid())
    cmd = ("[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; "
           "(New-Object Net.WebClient).DownloadFile('%s','%s')" % (url, tmp.replace("'", "''")))
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd], capture_output=True, timeout=timeout + 20)
    try:
        if r.returncode != 0 or not os.path.exists(tmp):
            raise RuntimeError("powershell loi %s" % r.returncode)
        with open(tmp, "rb") as f:
            data = f.read()
        if not data:
            raise RuntimeError("powershell tai rong")
        return data
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


def _tai_raw(path, timeout=20):
    global _DUNG_CONG_CU_WINDOWS
    url = f"{RAW}/{OWNER}/{REPO}/{BRANCH}/{path}"
    if not _DUNG_CONG_CU_WINDOWS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hddt-updater"})
            with urllib.request.urlopen(req, timeout=timeout, context=_ctx_ssl()) as r:
                return r.read()
        except Exception as e:
            if "CERTIFICATE" not in str(e).upper() and "SSL" not in str(e).upper():
                raise                      # loi mang binh thuong (mat mang...) -> khong doi cach tai
            _DUNG_CONG_CU_WINDOWS = True
            print("[update] Python bao loi chung chi SSL - chuyen sang tai bang cong cu cua Windows (curl/PowerShell)...")
    try:
        return _tai_bang_curl(url, timeout)
    except Exception:
        return _tai_bang_powershell(url, timeout)


def main():
    n = 0
    loi = 0
    startbat_changed = False
    for path in FILES:
        try:
            content = _tai_raw(path)
        except Exception as e:
            print(f"[update]  (bo qua {path}: {e})")
            loi += 1
            continue
        dest = os.path.join(BASE, path.replace("/", os.sep))
        # chi ghi khi noi dung khac (tranh ghi de vo ich)
        try:
            if os.path.exists(dest):
                with open(dest, "rb") as f:
                    if f.read() == content:
                        continue
        except Exception:
            pass
        try:
            d = os.path.dirname(dest)
            if d and not os.path.isdir(d):
                os.makedirs(d, exist_ok=True)
            with open(dest, "wb") as f:
                f.write(content)
            n += 1
            print(f"[update]  + {path}")
            if path.lower() == "start.bat":
                startbat_changed = True
            if path == "update.py" and not os.environ.get("HDDT_UPDATE_LAN2"):
                # update.py vua doi: chay lai BAN MOI de lay ca file moi them vao FILES (ban cu khong biet cac file nay)
                print("[update] update.py da doi - chay lai ban moi...")
                import subprocess
                env = dict(os.environ, HDDT_UPDATE_LAN2="1")
                return subprocess.call([sys.executable, os.path.abspath(__file__)], env=env)
        except Exception as e:
            print(f"[update]  (khong ghi duoc {path}: {e})")

    if n == 0 and loi == 0:
        print("[update] Phan mem da la ban moi nhat.")
    elif n == 0 and loi > 0:
        print(f"[update] Khong ket noi duoc GitHub ({loi} file) - chay tiep voi ban dang co san.")
    else:
        print(f"[update] Xong: da cap nhat {n} file.")
    return 10 if startbat_changed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"[update] Loi khong mong doi (chay tiep): {e}")
        sys.exit(0)
