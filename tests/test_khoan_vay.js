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
for (const f of ['normVN', 'khoaKhoanVay', 'timSoKhoanVay', 'phanLoaiGdVay', 'phanTachVay', 'chiaTheoSoSach', 'ngayChuanVay', 'goiYTachVay', 'capNhatTachVay', 'tongHopKhoanVay', 'khopKhoanVay', 'tongSaoKeVay', 'capNhatKhoanVay', 'mstThat', 'claudeKhoaHoaDon', 'claudeCoTheBoSung', 'claudeTachVay', 'claudeApDungKetQua']) eval(extractFn(f));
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
assert(gd.h1.loai === 'goc_lai' && gd.h1.lai === 3430956 && gd.h1.goc === 77959327 - 3430956 && !gd.h1.canGan && gd.h2.loai === 'goc_lai' && !gd.h2.canGan, 'gộp gốc + lãi không tự gắn');
assert(gd.c1.loai === 'chua_ro' && !gd.c1.canGan && !gd.k, 'số lẻ không rõ thì để lại; giao dịch thường không tính');
assert(v.moi.length === 1 && v.moi[0].so_tk === '3411-546775949' && gd.m1.hach === '3411-546775949', 'khoản vay mới');
assert(gd.c2.canGan && !gd.c3.canGan, 'chỉ nâng cấp dòng đang ghi 3411 chung, không đè hạch toán khác');
const c = capNhatKhoanVay(v.khoan);
assert(Object.keys(c).sort().join(',') === 'c2,g1,g2,l1' && c.g1.confirmedHach === '3411-520903319' && c.g1.confirmedLoai === 'DAURA' && c.g1._internalChecked && c.l1.confirmedHach === '635', 'cập nhật: ' + Object.keys(c));
// Claude trả TK vay dạng 3411-xxx phải được nhận
const kq = claudeApDungKetQua(rows, [], [], [{ _dong: 2, ID_GIAO_DICH: 'h2', ID_HOA_DON: '', SO_HD: '', MST: '', TEN_CTY: '', HACH_TOAN: '3411-ld2521100241', GHI_CHU: '', GHI_DE: '', ID_DOI_UNG: '' }]);
assert(kq.capNhat.h2.confirmedHach === '3411-LD2521100241', 'nhận hạch toán TK con 3411: ' + JSON.stringify(kq.capNhat.h2));
// ── ✂ Tách gốc/lãi theo dư nợ MISA (số liệu mẫu đúng dạng sao kê ACB)
{
  const t = (id, ngay, desc, debit, them) => ({ id, tx: { date: ngay, desc, debit, credit: 0 }, confirmed: '', ...them });
  const rs = [
    t('a1', '06/01/2026', 'DE THU NO TAI KHOAN VAY 516219149', 3637251),
    t('a3', '22/05/2026', 'DE THU THANH LY TK VAY 516219149', 263509311),
    t('a2', '13/05/2026', 'DE THU TRA NO TRUOC HAN TK VAY 516219149', 250000000),
    t('b1', '08/05/2026', 'DE THU THANH LY TK VAY 515446899', 259999703),
    t('c1', '04/05/2026', 'TRICH THU 1 PHAN TIEN VAY - VON 411480000 - LAI 3334679 - ACCT VAY 511534499', 20572679),
    t('c2', '04/05/2026', 'TRICH THU 1 PHAN TIEN VAY - VON 394242000 - ACCT VAY 511534499', 176073040),
    t('c3', '05/05/2026', 'DE THU THANH LY TK VAY 511534499', 218260412),
    t('e1', '10/06/2026', 'DE THU THANH LY TK VAY 999999999', 5000000)];
  const mk = (so, du, bt) => ({ so_tk: '3411-' + so, ten: 'vay', du_no: du, but_toan: bt || [] });
  const tim = v => { const g = {}; v.khoan.forEach(k => k.gd.forEach(x => g[x.id] = { ...x, khoan: k })); return g; };
  const kv = [mk('516219149', 512190000), mk('515446899', 259653972), mk('511534499', 411480000), mk('999999999', 0)];
  let g = tim(tongHopKhoanVay(kv, rs));
  assert(g.a1.goiY.lai === 3637251 && g.a1.goiY.doan && g.b1.goiY.goc === 259653972 && g.b1.goiY.lai === 345731, 'đoán lãi / tất toán');
  assert(g.a3.goiY.goc === 262190000 && g.a3.goiY.lai === 1319311, 'tất toán sau khi đã trả trước 250tr: ' + JSON.stringify(g.a3.goiY));
  assert(g.c1.goiY.goc === 17238000 && g.c1.goiY.lai === 3334679 && g.c2.loai === 'goc' && !g.c2.goiY && g.c2.canGan, 'VON là dư gốc, không phải gốc trả');
  assert(g.c3.goiY.goc === 218168960 && g.c3.goiY.lai === 91452, 'tất toán khoản đã trả dần: ' + JSON.stringify(g.c3.goiY));
  assert(g.e1.goiY.lai === null, 'không đủ dữ liệu thì không đoán');
  // MISA đã ghi khoản trả trước -> không trừ lần nữa
  g = tim(tongHopKhoanVay([mk('516219149', 262190000, [['2026-05-13', 250000000, 0]])], rs));
  assert(g.a2.daVaoMisa && g.a3.goiY.lai === 1319311, 'bút toán đã có trong MISA không tính 2 lần');
  const cap = capNhatTachVay([{ g: g.a3, khoan: g.a3.khoan, lai: 1319311 }, { g: g.a1, khoan: g.a1.khoan, lai: 3637251 }]);
  assert(cap.a3.confirmedHach === '3411-516219149' && cap.a3.tachVay.goc === 262190000 && cap.a1.confirmedHach === '635' && !cap.a1.tachVay, 'cập nhật tách');
  const dong = { ...rs[1], ...cap.a3 };
  const p = phanTachVay(dong);
  assert(p.length === 2 && p[0].amt + p[1].amt === 263509311 && p[1].hach === '635', 'hai phần khớp số tiền');
  assert(!phanTachVay({ ...dong, confirmedHach: '1111' }) && !phanTachVay({ ...dong, confirmed: '' }), 'sửa hạch toán / về Chờ thì hết tách');
  const q = chiaTheoSoSach(p, 1000);
  assert(q[0].amt + q[1].amt === 1000, 'quy đổi số ghi sổ không lệch đồng');
  g = tim(tongHopKhoanVay(kv, [dong]));
  assert(g.a3.tach && !g.a3.goiY, 'đã tách thì không gợi ý lại');
}
// ── Câu chữ Sacombank: giải ngân / trả vốn / trả lãi (trả vốn số lẻ không được đoán thành lãi)
{
  const pl = (desc, debit, credit) => phanLoaiGdVay({ desc, debit: debit || 0, credit: credit || 0 }).loai;
  for (const d of ['GN LD2603700616 CHUYEN KHOAN BS VKD', 'GN CK LD2615300339 CONG TY', 'GNCK LD2622300398-CTY']) assert(pl(d, 0, 1000) === 'giai_ngan', d);
  for (const d of ['Tra Von Vay Hop Dong LD2521600322', 'TRA VON (QUA HAN) HD PDLD2521600322,5']) assert(pl(d, 6596022) === 'goc', d);
  for (const d of ['Tra Lai Vay Hop Dong LD2535900370', 'TRA LAI (QUA HAN) HD PDLD2535800426,2', 'TRA LAI PHAT QUA HAN HD PDLD2535800426,2']) assert(pl(d, 599) === 'lai', d);
  const v = tongHopKhoanVay([{ so_tk: '3411-LD2521600322', ten: '', du_no: 380000000 }], [{ id: 'x', tx: { date: '04/02/2026', desc: 'Tra Von Vay Hop Dong LD2521600322', debit: 6596022, credit: 0 }, confirmed: '' }]);
  assert(!v.khoan[0].gd[0].goiY && v.khoan[0].gd[0].canGan, 'trả vốn: gắn thẳng TK vay, không gợi ý tách');
}
// Tìm khoản vay + giao dịch đã gắn TK vay nhưng nội dung không ghi số khế ước
{
  const d = (id, debit, credit, desc, hach) => ({ id, tx: { date: '03/02/2026', desc, debit, credit }, confirmed: 'yes', confirmedHach: hach });
  const t = tongHopKhoanVay([], [d('g', 0, 620000000, 'CHUYEN KHOAN BS VKD', '3411-LD2603400587'), d('l', 339726, 0, 'TRA LAI VAY HOP DONG LD2603400587', '635'),
    d('p', 620000000, 0, 'TRA VON VAY HOP DONG LD2603400587', '3411-LD2603400587'), d('khac', 5, 0, 'PHI', '6427')]);
  const k = t.moi[0];
  assert(t.moi.length === 1 && k.gd.length === 3 && k.gd[0].loai === 'giai_ngan', 'gồm cả giải ngân không ghi số khế ước');
  const tg = tongSaoKeVay(k);
  assert(tg.giaiNgan === 620000000 && tg.goc === 620000000 && tg.lai === 339726 && tg.chua === 0, 'tổng theo sao kê');
  for (const q of ['3411-LD2603400587', 'ld2603400587', 'LD26034', '620.000.000', '']) assert(khopKhoanVay(k, q), 'tìm ra: ' + q);
  for (const q of ['3411-520903319', '999999999', '---']) assert(!khopKhoanVay(k, q), 'không khớp: ' + q);
  // gõ lãi 0 rồi Tách: coi là trả gốc thuần, không hỏi lại số lãi nữa
  const tl = [{ id: 'z', tx: { date: '07/01/2026', desc: 'TRICH TAI KHOAN DE THU THANH LY TK VAY 485737429', debit: 173480000, credit: 0 }, confirmed: 'yes', confirmedHach: '3411-485737429' }];
  const ds = [{ so_tk: '3411-485737429', du_no: 0 }];
  const g = tongHopKhoanVay(ds, tl).khoan[0].gd[0];
  assert(g.goiY, 'trước: còn hỏi số lãi');
  const cn = capNhatTachVay([{ g, khoan: ds[0], lai: 0 }]).z;
  const sau = tongHopKhoanVay(ds, [Object.assign({}, tl[0], cn)]).khoan[0].gd[0];
  assert(!sau.goiY && sau.loai === 'goc', 'sau: trả gốc, hết hỏi');
}
console.log('PASS: khoản vay — nhận số khế ước, phân loại, khoản mới, gắn TK 3411-..., Claude trả TK con');
