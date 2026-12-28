// 💰 Khoản vay: nhận số khế ước trong sao kê, phân loại giải ngân/gốc/lãi, phát hiện khoản mới, gắn TK 3411-... (dữ liệu giả)
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function extractFn(name) {
  const start = html.indexOf('function ' + name + '('); if (start < 0) throw new Error('thiếu hàm ' + name);
  let i = html.indexOf('{', start), d = 0, end = -1;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}') { d--; if (!d) { end = i + 1; break } } }
  return html.slice(start, end);
}
const assert = (c, m) => { if (!c) throw new Error('THẤT BẠI: ' + m) };
var TEN_LOAI_VAY = { giai_ngan: "giải ngân", goc: "trả gốc", lai: "trả lãi", goc_lai: "gốc + lãi (cần tách)", chua_ro: "chưa rõ gốc/lãi" };
for (const f of ['normVN', 'khoaKhoanVay', 'timSoKhoanVay', 'phanLoaiGdVay', 'tongHopKhoanVay', 'capNhatKhoanVay', 'mstThat', 'claudeKhoaHoaDon', 'claudeApDungKetQua']) eval(extractFn(f));
assert(khoaKhoanVay('3411-515446899') === '515446899' && khoaKhoanVay('3411-LD2311400495') === 'LD2311400495', 'khoá khoản vay');
assert(timSoKhoanVay('GNOL 151.06012026 520903319') === '520903319', 'GNOL');
assert(timSoKhoanVay('TRICH THU TIEN VAY - LAI 4148842 - ACCT VAY 507076899') === '507076899', 'ACCT VAY');
assert(timSoKhoanVay('TRICH TAI KHOAN 139560599 DE THU NO TAI KHOAN VAY 516219149') === '516219149', 'không lấy nhầm số TK thanh toán');
assert(timSoKhoanVay('RUT TK TGTT 139560599 TRA NO CHO TK 516219149') === '516219149', 'TRA NO CHO TK');
assert(timSoKhoanVay('thu goc ld 2521100241', ['LD2521100241']) === 'LD2521100241', 'Sacombank LD');
assert(timSoKhoanVay('CK TRA VAY NGAN HANG-030326') === '' && timSoKhoanVay('Cong ty X thanh toan 123456789') === '', 'không có số khế ước thì bỏ qua');
const d = (id, desc, debit, credit, them) => ({ id, tx: { date: '05/07/2026', desc, debit: debit || 0, credit: credit || 0 }, confirmed: '', ...them });
const rows = [
  d('g1', 'GNOL 151.06012026 520903319', 0, 514080000),
  d('g2', 'TRICH TAI KHOAN 139560599 DE THU NO TAI KHOAN VAY 520903319', 350000000),
  d('l1', 'TRICH THU TIEN VAY - LAI 3312647 - ACCT VAY 520903319', 3312647),
  d('h1', 'TRICH THU 1 PHAN TIEN VAY - VON 514080000 - LAI 3430956 - ACCT VAY 520903319', 77959327),
  d('h2', 'TRICH TAI KHOAN 139560599 DE THU THANH LY TK VAY 520903319', 89390533),
  d('c1', 'TRICH TAI KHOAN 139560599 DE THU TRA NO TRUOC HAN TK VAY 520903319', 346960),
  d('m1', 'GNOL 3725.30062026 546775949', 0, 478573272),
  d('c2', 'DE THU TRA NO TRUOC HAN TK VAY 515446899', 250000000, 0, { confirmed: 'yes', confirmedHach: '3411' }),
  d('c3', 'DE THU NO TAI KHOAN VAY 515446899', 1000000, 0, { confirmed: 'yes', confirmedHach: '331' }),
  d('k', 'thanh toan tien hang', 5000000)];
const ds = [{ so_tk: '3411-520903319', ten: 'Các khoản đi vay', du_no: 89000000 }, { so_tk: '3411-515446899', ten: 'Các khoản đi vay', du_no: 259653972 }];
const v = tongHopKhoanVay(ds, rows);
const gd = {}; v.khoan.concat(v.moi).forEach(k => k.gd.forEach(g => gd[g.id] = g));
assert(gd.g1.loai === 'giai_ngan' && gd.g1.hach === '3411-520903319' && gd.g2.loai === 'goc' && gd.l1.hach === '635', 'giải ngân/gốc/lãi');
assert(gd.h1.loai === 'goc_lai' && gd.h1.lai === 3430956 && !gd.h1.canGan && gd.h2.loai === 'goc_lai' && !gd.h2.canGan, 'gộp gốc + lãi không tự gắn');
assert(gd.c1.loai === 'chua_ro' && !gd.c1.canGan && !gd.k, 'số lẻ không rõ thì để lại; giao dịch thường không tính');
assert(v.moi.length === 1 && v.moi[0].so_tk === '3411-546775949' && gd.m1.hach === '3411-546775949', 'khoản vay mới');
assert(gd.c2.canGan && !gd.c3.canGan, 'chỉ nâng cấp dòng đang ghi 3411 chung, không đè hạch toán khác');
const c = capNhatKhoanVay(v.khoan);
assert(Object.keys(c).sort().join(',') === 'c2,g1,g2,l1' && c.g1.confirmedHach === '3411-520903319' && c.g1.confirmedLoai === 'DAURA' && c.g1._internalChecked && c.l1.confirmedHach === '635', 'cập nhật: ' + Object.keys(c));
// Claude trả TK vay dạng 3411-xxx phải được nhận
const kq = claudeApDungKetQua(rows, [], [], [{ _dong: 2, ID_GIAO_DICH: 'h2', ID_HOA_DON: '', SO_HD: '', MST: '', TEN_CTY: '', HACH_TOAN: '3411-ld2521100241', GHI_CHU: '', GHI_DE: '', ID_DOI_UNG: '' }]);
assert(kq.capNhat.h2.confirmedHach === '3411-LD2521100241', 'nhận hạch toán TK con 3411: ' + JSON.stringify(kq.capNhat.h2));
console.log('PASS: khoản vay — nhận số khế ước, phân loại, khoản mới, gắn TK 3411-..., Claude trả TK con');
