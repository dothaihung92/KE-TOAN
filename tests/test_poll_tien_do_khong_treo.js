// Thanh tiến độ tra cứu đứng im ("Đang lấy nốt chi tiết dòng hàng ...") cho tới khi chuyển công ty rồi quay lại:
// vòng theo dõi chờ 1 request không bao giờ trả lời. api() có timeout -> huỷ request treo để vòng tự thử lại.
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const h = fs.readFileSync(path.join(__dirname, '..', 'static', 'index.html'), 'utf8');
const m = h.match(/async function api\(path,opts=\{\}\)\{[\s\S]*?\n\}/);
assert(m, 'không tìm thấy api()');
const ctx = { AbortController, setTimeout, clearTimeout, licenseKiemTraLai: () => {} };
let goi = 0;
ctx.fetch = (url, o) => new Promise((ok, loi) => {           // máy chủ không bao giờ trả lời
  goi++;
  if (o && o.signal) o.signal.addEventListener('abort', () => { const e = new Error('aborted'); e.name = 'AbortError'; loi(e); });
});
vm.createContext(ctx);
vm.runInContext(m[0] + ';this.api=api;', ctx);
(async () => {
  const t0 = Date.now();
  await assert.rejects(ctx.api('/api/fetch-status/1?cursor=0', { timeout: 200 }), /Hết thời gian chờ/);
  assert(Date.now() - t0 < 2000 && goi === 1);
  console.log('PASS 1: api() với timeout huỷ request treo và báo lỗi (vòng theo dõi tự thử lại).');
  assert(/api\(`\/api\/fetch-status\/\$\{fetchCid\}\?cursor=\$\{cursor\}`,\{timeout:\d+\}\)/.test(h), 'vòng theo dõi tiến độ phải có timeout');
  assert((h.match(/tra-cuu-captcha[^;]*timeout:15000/g) || []).length >= 4, 'hộp captcha tra cứu phải có timeout');
  console.log('PASS 2: theo dõi tiến độ + hộp captcha tra cứu đều có timeout.');
})().catch(e => { console.error(e); process.exit(1); });
