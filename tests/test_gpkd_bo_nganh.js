// "Bỏ ngành, nghề": ngành đã chọn không còn trong khung chọn; dòng đã chọn có đủ tên ngành + chi tiết.
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../static/index.html', 'utf8');
const lay = (ten) => { const i = src.indexOf('function ' + ten + '('); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}') { d--; if (d === 0) return src.slice(i, k + 1) } } };
const gon = src.match(/const ssGonTen=.*;/)[0];
const code = gon + '\n' + ['ssTenDk', 'ssCanhBaoMa', 'ssNganhHt', 'ssTenNganh', 'ssTuyChonBo', 'ssChonNganhBo', 'ssBoSungNganhBo', 'ssNguoiTuGom', 'ssLoaiTaiSanGom', 'ssTienDep', 'ssSoVnd', 'ssHienTrangTuGom'].map(lay).join('\n');
const d = (i, o) => Object.entries(o).map(([k, v]) => [`Ngành nghề kinh doanh #${i} - ${k}`, v]);
const khoi = [{ khoi: 'Ngành nghề kinh doanh', cap: [
  ...d(1, { 'Mã số ngành': '1622', 'Tên ngành': 'Sản xuất đồ gỗ xây dựng', 'Chi tiết (Tên ngành)': '(không hoạt động tại trụ sở)' }),   // nút mới: tách riêng
  ...d(2, { 'Mã số ngành': '2396', 'Tên ngành': '(trừ sản xuất vật liệu xây dựng)' }),                                                   // nút cũ: chỉ có chi tiết
  ...d(3, { 'Mã số ngành': '4101', 'Tên ngành': 'Xây dựng nhà để ở Chi tiết: Xây nhà phố' })] }];                                       // gộp 1 ô
const f = new Function('khoi', `let gpkdCid=1,current=1,gpkdKhoi=khoi,ssHienTrang=null,ssNganh={them:[],bo:[],sua:[]},ssDmMa={},ssDmCu={},ssDmNganh=[],ssDmTenGon={},ssVe=0;
  const vbEsc=x=>x,ssEsc=x=>String(x),ssVeNganh=()=>{ssVe++};${code};
  ssHienTrang=ssHienTrangTuGom();
  const ht=ssHienTrang.nganh.map(x=>[x.ma,x.ten,x.chi_tiet]);
  ssDmMa={'2396':'Cắt tạo dáng và hoàn thiện đá'};
  const dau=ssTuyChonBo();
  ssChonNganhBo(1);
  const sau=ssTuyChonBo(),bo=JSON.parse(JSON.stringify(ssNganh.bo));
  ssNganh.bo.splice(0,1);const xoa=ssTuyChonBo();
  ssNganh.bo=[{ma:'1622',ten:'',ghi_chu:''}];const bu=ssBoSungNganhBo(),buDong=ssNganh.bo[0];
  ssNganh.bo=ssHienTrang.nganh.map(x=>({ma:x.ma}));const het=ssTuyChonBo();
  ssDmMa={'4663':'Bán buôn mô tô, xe máy','4673':'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng'};ssDmCu={'4663':'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng','3100':'Sản xuất giường, tủ, bàn, ghế'};
  ssDmNganh=Object.entries(ssDmMa);ssDmNganh.forEach(([m,t])=>{ssDmTenGon[ssGonTen(t)]=m});
  const tenCu=[ssTenDk({ma:'4663',mau:'xanh lá'}),ssTenDk({ma:'4663'})];
  ssNganh.them=[{ma:'4663',ten:'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng'},{ma:'3100',ten:''},{ma:'4673',ten:'Bán buôn vật liệu, thiết bị lắp đặt khác trong xây dựng'}];
  const cb=[0,1,2].map(ssCanhBaoMa);
  return {tenCu,cb,ht,dau,sau,bo,xoa,bu,buDong,het}`);
const r = f(khoi);
const ok = (c, m) => { if (!c) { console.error('SAI', m, JSON.stringify(r)); process.exit(1) } };
ok(JSON.stringify(r.ht[0]) === JSON.stringify(['1622', 'Sản xuất đồ gỗ xây dựng', '(không hoạt động tại trụ sở)']), 'tên và chi tiết lấy riêng');
ok(r.ht[1][1] === '' && r.ht[1][2] === '(trừ sản xuất vật liệu xây dựng)', 'dữ liệu nút cũ');
ok(r.ht[2][1] === 'Xây dựng nhà để ở' && r.ht[2][2] === 'Xây nhà phố', 'tên + Chi tiết gộp 1 ô');
ok(r.dau.includes('2396 — Cắt tạo dáng'), 'khung chọn hiện tên theo danh mục khi cổng không có tên');
ok(!r.sau.includes('2396') && r.sau.includes('1622') && r.sau.includes('4101'), 'mã đã chọn biến khỏi khung');
ok(r.bo[0].ten === 'Cắt tạo dáng và hoàn thiện đá' && r.bo[0].chi_tiet === '(trừ sản xuất vật liệu xây dựng)', 'dòng đã chọn đủ tên + chi tiết');
ok(r.xoa.includes('2396'), 'xoá dòng thì mã hiện lại trong khung');
ok(r.bu && r.buDong.ten === 'Sản xuất đồ gỗ xây dựng' && r.buDong.chi_tiet === '(không hoạt động tại trụ sở)', 'bản nháp cũ được điền lại');
ok(r.het.includes('đã chọn hết'), 'chọn hết');
ok(r.tenCu[0].includes('vật liệu') && r.tenCu[1].includes('mô tô'), 'mã bị tô màu lấy tên cũ, mã không tô lấy tên mới');
ok(r.cb[0].includes('Đổi sang 4673') && r.cb[1].includes('không có trong danh mục QĐ 36/2025') && r.cb[2] === '', 'cảnh báo mã cũ ở mục bổ sung');
console.log('PASS: bỏ ngành — khung chọn lọc mã đã chọn, dòng chọn đủ tên ngành và chi tiết.');
