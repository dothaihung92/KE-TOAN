// 🤝 Gói dữ liệu cho Claude: xuất (claudeTaoGoi) -> Claude điền sheet KET_QUA -> nhập lại (claudeDocKetQua + claudeApDungKetQua). Hàm thuần, dữ liệu giả.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
function extractFn(name) {
  const start = html.indexOf('function ' + name + '('); if (start < 0) throw new Error('thiếu hàm ' + name);
  let i = html.indexOf('{', start), d = 0, end = -1;
  for (; i < html.length; i++) { if (html[i] === '{') d++; else if (html[i] === '}') { d--; if (!d) { end = i + 1; break } } }
  return html.slice(start, end);
}
const assert = (c, m) => { if (!c) throw new Error('THẤT BẠI: ' + m) };
eval(extractFn('normVN'));
var CLAUDE_COT_KETQUA = ["ID_GIAO_DICH", "ID_HOA_DON", "SO_HD", "MST", "TEN_CTY", "HACH_TOAN", "GHI_CHU", "GHI_DE", "ID_DOI_UNG", "TIEN_LAI"];
assert(html.includes('const CLAUDE_COT_KETQUA = ["ID_GIAO_DICH", "ID_HOA_DON", "SO_HD", "MST", "TEN_CTY", "HACH_TOAN", "GHI_CHU", "GHI_DE", "ID_DOI_UNG", "TIEN_LAI"];'), 'danh sách cột đồng bộ với bản test');
eval(extractFn('claudeGopTaiKhoan')); eval(extractFn('claudeHachTaiKhoan')); eval(extractFn('claudeNoiBo')); eval(extractFn('phanTachVay')); eval(extractFn('mstThat')); eval(extractFn('claudeTrangThai')); eval(extractFn('claudeKhoaHoaDon')); eval(extractFn('claudeCoTheBoSung')); eval(extractFn('claudeTachVay')); eval(extractFn('claudePrompt')); eval(extractFn('claudeTaoGoi')); eval(extractFn('claudeDocKetQua')); eval(extractFn('claudeApDungKetQua'));
const hd = (so, ngay, mst, ten, tong) => ({ id: 'i' + so, so_hd: so, ngay, mst, ten_cty: ten, tong });
const invDR = [hd('71', '15/04/2026', '3702753151', 'CÔNG TY TNHH CHẾ TẠO BƠM TS', 18360000), hd('5', '08/01/2026', '0316835171', 'CÔNG TY TÂN TIẾN', 2592000), hd('112', '09/07/2025', '0316835171', 'CÔNG TY TÂN TIẾN', 2592000)];
const invDV = [hd('88', '02/02/2026', '0300000009', 'CÔNG TY ABC', 5000000)];
const rows = [
  { id: 'g1', tx: { date: '25/04/2026', desc: 'thanh toan hoa don 71', credit: 18360000, debit: 0 }, confirmed: '', invMatches: [invDR[0]] },
  { id: 'g2', tx: { date: '08/01/2026', desc: 'Tan tien thanh toan hd', credit: 2592000, debit: 0 }, confirmed: '' },
  { id: 'g3', tx: { date: '02/02/2026', desc: 'tra tien ABC', credit: 0, debit: 5000000 }, confirmed: '' },
  { id: 'g4', tx: { date: '03/02/2026', desc: 'phi quan ly tai khoan', credit: 0, debit: 22000 }, confirmed: '' },
  { id: 'g5', tx: { date: '04/02/2026', desc: 'da xu ly tay', credit: 100000, debit: 0 }, confirmed: 'yes', manualConfirm: true, confirmedMST: '0301', confirmedName: 'X', confirmedHach: '131', confirmedInvId: 'i5' }];
