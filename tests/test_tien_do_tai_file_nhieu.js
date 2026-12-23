// Ca thật: 1 hóa đơn thường + 10142 máy tính tiền, tải 3854 file mà thanh báo 85% và "còn 18 phút" (thực tế còn hơn 2 giờ).
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../static/index.html', 'utf8');
const lay = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert(i >= 0 && j > i, a); return src.slice(i, j) };
const ctx = { document: { getElementById: () => null }, Date }; vm.createContext(ctx);
vm.runInContext(lay('const RE_TAG_THANG=', '\n') + '\n' + lay('function tdMoi()', 'async function watchFetchProgress') + '\nObject.assign(this,{tdMoi,tdXuLy,tdTinh,tdEta,tdThoiGian});', ctx);
const td = ctx.tdMoi(), ds = (t, n) => ctx.tdXuLy(td, { text: `${t}: [TIẾN ĐỘ chung] ✓ xong 12/12 tháng — đã lấy ${n} hóa đơn — đã chạy 1 phút` });
const f = (combo, cur, total) => ctx.tdXuLy(td, { stage: 'download', combo, nhan: 'Đang tải file', text: 'Đang tải file bán ra', cur, total });
ds('mua vào', 5000); ds('bán ra', 1); ds('bán ra (máy tính tiền)', 10142);      // mua vào KHÔNG tick tải XML
f('bán ra', 1, 1); assert.strictEqual(ctx.tdTinh(td), 45, 'xong 1 file không được nhảy lên 85%');
f('bán ra (máy tính tiền)', 3808, 10142); assert.strictEqual(ctx.tdEta(td, 0), null, 'chưa đủ mẫu thì chưa đoán');
f('bán ra (máy tính tiền)', 3854, 10142);
const p = ctx.tdTinh(td); assert(p >= 59 && p <= 61, '3854/10142 ≈ 60%: ' + p);
const e = ctx.tdEta(td, 60000); assert(Math.abs(e - 6288 / 46 * 60) < 5, 'còn ≈ 2 giờ 17 phút: ' + e);
assert.strictEqual(ctx.tdThoiGian(e), '2 giờ 16 phút');
f('bán ra (máy tính tiền)', 10142, 10142); assert.strictEqual(ctx.tdTinh(td), 85); assert.strictEqual(ctx.tdEta(td, 99999), null);
// Bước "lấy nốt chi tiết dòng hàng" (không tải XML): 73/6855 từng báo "còn 30 phút" suy từ % — nay theo tốc độ thật; dòng "lấy sẵn chi tiết" không làm sai %
const t2 = ctx.tdMoi(); ctx.tdXuLy(t2, { text: 'chi tiết dòng hàng: [TIẾN ĐỘ chung] đã lấy sẵn 5012/6855 trong lúc chờ danh sách' }); assert.strictEqual(Object.keys(t2.combo).length, 0);
ctx.tdXuLy(t2, { text: 'bán ra (máy tính tiền): [TIẾN ĐỘ chung] ✓ xong 12/12 tháng — đã lấy 10166 hóa đơn' });
const g = n => ctx.tdXuLy(t2, { stage: 'download', combo: 'chi tiết dòng hàng', nhan: 'Lấy nốt', text: 'Đang lấy nốt chi tiết dòng hàng', cur: n, total: 6855 });
g(73); assert.strictEqual(ctx.tdTinh(t2), 45); ctx.tdEta(t2, 0); g(173); assert(Math.abs(ctx.tdEta(t2, 60000) - 6682 / 100 * 60) < 5); g(6855); assert.strictEqual(ctx.tdTinh(t2), 85);
console.log('PASS: thanh % và thời gian còn lại tính theo số file và tốc độ tải thật');
