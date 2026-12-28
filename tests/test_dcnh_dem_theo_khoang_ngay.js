// Chọn khoảng ngày ở màn "Xác nhận kết quả" -> mọi số đếm giao dịch (Tất cả/Chờ/AI…) chỉ tính trong khoảng đó.
const fs = require('fs'), path = require('path'), assert = require('assert');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function ham(ten) {
  const a = html.indexOf('function ' + ten + '('); assert(a >= 0, ten);
  let i = html.indexOf('{', a), d = 0;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}' && !--d) break; }
  return html.slice(a, i + 1);
}
const a = html.indexOf('const rowsKy ='), b = html.indexOf('const getBest', a);
assert(a > 0 && b > a);
const dem = new Function('rows', 'dateFrom', 'dateTo', 'laAiClaude', ham('ngayVNThanhISO') + ham('ngayTrongKhoang') + html.slice(a, b)
  + 'return {tat: rowsKy.length, cho: pending, ai: aiOk, tu: autoOk, tay: manualOk, sai: rejected};');
const ai = r => !!(r.ai && r.ai.nguon === 'claude');
const r = (date, them) => Object.assign({ tx: { date }, confirmed: '' }, them);
const rows = [r('21/01/2022'), r('25/01/2022'), r('02/03/2022', { confirmed: 'yes', ai: { nguon: 'claude' } }), r('05/02/2024'),
  r('06/02/2024', { confirmed: 'yes' }), r('07/02/2025', { confirmed: 'yes', manualConfirm: true }), r('08/02/2025', { confirmed: 'no' })];
assert.deepStrictEqual(dem(rows, '', '', ai), { tat: 7, cho: 3, ai: 1, tu: 1, tay: 1, sai: 1 });
assert.deepStrictEqual(dem(rows, '2022-01-01', '2022-12-31', ai), { tat: 3, cho: 2, ai: 1, tu: 0, tay: 0, sai: 0 });
for (const s of ['["all", "Tất cả " + rowsKy.length]', 'demKy(isNameMatchRow)', 'demKy(isAmtMatchRow)', 'filtered.length, "/", rowsKy.length', 'rows: rowsKy, onClose: () => setAiPanel(false)'])
  assert(html.includes(s), s);
console.log('PASS: số đếm giao dịch theo đúng khoảng ngày đang chọn.');