const goi = claudeTaoGoi(rows, invDV, invDR, [{ keyword: 'tan tien', mst: '0316835171', ten_cty: 'CÔNG TY TÂN TIẾN', hach_toan: '131' }], 'CTY TEST');
assert(Object.keys(goi).join(',') === 'PROMPT,HUONG_DAN,GIAO_DICH,HD_DAU_RA,HD_DAU_VAO,TU_DIEN,KET_QUA', 'đủ 7 sheet: ' + Object.keys(goi));
assert(goi.GIAO_DICH.length === 6 && goi.GIAO_DICH[0][0] === 'ID_GIAO_DICH' && goi.GIAO_DICH[1][0] === 'g1' && goi.GIAO_DICH[1][5] === 'Chờ' && goi.GIAO_DICH[5][5] === 'Thủ công', 'sheet GIAO_DICH + trạng thái');
assert(goi.HD_DAU_RA.length === 4 && goi.HD_DAU_RA[2][0] === 'i5' && goi.HD_DAU_RA[2][6] === 'g5', 'HD_DAU_RA có ID hoá đơn và hoá đơn đã gắn cho giao dịch nào');
assert(goi.TU_DIEN[1][0] === 'tan tien' && goi.KET_QUA.length === 1 && goi.KET_QUA[0].join(',') === CLAUDE_COT_KETQUA.join(','), 'từ điển + KET_QUA chỉ có dòng tiêu đề');
assert((p => p.includes('KIEM_TRA_DA_GAN') && p.includes('DE_LAI') && p.includes('GHI_DE = x') && p.includes('KET_QUA') && p.includes('6427') && p.includes('ĐỌC TÊN CÔNG TY') && p.includes('BÌNH PHƯỚC') && p.includes('để trống ID_HOA_DON'))(goi.PROMPT.flat().join('\n')), 'sheet PROMPT tự đủ để chatbot làm');
// Claude trả file: tiêu đề có thể lệch hoa/thường/dấu, có dòng rác phía trên
const aoa = [['KẾT QUẢ'], ['id giao dich', 'ID_HOA_DON', 'so_hd', 'mst', 'ten cty', 'Hach toan', 'ghi chu', 'ghi de'],
  ['g1', 'i71', '', '', '', '131', 'số HĐ 71 + đúng tiền', ''],
  ['g2', '', '5', '316835171', '', '131.0', 'cùng ngày + tên Tân Tiến', ''],     // chỉ có SO_HD + MST thiếu số 0 đầu
  ['g3', '', '', '300000009', 'CÔNG TY ABC', '3311', 'trả NCC', ''],               // không có HĐ, chỉ MST
  ['g4', '', '', '', '', '6427', 'phí ngân hàng', ''],                              // chỉ hạch toán
  ['g5', 'i71', '', '', '', '131', 'đã xử lý tay', ''],                              // giao dịch đã xử lý -> bỏ qua
  ['zz', 'i71', '', '', '', '131', 'id lạ', ''],
  ['g1', '', '999', '', '', '', 'HĐ không tồn tại', 'x']];
