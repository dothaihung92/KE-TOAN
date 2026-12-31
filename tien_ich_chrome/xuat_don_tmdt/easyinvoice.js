// Trang đăng nhập EasyInvoice (<mã số thuế>.easyinvoice.com.vn): đọc ảnh mã xác thực bằng phần mềm kế toán trên máy rồi ĐIỀN vào ô "Mã xác thực".
// Chỉ điền mã — người dùng tự bấm ĐĂNG NHẬP (đọc nhầm mà tự bấm nhiều lần thì tài khoản dễ bị khoá). Không tải lại ảnh (tải lại là trang đổi mã khác).
(() => {
  const khongDau = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase();
  const hien = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const oMa = () => {
    if (![...document.querySelectorAll('input[type=password]')].some(hien)) return null;      // không phải trang đăng nhập
    return [...document.querySelectorAll('input')].find(e => e.type !== 'password' && e.type !== 'hidden' && hien(e) && !e.disabled &&
      /captcha|ma xac thuc|xac thuc|ma xac nhan/.test(khongDau([e.placeholder, e.name, e.id, e.getAttribute('aria-label')].join(' ')))) || null;
  };
  // ảnh mã: ảnh nằm ngang, gần ô nhập nhất (ưu tiên ảnh có chữ "captcha" trong địa chỉ / tên)
  const anhMa = o => {
    const r = o.getBoundingClientRect();
    let tot = null, diem = Infinity;
    for (const i of document.querySelectorAll('img')) {
      if (!hien(i)) continue;
      const a = i.getBoundingClientRect();
      if (a.width < 60 || a.height < 20 || a.height > 150 || a.width / a.height < 1.4) continue;
      const xa = Math.abs((a.top + a.height / 2) - (r.top + r.height / 2)) * 3 + Math.abs(a.right - r.left);
      const d = xa - (/captcha/i.test([i.src, i.id, i.className, i.alt].join(' ')) ? 100000 : 0);
      if ((d < 0 || xa < 700) && d < diem) { diem = d; tot = i; }
    }
    return tot;
  };
  const chuanMa = s => {                       // mã EasyInvoice chỉ gồm chữ số: sửa các ký tự hay bị đọc nhầm
    const t = String(s || '').replace(/\s/g, '').replace(/[oOQD]/g, '0').replace(/[lIi|]/g, '1').replace(/[zZ]/g, '2').replace(/[sS]/g, '5').replace(/B/g, '8').replace(/[gq]/g, '9');
    return /^\d{4}$/.test(t) ? t : '';
  };
  const hoiNen = m => new Promise(ok => { try { chrome.runtime.sendMessage(m, k => ok(chrome.runtime.lastError ? null : k)); } catch (e) { ok(null); } });
  const bao = (o, chu, loi) => {
    let b = document.getElementById('ketoan-ma-xac-thuc');
    if (!b) {
      b = document.createElement('div'); b.id = 'ketoan-ma-xac-thuc';
      b.style.cssText = 'position:fixed;right:14px;bottom:14px;z-index:2147483647;max-width:340px;padding:10px 14px;border-radius:8px;font:14px/1.4 sans-serif;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.25)';
      (document.body || document.documentElement).appendChild(b);
    }
    b.style.background = loi ? '#b45309' : '#15803d'; b.textContent = 'Phần mềm kế toán: ' + chu;
  };
  const gan = (o, v) => {
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(o, v);
    for (const s of ['input', 'change', 'keyup']) o.dispatchEvent(new Event(s, { bubbles: true }));
  };
  let daDoc = null, daDien = '', dang = false, lanAnh = 0;
  document.addEventListener('load', e => { const o = oMa(); if (o && e.target === anhMa(o)) lanAnh++; }, true);      // bấm đổi mã: ảnh mã nạp lại -> đọc lại
  const lam = async () => {
    if (dang) return;
    const o = oMa(); if (!o) return;
    const anh = anhMa(o); if (!anh || !anh.complete || !anh.naturalWidth) return;
    const khoa = anh.src + '|' + lanAnh;
    if (khoa === daDoc) return;
    if (o.value && o.value !== daDien) return;          // người dùng đã tự gõ: không đè
    dang = true;
    try {
      let b64 = '';
      try {
        const c = document.createElement('canvas'); c.width = anh.naturalWidth; c.height = anh.naturalHeight;
        const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(anh, 0, 0);
        b64 = c.toDataURL('image/png');
      } catch (e) { b64 = ''; }
      let cong = 8686;
      try { cong = (await chrome.storage.local.get('cong')).cong || 8686; } catch (e) { }
      let clip;
      if (!b64) { const a = anh.getBoundingClientRect(), k = window.devicePixelRatio || 1; clip = { x: Math.round(a.left * k), y: Math.round(a.top * k), w: Math.round(a.width * k), h: Math.round(a.height * k) }; }
      const kq = await hoiNen({ loai: 'nh-ocr-captcha', p: cong, b64, clip });
      daDoc = khoa;
      if (anh.src + '|' + lanAnh !== khoa) return;      // ảnh đã đổi trong lúc đọc
      if (o.value && o.value !== daDien) return;
      const ma = chuanMa(kq && kq.ma);
      if (ma) { gan(o, ma); daDien = ma; bao(o, 'đã điền mã ' + ma + '. So với ảnh rồi bấm ĐĂNG NHẬP.'); }
      else {
        if (daDien) { gan(o, ''); daDien = ''; }
        bao(o, kq && kq.ok ? 'không đọc được mã này — gõ tay, hoặc bấm vào ảnh để đổi mã.' : 'chưa kết nối được — hãy mở phần mềm kế toán rồi tải lại trang (F5), hoặc gõ mã tay.', true);
      }
    } finally { dang = false; }
  };
  setInterval(lam, 700);
  lam();
})();
