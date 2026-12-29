// Soạn hồ sơ GPKD: bản nháp cũ phải được thay bằng dữ liệu mới (dữ liệu giả). Chạy: node tests/test_gpkd_cap_nhat_thong_tin_moi.js
const { chromium } = require('playwright');
const assert = require('assert');
const path = require('path');
const khoi = (ten, ma, dd) => [
  { khoi: 'Thông tin doanh nghiệp', cap: [['Tên doanh nghiệp viết bằng tiếng Việt', ten], ['Mã số doanh nghiệp', ma], ['Loại hình doanh nghiệp', 'Công ty trách nhiệm hữu hạn một thành viên']] },
  { khoi: 'Người đại diện theo pháp luật - chi tiết', cap: [['Họ tên', dd], ['Chức danh', 'Giám đốc'], ['Số giấy tờ pháp lý', '000000000001']] },
];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const pg = await b.newPage();
  const loi = []; pg.on('pageerror', e => { if (!/Failed to fetch/.test(String(e))) loi.push(String(e)); });
  pg.on('dialog', d => d.accept());
  await pg.route('**/*', r => r.request().url().startsWith('http://app.test/')
    ? r.fulfill({ path: path.join(__dirname, '..', 'static', 'index.html'), contentType: 'text/html; charset=utf-8' }) : r.abort());
  await pg.goto('http://app.test/');
  const caiDat = () => pg.evaluate(() => {
    current = 7; companies = [{ id: 7, ten: 'CÔNG TY TNHH MỚI', mst: '0300000002' }];
    window.gom = { khoi: [], luc: '' };
    api = async p => p.startsWith('/api/gpkd-du-lieu/') ? window.gom : p.startsWith('/api/gpkd-soan/nganh') ? { nganh: [], nguon: '' } : p.startsWith('/api/gpkd-soan/mau') ? { bien: {}, mau_rieng: [] } : {};
    for (const id of ['nhapLieuHome', 'nhapLieuContent', 'nhapLieuBody']) if (!document.getElementById(id)) { const d = document.createElement('div'); d.id = id; document.body.appendChild(d); }
  });
  const mo = async (k, luc) => { await pg.evaluate(([k, luc]) => { window.gom = { khoi: k, luc }; return moSoanGpkd(); }, [k, luc]); };
  const o = id => pg.evaluate(id => document.getElementById(id).value, id);
  const dat = (id, v) => pg.evaluate(([id, v]) => { document.getElementById(id).value = v; ssLuuTam(); }, [id, v]);
  await caiDat();
  await mo(khoi('CÔNG TY TNHH CŨ', '0300000001', 'NGUYỄN VĂN CŨ'), '01/12/2026 08:00');
  assert.strictEqual(await o('ss_dn_ten'), 'CÔNG TY TNHH CŨ');
  await dat('ss_hien_tai_chu_so_huu_cccd', '000000000009');
  await dat('ss_dia_chi_so_nha', '1 Đường Nhập Tay');
  await dat('ss_uy_quyen_ho_ten', 'Trần Thị Ủy');
  // cùng lần gom: bản nháp giữ nguyên
  await dat('ss_hien_tai_dd_ho_ten', 'SỬA TAY');
  await mo(khoi('CÔNG TY TNHH CŨ', '0300000001', 'NGUYỄN VĂN CŨ'), '01/12/2026 08:00');
  assert.strictEqual(await o('ss_hien_tai_dd_ho_ten'), 'SỬA TAY');
  // gom lại (cùng MST): thông tin hiện tại theo bản mới, nội dung đã nhập giữ
  await mo(khoi('CÔNG TY TNHH CŨ (đổi)', '0300000001', 'LÊ THỊ MỚI'), '29/12/2026 09:00');
  assert.strictEqual(await o('ss_dn_ten'), 'CÔNG TY TNHH CŨ (đổi)');
  assert.strictEqual(await o('ss_hien_tai_dd_ho_ten'), 'LÊ THỊ MỚI');
  assert.strictEqual(await o('ss_dia_chi_so_nha'), '1 Đường Nhập Tay');
  assert.match(await pg.evaluate("document.getElementById('ssHtGhi').textContent"), /Đã tự cập nhật/);
  // nút: xóa hết dữ liệu cũ, giữ bên nhận ủy quyền
  await pg.evaluate('ssCapNhatMoi()');
  assert.strictEqual(await o('ss_dia_chi_so_nha'), '');
  assert.strictEqual(await o('ss_hien_tai_chu_so_huu_cccd'), '');
  assert.strictEqual(await o('ss_hien_tai_dd_ho_ten'), 'LÊ THỊ MỚI');
  assert.strictEqual(await o('ss_uy_quyen_ho_ten'), 'Trần Thị Ủy');
  // chưa gom hồ sơ: chỉ còn tên + MST công ty đang chọn
  await pg.evaluate(() => { window.gom = { khoi: [], luc: '' }; return ssCapNhatMoi(); });
  assert.strictEqual(await o('ss_dn_ten'), 'CÔNG TY TNHH MỚI');
  assert.strictEqual(await o('ss_dn_ma_so'), '0300000002');
  assert.strictEqual(await o('ss_hien_tai_dd_ho_ten'), '');
  assert.strictEqual(await o('ss_uy_quyen_ho_ten'), 'Trần Thị Ủy');
  // màn chi nhánh cũng có nút và chạy được
  await pg.evaluate('moSoanCn()');
  await dat('scn_ten', 'CHI NHÁNH CŨ');
  await pg.evaluate('ssCapNhatMoi()');
  assert.strictEqual(await o('scn_ten'), '');
  assert.deepStrictEqual(loi, []);
  await b.close();
  console.log('OK test_gpkd_cap_nhat_thong_tin_moi');
})().catch(e => { console.error(e); process.exit(1); });
