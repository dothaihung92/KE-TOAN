// Import UNT/UNC vào MISA: vế mang TK đối ứng của chuyển tiền nội bộ phải được gửi đi; vế "X" chỉ đếm. Dữ liệu giả.
const fs = require('fs'), path = require('path'), assert = require('assert');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function extractFn(name) {
  const start = html.indexOf('function ' + name + '('); if (start < 0) throw new Error('thiếu hàm ' + name);
  let i = html.indexOf(') {', start) + 2, d = 0;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}' && !--d) return html.slice(start, i + 1); }
}
const RE = /const RUT_NOP_TIEN_MAT_RE\s*=\s*([^\n]+);/.exec(html)[1];
const RUT_NOP_TIEN_MAT_RE = eval(RE);
eval(extractFn('normVN'));
const phanTachVay = () => null, buildVoucherNo = (p, d, seq) => p + seq;
eval('var build = async ' + extractFn('buildThuChiGiaoDich'));
const row = (id, debit, credit, hach, desc) => ({ id, tx: { date: '10/02/2022', desc, debit, credit, currency: 'VND' }, confirmed: 'yes', isInternal: true, confirmedHach: hach, confirmedName: '⇔ Nội bộ', confirmedMST: '' });
(async () => {
  const rows = [row('ra', 300, 0, '1121-SCB', 'rut tien chi luong'), row('vao', 0, 500, 'X', 'CK SACOMBANK')];
  const unc = await build(rows, 'unc', [], '1121-ACB', '1', null);
  assert.deepStrictEqual(unc.giaoDich.map(g => [g.tk_doi_ung, g.so_tien, g.mst, g.ten_doi_tuong]), [['1121-SCB', 300, '', '']]);
  assert.strictEqual(unc.boQuaNoiBo.soLuong, 0);
  const unt = await build(rows, 'unt', [], '1121-SCB', '2', null);
  assert.strictEqual(unt.giaoDich.length, 0);
  assert.strictEqual(unt.boQuaNoiBo.soLuong, 1);
  assert.strictEqual(unt.boQuaNoiBo.tongTien, 500);
  console.log('PASS: chuyển tiền nội bộ được gửi vào MISA ở vế mang TK đối ứng');
})().catch(e => { console.error(e); process.exit(1); });