const dk = claudeDocKetQua(aoa);
assert(dk.thieuCot.length === 0 && dk.ds.length === 7 && dk.ds[0]._dong === 3 && dk.ds[1].HACH_TOAN === '131.0', 'đọc file Claude trả về');
assert(claudeDocKetQua([['a', 'b']]).thieuCot[0] === 'ID_GIAO_DICH', 'thiếu cột ID -> báo');
const kq = claudeApDungKetQua(rows, invDV, invDR, dk.ds);
const c = kq.capNhat;
assert(c.g1.confirmedInvId === 'i71' && c.g1.confirmedMST === '3702753151' && c.g1.confirmedHach === '131' && c.g1.confirmedLoai === 'DAURA' && c.g1.ai.nguon === 'claude' && c.g1.manualConfirm === false, 'g1 gắn HĐ 71');
assert(c.g2.confirmedInvId === 'i5' && c.g2.confirmedMST === '0316835171' && c.g2.confirmedHach === '131', 'g2: chọn HĐ 5 theo SO_HD + MST (thiếu số 0) + số tiền gần nhất, hạch toán "131.0" -> 131');
assert(c.g3.confirmedInvId === '' && c.g3.confirmedMST === '0300000009' && c.g3.confirmedHach === '3311' && c.g3.confirmedLoai === 'DAUVAO', 'g3: chỉ MST + hạch toán');
assert(c.g4.confirmedMST === '' && c.g4.confirmedHach === '6427' && c.g4.confirmedLoai === 'DAUVAO', 'g4: chỉ hạch toán');
assert(!c.g5 && kq.boQua === 1, 'g5 đã xử lý tay -> bỏ qua');
assert(kq.loi.length >= 2 && kq.loi.some(x => x.includes('zz')) && kq.loi.some(x => x.includes('999')), 'báo lỗi id lạ / HĐ không tồn tại: ' + kq.loi.join(' | '));
assert(kq.soXuLy === 4, 'tổng 4 giao dịch: ' + kq.soXuLy);
// GHI_DE=x cho phép ghi đè giao dịch đã xử lý
const kq2 = claudeApDungKetQua(rows, invDV, invDR, claudeDocKetQua([CLAUDE_COT_KETQUA, ['g5', 'i5', '', '', '', '131', 'sửa', 'x']]).ds);
assert(kq2.capNhat.g5 && kq2.capNhat.g5.confirmedInvId === 'i5', 'GHI_DE = x thì ghi đè');
// nhiều hoá đơn cho 1 giao dịch
{
  const dr2 = [hd('71', '15/04/2026', '3702753151', 'CÔNG TY A', 1000000), hd('72', '16/04/2026', '3702753151', 'CÔNG TY A', 500000)];
  const rows2 = [{ id: 'm1', tx: { date: '20/04/2026', desc: 'tt hd 71 72', credit: 1500000, debit: 0 }, confirmed: '' }, { id: 'm2', tx: { date: '20/04/2026', desc: 'tt hd 71 72', credit: 1500000, debit: 0 }, confirmed: '' }];
  const k = claudeApDungKetQua(rows2, [], dr2, claudeDocKetQua([CLAUDE_COT_KETQUA, ['m1', 'i71;i72', '', '', '', '131', 'gộp', ''], ['m2', '', '71 72', '3702753151', '', '', '', '']]).ds);
  assert(k.capNhat.m1.confirmedInvId === 'i71,i72' && k.capNhat.m1.ai.soHd === '71+72' && k.canhBao === 0, 'gộp 2 HĐ theo ID: ' + JSON.stringify(k.capNhat.m1.confirmedInvId));
  assert(k.capNhat.m2.confirmedInvId === 'i71,i72', 'gộp 2 HĐ theo SO_HD + MST');
}
// Hoá đơn không có MST người mua bị nhập TÊN CÔNG TY vào cột MST (vd "CÔNG TY TNHH MST MINOXVN"): MST xuất cho Claude và MST đã gắn phải để TRỐNG, vẫn giữ tên công ty
{
  const dr3 = [hd('17', '27/12/2025', 'CÔNG TY TNHH MST MINOXVN', 'CÔNG TY TNHH MST MINOXVN', 972000)];
  const rows3 = [{ id: 'n1', tx: { date: '07/01/2026', desc: 'MINOXVN thanh toan hoa don so 17', credit: 972000, debit: 0 }, confirmed: '' }];
  const g3 = claudeTaoGoi(rows3, [], dr3, [], 'CTY');
  assert(g3.HD_DAU_RA[1][3] === '' && g3.HD_DAU_RA[1][4] === 'CÔNG TY TNHH MST MINOXVN', 'xuất gói: MST là tên công ty -> để trống, tên giữ nguyên');
  const k3 = claudeApDungKetQua(rows3, [], dr3, claudeDocKetQua([CLAUDE_COT_KETQUA, ['n1', 'i17', '17', 'CÔNG TY TNHH MST MINOXVN', 'CÔNG TY TNHH MST MINOXVN', '131', 'khớp', '']]).ds);
  assert(k3.capNhat.n1.confirmedMST === '' && k3.capNhat.n1.confirmedName === 'CÔNG TY TNHH MST MINOXVN' && k3.capNhat.n1.confirmedHach === '131', 'nhập kết quả: MST không phải số -> để trống, giữ tên công ty');
  assert(mstThat('0312345678-001') === '0312345678-001' && mstThat('KL') === 'KL' && mstThat('079072032292') === '079072032292' && mstThat('CÔNG TY A') === '', 'mstThat');
}
// Công ty nhiều tài khoản: gói gồm sao kê của TẤT CẢ tài khoản, nhập lại đúng từng tài khoản + chuyển tiền nội bộ
{
  const d = (id, desc, credit, debit, them) => ({ id, tx: { date: '05/03/2026', desc, credit, debit }, confirmed: '', ...them });
  const tks = [
    { id: 'a', label: '1121-ACB', currency: 'VND', bankName: 'ACB', accountNo: '139560599', rows: [d('a1', 'CK SACOM', 0, 5000000), d('a2', 'nhan tu SCB', 2000000, 0), d('a3', 'CK SACOM khong thay ve kia', 0, 700000), d('a4', 'da gan', 0, 900000, { confirmed: 'yes', manualConfirm: true }), d('a5', 'x', 0, 10)] },
    { id: 's', label: '1121-SCB', currency: 'VND', rows: [d('s1', 'CTY CMYK chuyen tien', 5000000, 0), d('s2', 'CK sang ACB', 0, 2000000), d('s3', 'tien vao', 900000, 0), d('s4', 'phi', 0, 22000)] }];
  const all = claudeGopTaiKhoan(tks);
  const g = claudeTaoGoi(all, [], [], [], 'CTY', tks);
  assert(Object.keys(g).join(',') === 'PROMPT,HUONG_DAN,TAI_KHOAN,GIAO_DICH,HD_DAU_RA,HD_DAU_VAO,TU_DIEN,KET_QUA' && g.TAI_KHOAN.length === 3 && g.TAI_KHOAN[1][3] === '139560599' && g.TAI_KHOAN[2][4] === 4, 'có sheet TAI_KHOAN');
  assert(g.GIAO_DICH.length === 10 && g.GIAO_DICH[0][11] === 'TAI_KHOAN_NH' && g.GIAO_DICH[1][11] === '1121-ACB' && g.GIAO_DICH[9][11] === '1121-SCB', 'GIAO_DICH gồm cả 2 tài khoản');
  assert(g.PROMPT.flat().join('\n').includes('ID_DOI_UNG'), 'PROMPT hướng dẫn chuyển tiền nội bộ');
  const dong = (id, hach, doi, ghiDe) => [id, '', '', '', '', hach || '', '', ghiDe || '', doi || ''];
  const chay = ds => claudeApDungKetQua(all, [], [], claudeDocKetQua([CLAUDE_COT_KETQUA].concat(ds)).ds, tks);
  const k = chay([dong('a1', '', 's1'), dong('s1', '', 'a1'), dong('a2', '', 's2'), dong('a3', '1121-SCB'), dong('s4', '6427')]);
  const c = k.capNhat;
  assert(k.soXuLy === 6 && !k.loi.length && k.boQua === 0, 'áp dụng 6: ' + k.soXuLy + ' ' + k.loi);
  assert(c.a1.confirmedHach === '1121-SCB' && c.a1.isInternal && c.a1.internalAccId === 's' && c.a1.internalSkip === true && c.a1.confirmedName.includes('Chuyển sang 1121-SCB'), 'vế tiền ra mang TK nhận');
  assert(c.s1.confirmedHach === 'X' && c.s1.isInternal && c.s1.internalAccId === 'a' && c.s1.internalSkip === false, 'vế tiền vào = X');
  assert(c.s2.confirmedHach === '1121-ACB' && c.a2.confirmedHach === 'X', 'cặp chỉ ghi 1 dòng vẫn gắn đủ 2 vế, chiều theo tiền ra');
  assert(c.a3.isInternal && c.a3.confirmedHach === '1121-SCB', 'không có vế đối ứng: hạch toán theo tên TK');
  assert(c.s4.confirmedHach === '6427' && !c.s4.isInternal && c.s4._internalChecked && c.a1._internalChecked, 'dòng AI không bị tự đưa về Chờ');
  const l = chay([dong('a5', '', 's4'), dong('a1', '', 'a2'), dong('a1', '', 's3'), dong('s1', '', 'zz')]);
  assert(l.soXuLy === 0 && l.loi.length >= 3, 'cặp sai (lệch tiền/cùng TK/thiếu ID) bị từ chối: ' + l.loi.join(' | '));
  const m = chay([dong('a4', '', 's3')]);
  assert(m.soXuLy === 0 && m.boQua === 1 && m.loi[0].includes('GHI_DE'), 'vế đã xử lý sẵn: không ghi đè khi thiếu x');
  assert(chay([dong('a4', '', 's3', 'x')]).soXuLy === 2, 'GHI_DE = x thì ghi đè cả cặp');
}
// Bổ sung căn cứ / số HĐ cho giao dịch AI đã gắn công ty nhưng chưa có HĐ (không cần GHI_DE)
{
  const ai = (o) => Object.assign({ tin: null, lyDo: ['cũ'], soHd: '', ngayHd: '', hach: '131', nguon: 'claude' }, o);
  const d = (id, them) => Object.assign({ id, tx: { date: '08/01/2026', desc: 'COC DON HANG', debit: 0, credit: 16000000 }, confirmed: 'yes', confirmedMST: '0313605878', confirmedName: 'CTY AN THUẬN LỢI', confirmedHach: '1311', confirmedInvId: '', manualConfirm: false, ai: ai() }, them);
  const rows = [d('c1'), d('c2', { confirmedInvId: 'i0' }), d('c3', { manualConfirm: true }), d('c4', { confirmedMST: '0100000000' }),
    d('c5', { ai: ai({ lyDo: ['Đã sửa tay: CTY'] }) }), d('c6', { ai: null }), d('c7', { confirmedMST: '', confirmedName: 'CTY  PHI LAO' })];
  const dr = [{ id: 'i55', so_hd: '55', ngay: '23/01/2026', mst: '0313605878', ten_cty: 'CTY AN THUẬN LỢI', tong: 16000000 }];
  const file = ds => claudeApDungKetQua(rows, [], dr, claudeDocKetQua([CLAUDE_COT_KETQUA].concat(ds)).ds);
  const dong = (id, hd, mst, ten, ghiChu) => [id, hd, '', mst, ten || '', '131', ghiChu, '', ''];
  const k = file([dong('c1', 'i55', '0313605878', '', 'cọc HĐ 55')]);
  assert(k.soXuLy === 1 && k.capNhat.c1.confirmedInvId === 'i55' && k.capNhat.c1.ai.soHd === '55' && k.capNhat.c1.ai.lyDo[0] === 'cọc HĐ 55', 'bổ sung số HĐ + căn cứ');
  assert(!('confirmedHach' in k.capNhat.c1) && k.capNhat.c1.ai.hach === '131' && k.capNhat.c1.confirmedMST === '0313605878', 'giữ nguyên TK hạch toán, MST đang có');
  const l = file(['c2', 'c3', 'c4', 'c5', 'c6'].map(id => dong(id, 'i55', '0313605878', '', 'mới')));
  assert(l.soXuLy === 0 && l.boQua === 5, 'đã có HĐ / sửa tay / khác công ty / không phải AI: không đụng: ' + l.soXuLy);
  assert(file([dong('c1', '', '0313605878', '', 'cũ')]).soXuLy === 0, 'không có gì mới thì bỏ qua');
  const n = file([dong('c7', '', '', 'CTY PHI LAO', 'tên trong nội dung')]);
  assert(n.soXuLy === 1 && n.capNhat.c7.ai.lyDo[0] === 'tên trong nội dung' && !('confirmedInvId' in n.capNhat.c7), 'chỉ có tên (chưa MST): bổ sung căn cứ');
}
// Trả nợ vay gộp gốc + lãi: TIEN_LAI -> tự tách, kể cả dòng đã gắn nguyên vào TK vay mà chưa tách
{
  const d = (id, them) => Object.assign({ id, tx: { date: '06/07/2026', desc: 'TRICH THU', debit: 77959327, credit: 0 }, confirmed: '' }, them);
  const da = (hach, them) => Object.assign({ confirmed: 'yes', confirmedHach: hach, manualConfirm: false }, them);
  const rows = [d('v1'), d('v2', da('3411-520903319')), d('v3', da('3411')), d('v4', da('6427')), d('v5', da('3411-520903319', { tachVay: { tk: '3411-520903319', goc: 1, lai: 2 } })), d('v6', da('3411-999')), d('v7'), d('v8')];
  const file = (ds) => claudeApDungKetQua(rows, [], [], claudeDocKetQua([CLAUDE_COT_KETQUA].concat(ds)).ds);
  const dong = (id, lai, hach, ghiDe) => [id, '', '', '', '', hach || '3411-520903319', 'gốc = dư nợ', ghiDe || '', '', lai];
  const k = file([dong('v1', 3269860), dong('v2', '3.269.860'), dong('v3', '3269860.0')]);
  assert(k.soXuLy === 3 && !k.loi.length, 'tách 3 dòng: ' + k.soXuLy + ' ' + k.loi);
  for (const id of ['v1', 'v2', 'v3']) {
    const c = Object.assign({}, rows.find(r => r.id === id), k.capNhat[id]);
    const p = phanTachVay(c);
    assert(p && p[0].hach === '3411-520903319' && p[0].amt === 74689467 && p[1].hach === '635' && p[1].amt === 3269860, id + ' gốc + lãi');
  }
  const l = file(['v4', 'v5', 'v6'].map(id => dong(id, 3269860)));
  assert(l.soXuLy === 0 && l.boQua === 3, 'đã hạch toán khác / đã tách: không đụng');
  assert(file([dong('v4', 3269860, '', 'x')]).soXuLy === 1, 'GHI_DE = x thì tách lại');
  assert(file([dong('v7', 99999999)]).loi.length === 1 && file([dong('v7', -1)]).loi.length === 1, 'lãi sai thì báo lỗi');
  const z = file([dong('v8', 0)]).capNhat.v8;
  assert(z.confirmedHach === '3411-520903319' && !z.tachVay && z.khongCoLai === true, 'TIEN_LAI = 0: toàn bộ gốc');
}
// Đang chọn khoảng ngày -> chỉ xuất giao dịch trong khoảng; hoá đơn đã gắn ở ngoài khoảng vẫn ghi là đã gắn
{
  const kt = require('assert');
  eval(extractFn('ngayVNThanhISO')); eval(extractFn('ngayTrongKhoang')); eval(extractFn('claudeLocTheoKy'));
  const gd = (id, date, inv) => ({ id, tx: { date, desc: id, credit: 1, debit: 0 }, confirmed: inv ? 'yes' : '', confirmedInvId: inv || '' });
  const hd = (id, ngay) => ({ id, so_hd: id, ngay, mst: '0300000000', ten_cty: 'A', tong_tien: 1 });
  const tks = [{ id: 'a', label: 'ACB', rows: [gd('cu', '05/01/2021', 'h-gan-cu'), gd('trong', '05/01/2022', 'h-xa'), gd('sau', '05/01/2023')] }];
  const dr = [hd('h-gan-cu', '01/12/2021'), hd('h-xa', '01/01/2019'), hd('h-qua-cu', '01/01/2020'), hd('h-truoc', '15/06/2021'), hd('h-sau', '10/02/2023'), hd('h-qua-muon', '10/06/2023')];
  const ky = claudeLocTheoKy(tks, [], dr, '2022-01-01', '2022-12-31');
  kt.deepStrictEqual(ky.tks[0].rows.map(r => r.id), ['trong']);
  kt.deepStrictEqual(ky.invDR.map(i => i.id), ['h-gan-cu', 'h-xa', 'h-truoc', 'h-sau']);
  const g = claudeTaoGoi(claudeGopTaiKhoan(ky.tks), ky.invDV, ky.invDR, [], 'CTY', ky.tks, [], claudeGopTaiKhoan(tks));
  kt.strictEqual(g.GIAO_DICH.length, 2);
  kt.strictEqual(g.HD_DAU_RA.find(x => x[0] === claudeKhoaHoaDon(dr[0]))[6], 'cu');
  kt.strictEqual(claudeLocTheoKy(tks, [], dr, '', '').tks, tks);
}
// MST chi nhánh trong file kết quả giữ nguyên dấu gạch
{
  const kt = require('assert');
  const rows = [{ id: 'cn1', tx: { date: '05/01/2022', desc: 'x', debit: 5, credit: 0 }, confirmed: '' }, { id: 'cn2', tx: { date: '05/01/2022', desc: 'y', debit: 5, credit: 0 }, confirmed: '' }];
  const kq = claudeApDungKetQua(rows, [], [], [{ _dong: 2, ID_GIAO_DICH: 'cn1', MST: '0300951119-025', TEN_CTY: 'A', HACH_TOAN: '331' }, { _dong: 3, ID_GIAO_DICH: 'cn2', MST: '0300951119025', TEN_CTY: 'A', HACH_TOAN: '331' }]);
  kt.strictEqual(kq.capNhat.cn1.confirmedMST, '0300951119-025');
  kt.strictEqual(kq.capNhat.cn2.confirmedMST, '0300951119-025');
}
console.log('PASS: gói dữ liệu cho Claude — xuất 6 sheet có ID + hướng dẫn/câu lệnh mẫu; nhập KET_QUA (tiêu đề lệch, HĐ theo ID/số HĐ+MST, chỉ MST, chỉ hạch toán), bỏ qua dòng đã xử lý, báo lỗi');
