// Tiện ích tự import EasyInvoice: trang chủ > Upload hóa đơn 78 > Tạo mới > chọn ký hiệu, bảng mã, file > Upload > đọc trạng thái (trang giả). Chạy: node tests/test_tien_ich_easyinvoice_nhap.js
const assert = require('assert'), fs = require('fs'), path = require('path');
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const js = fs.readFileSync(path.join(__dirname, '../tien_ich_chrome/xuat_don_tmdt/easyinvoice_nhap.js'), 'utf8');
const G = 'https://0300000001.easyinvoice.com.vn', TEN = 'XUAT_HOA_DON_X_0300000001_20261231_1000_EASYINVOICE.xlsx';
async function chay(b, { ds = [], kh = ['1C25TYY', '1C26TYY'], kq = 'Hoàn thành', nam = '26', mau = '', quayLai = '' }) {
  const ctx = await b.newContext(), gui = []; let v = { ten: TEN, b64: Buffer.from('PK\x03\x04thu').toString('base64'), ma: 'm', p: 1, nam, mau }, ket = null; const buoc = [];
  const up = t => `${t}<form method="post" enctype="multipart/form-data" action="/Transaction/Upload"><div class="alert">Chọn file .xlsx Upload lên hệ thống!</div><div class="form-group">Ký hiệu <span class="field-validation-error">Nhập thông tin!</span><select name="P"><option value="">Chọn mẫu số</option>${kh.map(k => `<option>${k}</option>`).join('')}</select></div><div class="form-group">Bảng mã<select name="B"><option value="">Chọn</option><option>TCVN3</option><option>Unicode</option></select></div><input type="file" name="F"><button>Upload dữ liệu</button></form>`;
  await ctx.exposeBinding('nen', (s, m) => {      // phần nền giả, giữ trạng thái qua các trang như chrome.storage.session
    if (m.loai === 'ei-vao') return v || {};
    if (m.loai === 'ei-buoc') { if (!v || (m.o.b === 3 && v.b === 3)) return { ok: false }; Object.assign(v, m.o); return { ok: true }; }
    if (m.loai === 'ei-xong') v = null;
    if (m.loai === 'ih-bao') { if (m.buoc) buoc.push(m.msg); else ket = m; }
    return {};
  });
  await ctx.addInitScript(js => { window.chrome = { runtime: { sendMessage: (m, f) => { window.nen(m).then(f); } } }; const t0 = window.setTimeout; window.setTimeout = (f, ms) => t0(f, ms / 10); addEventListener('DOMContentLoaded', () => (0, eval)(js)); }, js);
  await ctx.route('**/*', r => {
    const q = r.request(), p = new URL(q.url()).pathname, html = t => r.fulfill({ contentType: 'text/html; charset=utf-8', body: '<!doctype html><a href="/InvoiceIn/Upload">Nhập hóa đơn đầu vào</a><a href="/Transaction?TypeTran=78">Upload hóa đơn 78</a>' + t });
    if (q.method() === 'POST') { const b = (q.postDataBuffer() || Buffer.alloc(0)).toString('latin1'), ten = /filename="([^"]*)"/.exec(b)[1]; gui.push([ten, /name="P"\r\n\r\n(.*)\r/.exec(b)[1], /name="B"\r\n\r\n(.*)\r/.exec(b)[1]]); if (kq) ds.unshift([ten, 'Đang xử lý']); return html(quayLai ? up(quayLai) : "<script>location.href='/Transaction?TypeTran=78'</script>"); }
    if (p === '/Transaction') { const t = ds.map(d => `<tr><td>${d[0]}</td><td>${d[1]}</td></tr>`).join(''); ds.forEach(d => { if (d[1] === 'Đang xử lý') d[1] = kq; }); return html(`<div><a href="/Transaction/Upload?TypeTran=78">+ Tạo mới</a><table><tr><th>Tên file</th><th>Trạng thái</th></tr>${t}</table></div>`); }
    return html(p === '/Transaction/Upload' ? up('') : '');
  });
  const p = await ctx.newPage(); await p.goto(G + '/');
  for (let i = 0; i < 150 && !ket; i++) await new Promise(ok => setTimeout(ok, 100));
  await ctx.close(); return { gui, ket: ket || {}, buoc };
}
(async () => {
  const b = await chromium.launch(), L2 = TEN.replace('.xlsx', '_L2.xlsx');
  const [tot, trung, loi, lai, nam, mau, tuChoi, veUp] = await Promise.all([
    chay(b, { ds: [['Invoice_Upload_78.xlsx', 'Lỗi upload']] }), chay(b, { ds: [[TEN, 'Hoàn thành']] }), chay(b, { kq: 'Lỗi upload' }), chay(b, { ds: [[TEN, 'Lỗi upload']] }),
    chay(b, { nam: '27' }), chay(b, { kh: ['1C26TYY', '1C26TAA'], mau: '1C26TAA' }), chay(b, { quayLai: '<div class="alert alert-danger">File không đúng định dạng</div>', kq: '' }), chay(b, { quayLai: ' ' })]);
  assert.deepEqual(tot.gui, [[TEN, '1C26TYY', 'Unicode']]); assert.ok(tot.ket.ok, tot.ket.msg);
  assert.equal(trung.gui.length, 0, 'đã upload rồi: không upload lại'); assert.ok(!trung.ket.ok && /ĐÃ upload/.test(trung.ket.msg));
  assert.equal(loi.gui.length, 1); assert.ok(!loi.ket.ok && /Lỗi upload/.test(loi.ket.msg));
  assert.deepEqual(lai.gui, [[L2, '1C26TYY', 'Unicode']]); assert.ok(lai.ket.ok);
  assert.equal(nam.gui.length, 0); assert.ok(/không có ký hiệu hoá đơn năm 2027/.test(nam.ket.msg));
  assert.equal(mau.gui[0][1], '1C26TAA');
  assert.equal(tuChoi.gui.length, 1); assert.equal(tuChoi.ket.msg, 'EasyInvoice báo: File không đúng định dạng');
  assert.equal(veUp.gui.length, 1); assert.ok(veUp.ket.ok, 'quay về trang Upload, không báo lỗi: đọc danh sách, không upload lần hai');
  await b.close(); console.log('OK test_tien_ich_easyinvoice_nhap');
})().catch(e => { console.error(e); process.exit(1); });
