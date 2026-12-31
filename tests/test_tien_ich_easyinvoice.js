// Tiện ích: điền mã xác thực trang đăng nhập EasyInvoice (trang giả, phần nền giả). Chạy: node tests/test_tien_ich_easyinvoice.js
const assert = require('assert'), fs = require('fs'), path = require('path');
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const js = fs.readFileSync(path.join(__dirname, '../tien_ich_chrome/xuat_don_tmdt/easyinvoice.js'), 'utf8');
const anh = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60"><rect width="200" height="60" fill="gray"/></svg>');
(async () => {
  const b = await chromium.launch();
  const mo = async (tra, sanCo = '', tk = {}, cuTrang = '', go = false) => {      // sanCo: người dùng đã gõ; cuTrang: mã cũ trang trả lại
    const p = await b.newPage();               // mỗi ca một trang mới (script cũ không chạy tiếp)
    await p.setContent(`<input placeholder="Tên đăng nhập"><input type="password"><img src='${anh}' width="200" height="60"><input id="ma" placeholder="Mã xác thực" value="${cuTrang}"><button onclick="window.daBam=1">ĐĂNG NHẬP</button>`);
    await p.evaluate(([t, tk]) => { window.chrome = { runtime: { sendMessage: (m, f) => { if (m.loai === 'ei-tk') return f(tk); if (m.loai === 'ei-bam') { window.ghiBam = (window.ghiBam || 0) + 1; return f({ ok: true, lan: window.ghiBam }); } if (m.loai === 'ei-dung') { window.daGuiDung = 1; return f({}); } window.gui = m; f(t); } }, storage: { local: { get: async () => ({}) } } }; }, [tra, tk]);
    if (sanCo) await p.evaluate(v => { document.getElementById('ma').value = v; }, sanCo);
    await p.addScriptTag({ content: js });
    if (go) { await p.waitForTimeout(300); await p.press('input[type=password]', 'End'); }      // người dùng gõ phím thật vào ô mật khẩu
    await p.waitForTimeout(2200);
    return p.evaluate(() => ({ ten: document.querySelector('input').value, mk: document.querySelector('input[type=password]').value, ma: document.getElementById('ma').value, bao: (document.getElementById('ketoan-ma-xac-thuc') || {}).textContent || '', daBam: !!window.daBam, ghiBam: window.ghiBam || 0, daGuiDung: !!window.daGuiDung, gui: window.gui }));
  };
  let k = await mo({ ok: true, ma: 'O796' });
  assert.equal(k.ma, '0796'); assert.ok(!k.daBam, 'không tự bấm Đăng nhập'); assert.equal(k.gui.loai, 'nh-ocr-captcha'); assert.ok(k.gui.b64.startsWith('data:image/png'));
  k = await mo({ ok: true, ma: 'ab' }); assert.equal(k.ma, ''); assert.ok(k.bao.includes('không đọc được'));
  k = await mo(null); assert.equal(k.ma, ''); assert.ok(k.bao.includes('chưa kết nối'));
  k = await mo({ ok: true, ma: '1139' }, '55'); assert.equal(k.ma, '55', 'không đè mã người dùng gõ'); assert.ok(!k.gui);
  // có tài khoản đã lưu (mở từ phần mềm): điền tên + mật khẩu + mã rồi TỰ BẤM ĐĂNG NHẬP
  k = await mo({ ok: true, ma: '1139' }, '', { user: 'ketoan', pass: 'Mk#1', bam: true });
  assert.deepEqual([k.ten, k.mk, k.ma, k.daBam, k.ghiBam], ['ketoan', 'Mk#1', '1139', true, 1]);
  // người dùng đã nhập tay ở lần trước (đã ngừng): điền lại nhưng KHÔNG tự bấm
  k = await mo({ ok: true, ma: '1139' }, '', { user: 'ketoan', pass: 'Mk#1', bam: false });
  assert.deepEqual([k.ten, k.ma, k.daBam], ['ketoan', '1139', false]); assert.ok(k.bao.includes('đã ngừng tự bấm'));
  // đăng nhập hỏng, trang trả lại mã cũ trong ô: vẫn đè mã mới rồi bấm tiếp
  k = await mo({ ok: true, ma: '1139' }, '', { user: 'ketoan', pass: 'Mk#1', bam: true }, '7777');
  assert.deepEqual([k.ma, k.daBam], ['1139', true]);
  // người dùng gõ vào ô (sửa mật khẩu): ngừng tự bấm
  k = await mo({ ok: true, ma: '1139' }, '', { user: 'ketoan', pass: 'Mk#1', bam: true }, '', true);
  assert.deepEqual([k.daBam, k.daGuiDung], [false, true]);
  // không đọc được mã: không bấm
  k = await mo({ ok: true, ma: 'ab' }, '', { user: 'ketoan', pass: 'Mk#1', bam: true }); assert.ok(!k.daBam);
  k = await mo({ ok: true, ma: '1139' });
  assert.deepEqual([k.ten, k.mk], ['', ''], 'không có tài khoản: để trống');
  // đúng cấu trúc trang thật: <img class="captcha-img"> nằm trong khung ẨN, ảnh hiện là nền của .captcha; ảnh 330x30 chỉ đọc phần giữa
  const p = await b.newPage();
  const dai = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="330" height="30"><rect width="330" height="30" fill="gray"/></svg>');
  await p.setContent(`<input type="password"><div style="display:none"><img class="captcha-img" src='${dai}'></div><div class="captcha" style="width:290px;height:74px;background-image:url(&quot;x&quot;)"></div><input id="captch" name="captch" placeholder="Mã xác thực">`);
  await p.evaluate(() => { window.chrome = { runtime: { sendMessage: (m, f) => { if (m.loai === 'ei-tk') return f({}); window.gui = m; f({ ok: true, ma: '5592' }); } }, storage: { local: { get: async () => ({}) } } }; });
  await p.addScriptTag({ content: js });
  await p.waitForTimeout(900);
  assert.equal(await p.inputValue('#captch'), '5592');
  const rong = await p.evaluate(() => new Promise(ok => { const i = new Image(); i.onload = () => ok([i.naturalWidth, i.naturalHeight]); i.src = window.gui.b64; }));
  assert.deepEqual(rong, [102, 30]);
  await b.close();
  console.log('OK test_tien_ich_easyinvoice');
})().catch(e => { console.error(e); process.exit(1); });
