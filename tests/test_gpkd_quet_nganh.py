"""Ngành nghề: nút lấy dữ liệu GPKD lấy cả tên ngành và chi tiết; mục "Bỏ ngành" lọc mã đã chọn và hiện đủ thông tin."""
import json, os, subprocess, sys, tempfile
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
import server

JS = r"""
const { chromium } = require('playwright'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const pg = await b.newPage({ viewport: { width: 1300, height: 900 } });
  const hang = (ma, ten, ct) => `<tr><td>${ma}</td><td>${ten}<br><textarea disabled>${ct}</textarea></td><td>Không</td></tr>`;
  await pg.setContent('<div>Ngành nghề kinh doanh</div><table><tr><th>Mã số ngành</th><th>Tên ngành</th><th>Ngành chính</th></tr>'
    + hang('1622', 'Sản xuất đồ gỗ xây dựng', '(không hoạt động tại trụ sở)') + hang('4101', 'Xây dựng nhà để ở', '') + '</table>');
  const cap = await pg.evaluate('(function(){' + fs.readFileSync(process.env.QUET, 'utf8') + '; return quet(document).cap})()');

  const ui = await b.newPage({ viewport: { width: 1300, height: 900 } });
  await ui.goto('file://' + process.env.INDEX);
  await ui.evaluate(() => {
    current = 7; gpkdCid = 7; gpkdKhoi = []; gpkdNap = async () => {};
    api = async (p) => p.startsWith('/api/gpkd-soan/nganh') ? { nganh: [['1622', 'Sản xuất đồ gỗ xây dựng'], ['4101', 'Xây dựng nhà để ở'], ['4663', 'Bán buôn mô tô, xe máy'], ['4673', 'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng']], nguon: '' } : (p.startsWith('/api/gpkd-soan/mau') ? { bien: {}, mau_rieng: [] } : {});
    for (const id of ['nhapLieuHome', 'nhapLieuContent', 'nhapLieuBody']) if (!document.getElementById(id)) { const d = document.createElement('div'); d.id = id; document.body.appendChild(d); }
  });
  await ui.evaluate('moSoanGpkd()');
  await ui.waitForSelector('#ssL_nganh', { state: 'attached' });
  await ui.evaluate(() => {
    ssHienTrang = { nganh: [{ ma: '1622', ten: '', chi_tiet: '(không hoạt động tại trụ sở)' }, { ma: '4101', ten: 'Xây dựng nhà để ở', chi_tiet: '' }] };
    document.getElementById('ssL_nganh').checked = true; ssHienCacMuc(); ssVeNganh();
  });
  await ui.waitForFunction(() => ssDmNganh.length > 0);
  await ui.evaluate(() => { ssNganh.them = [{ ma: '4663', ten: 'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng', chi_tiet: '' }]; ssVeNganh(); });
  const canh = await ui.evaluate(() => document.getElementById('ssn_them_0_cb').textContent);
  await ui.evaluate(() => document.querySelector('#ssn_them_0_cb button').click());
  const doi = await ui.evaluate(() => [document.getElementById('ssn_them_0_ma').value, document.getElementById('ssn_them_0_cb').textContent]);
  const chon = () => ui.evaluate(() => [...document.querySelectorAll('#ssChonBo option')].slice(1).map(o => o.textContent));
  const dau = await chon();
  await ui.evaluate(() => { const s = document.getElementById('ssChonBo'); s.value = '0'; s.onchange(); });
  const sau = await chon();
  const dong = await ui.evaluate(() => ['ma', 'ten', 'ct'].map(k => document.getElementById('ssn_bo_0_' + k).value));
  await ui.evaluate(() => { ssNganh.bo.splice(0, 1); ssVeNganh(); });
  console.log('@@' + JSON.stringify({ cap, canh, doi, dau, sau, dong, xoa: await chon() }));
  await b.close();
})();
"""
tmp = tempfile.mkdtemp()
f, q = os.path.join(tmp, "t.js"), os.path.join(tmp, "quet.js")
open(f, "w", encoding="utf-8").write(JS)
open(q, "w", encoding="utf-8").write(server._JS_DKKD_QUET)
env = dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules", QUET=q, INDEX=os.path.join(_REPO_ROOT, "static", "index.html"))
if os.path.exists("/opt/pw-browsers/chromium"):
    env["CHROME"] = "/opt/pw-browsers/chromium"
p = subprocess.run(["node", f], capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
dd = [x for x in p.stdout.splitlines() if x.startswith("@@")]
assert dd, p.stdout + p.stderr
r = json.loads(dd[0][2:])
d = {c[0]: c[1] for c in r["cap"]}
assert d["Ngành nghề kinh doanh #1 - Tên ngành"] == "Sản xuất đồ gỗ xây dựng", d
assert d["Ngành nghề kinh doanh #1 - Chi tiết (Tên ngành)"] == "(không hoạt động tại trụ sở)", d
assert d["Ngành nghề kinh doanh #2 - Tên ngành"] == "Xây dựng nhà để ở" and "Ngành nghề kinh doanh #2 - Chi tiết (Tên ngành)" not in d, d
print("PASS 1: nút lấy dữ liệu lấy đủ tên ngành và chi tiết ngành.")
assert len(r["dau"]) == 2 and len(r["sau"]) == 1 and r["sau"][0].startswith("4101") and len(r["xoa"]) == 2, r
assert r["dong"] == ["1622", "Sản xuất đồ gỗ xây dựng", "(không hoạt động tại trụ sở)"], r
print("PASS 2: bỏ ngành — mã đã chọn biến khỏi khung, dòng chọn đủ tên + chi tiết, xoá dòng thì hiện lại.")
assert "4673" in r["canh"] and r["doi"] == ["4673", ""], r
print("PASS 3: mục bổ sung — mã cũ được cảnh báo, bấm đổi sang mã mới.")
