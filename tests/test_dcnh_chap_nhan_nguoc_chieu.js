// Hạch toán ngược chiều đã được người dùng chấp nhận thì không cảnh báo nữa (đổi sang mã ngược chiều khác thì cảnh báo lại).
const fs = require('fs'), path = require('path'), assert = require('assert');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function ham(ten) {
  const a = html.indexOf('function ' + ten + '('); assert(a >= 0, ten);
  let i = html.indexOf('{', a), d = 0;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}' && !--d) break; }
  return html.slice(a, i + 1);
}
const f = new Function(ham('laHachNguocChieu') + ham('daChapNhanNguocChieu') + 'return r => laHachNguocChieu(r) && !daChapNhanNguocChieu(r);')();
const r = (hach, them) => Object.assign({ tx: { credit: 100, debit: 0 }, confirmed: 'yes', confirmedHach: hach }, them);
assert.strictEqual(f(r('331')), true);
assert.strictEqual(f(r('331', { nguocChieuOk: '331' })), false);
assert.strictEqual(f(r('6427', { nguocChieuOk: '331' })), true);
assert.strictEqual(f(r('131')), false);
assert(html.includes('nguocChieuOk: undefined'), 'Quay lại chờ phải xoá dấu chấp nhận');
console.log('PASS: ngược chiều đã chấp nhận thì không cảnh báo nữa.');
