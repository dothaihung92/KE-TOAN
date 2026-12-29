// Người chuyển HẾT vốn không được nhập lại trên cổng / không còn là thành viên (dữ liệu giả). Chạy: node tests/test_gpkd_chuyen_het_von.js
const { chromium } = require('playwright');
const assert = require('assert');
const path = require('path');
const TV = () => [
  { ho_ten: 'TRẦN THỊ Ở LẠI', cccd: '000000000001', von: '3.600.000.000' },
  { ho_ten: 'NGUYỄN VĂN ĐI', cccd: '000000000002', von: '5.400.000.000', cn: [{ den: 'h0', tien: '5400000000' }] },
];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const pg = await b.newPage();
  await pg.route('**/*', r => r.request().url().startsWith('http://app.test/')
    ? r.fulfill({ path: path.join(__dirname, '..', 'static', 'index.html'), contentType: 'text/html; charset=utf-8' }) : r.abort());
  await pg.goto('http://app.test/');
  await pg.evaluate(() => {
    current = 7; companies = [{ id: 7, ten: 'CTY THỬ', mst: '0300000001' }]; gpkdNap = async () => {};
    api = async p => p.startsWith('/api/gpkd-soan/nganh') ? { nganh: [], nguon: '' } : p.startsWith('/api/gpkd-soan/mau') ? { bien: {}, mau_rieng: [] } : {};
    for (const id of ['nhapLieuHome', 'nhapLieuContent', 'nhapLieuBody']) if (!document.getElementById(id)) { const d = document.createElement('div'); d.id = id; document.body.appendChild(d); }
  });
  await pg.evaluate('moSoanGpkd()');
  const chay = (loaiHinh, chuyenDoi) => pg.evaluate(([tv, loaiHinh, chuyenDoi]) => {
    document.getElementById('ss_dn_loai_hinh').value = loaiHinh;
    for (const k of ['chu_so_huu', 'cshhl']) document.getElementById('ssL_' + k).checked = true;
    document.getElementById('ssL_chuyen_doi').checked = !!chuyenDoi;
    if (chuyenDoi) document.getElementById('ssCd_den').value = chuyenDoi;
    ssTv = { ht: tv, moi: [], chu_tich: '' };
    ssCs = { ht: tv.map(x => ({ ho_ten: x.ho_ten, cccd: x.cccd, truc_tiep: '50' })), moi: [] };
    ssVeNguoi('tv');
    return { sau: ssTvSau().sau.map(x => x.ho_ten), dien: ssTaoDuLieuDien(), tong: document.getElementById('ssNguoiTong_tv').innerText, the: document.getElementById('ssSauVon_1').innerText };
  }, [TV(), loaiHinh, chuyenDoi]);
  const nhapTen = r => r.dien.nhom.filter(g => g.tao_moi).map(g => [g.vao_khoi.split(' || ')[0], (g.truong.find(t => t.ten === 'Họ tên') || {}).gia_tri]);
  // 2 thành viên -> 1 thành viên (chuyển đổi, hoặc loại hình ghi 1 thành viên): khối chủ sở hữu CHỈ nhập người ở lại
  for (const [lh, cd] of [['Công ty trách nhiệm hữu hạn hai thành viên trở lên', '1tv'], ['Công ty trách nhiệm hữu hạn một thành viên', '']]) {
    const r = await chay(lh, cd);
    assert.deepStrictEqual(r.sau, ['TRẦN THỊ Ở LẠI']);
    assert.match(r.tong, /1 thành viên/);
    assert.match(r.the, /đã chuyển hết vốn/);
    const n = nhapTen(r);
    assert.deepStrictEqual(n, [['Thông tin về chủ sở hữu', 'TRẦN THỊ Ở LẠI'], ['Thông tin về chủ sở hữu hưởng lợi', 'TRẦN THỊ Ở LẠI']], JSON.stringify(n));
    assert.strictEqual(r.dien.nhom.find(g => g.xoa_roi_tao).xoa_roi_tao.ten, 'NGUYỄN VĂN ĐI');
  }
  // công ty nhiều thành viên: người hết vốn chỉ bị XÓA dòng, không Tạo mới
  const r = await chay('Công ty trách nhiệm hữu hạn hai thành viên trở lên', '');
  assert.ok(!nhapTen(r).some(x => x[1] === 'NGUYỄN VĂN ĐI'), JSON.stringify(nhapTen(r)));
  assert.ok(r.dien.nhom.some(g => !g.truong.length && g.xoa_cu && g.xoa_cu[0].ten === 'NGUYỄN VĂN ĐI'));
  await b.close();
  console.log('OK test_gpkd_chuyen_het_von');
})().catch(e => { console.error(e); process.exit(1); });
