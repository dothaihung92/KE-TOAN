// parseInv: dữ liệu hoá đơn lấy từ "Tra cứu hoá đơn" KHÔNG có dòng tiêu đề. Trước đây dòng đầu luôn bị coi là tiêu đề -> tên công ty có chữ "MST"
// ("CÔNG TY TNHH MST MINOXVN") bị nhận là CỘT MST: mọi hoá đơn hiện tên ở ô MST, mất hoá đơn đầu. Nay dòng đầu có ngày thì là dữ liệu.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function extractFn(name) {
  const start = html.indexOf('function ' + name + '('); if (start < 0) throw new Error('thiếu hàm ' + name);
  let i = html.indexOf('{', start), d = 0, end = -1;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}') { d--; if (!d) { end = i + 1; break } } }
  return html.slice(start, end);
}
const assert = (c, m) => { if (!c) throw new Error('THẤT BẠI: ' + m) };
for (const f of ['uid', 'normVN', 'parseTable', 'parseNum', 'mstThat', 'parseInv']) { try { eval(extractFn(f)); } catch (e) { throw new Error(f + ': ' + e.message); } }
const TAB = '\t';
const khongTieuDe = ['2', '28/02/2025', 'CÔNG TY TNHH MST MINOXVN', '0315139580', '7436880'].join(TAB) + '\n' +
  ['3', '29/03/2025', 'HỘ KINH DOANH NGUYỄN VĂN GƠ', '074054002781', '12549600'].join(TAB) + '\n' +
  ['17', '27/12/2025', 'CÔNG TY TNHH MST MINOXVN', '0315139580', '972000'].join(TAB);
const r = parseInv(khongTieuDe, 'VND');
assert(r.length === 3, 'không mất hoá đơn đầu: ' + r.length);
assert(r[0].so_hd === '2' && r[0].ten_cty === 'CÔNG TY TNHH MST MINOXVN' && r[0].mst === '0315139580' && r[0].tong === 7436880, 'dòng 1: ' + JSON.stringify(r[0]));
assert(r[2].mst === '0315139580' && r[2].ten_cty === 'CÔNG TY TNHH MST MINOXVN' && r[2].tong === 972000, 'dòng 3: ' + JSON.stringify(r[2]));
// có dòng tiêu đề thật thì vẫn nhận đúng cột
const coTieuDe = ['Số HĐ', 'Ngày', 'Tên công ty', 'MST', 'Tổng cộng'].join(TAB) + '\n' + khongTieuDe;
const r2 = parseInv(coTieuDe, 'VND');
assert(r2.length === 3 && r2[0].mst === '0315139580' && r2[0].ten_cty === 'CÔNG TY TNHH MST MINOXVN', 'có tiêu đề: ' + JSON.stringify(r2[0]));
console.log('PASS: parseInv không coi dòng dữ liệu đầu là tiêu đề; MST lấy đúng cột dù tên công ty có chữ MST.');
