// Trang đăng nhập EasyInvoice (<mã số thuế>.easyinvoice.com.vn): đọc ảnh mã xác thực bằng phần mềm kế toán trên máy rồi ĐIỀN vào ô "Mã xác thực".
// Mở trang từ phần mềm (kèm #ketoan-dn=<mã>) thì điền thêm tên đăng nhập + mật khẩu đã lưu của công ty.
// Mở từ phần mềm: điền đủ tài khoản + mã thì TỰ BẤM ĐĂNG NHẬP, chưa vào được thì mở lại trang lấy mã mới và bấm tiếp cho tới khi vào được
// (người dùng xác nhận EasyInvoice không khoá tài khoản). Dừng khi: vào được, người dùng gõ / bấm vào ô nhập, hoặc quá 10 phút.
(() => {
  const khongDau = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase();
  const hien = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const oMa = () => {
    if (![...document.querySelectorAll('input[type=password]')].some(hien)) return null;      // không phải trang đăng nhập
    return [...document.querySelectorAll('input')].find(e => e.type !== 'password' && e.type !== 'hidden' && hien(e) && !e.disabled &&
      /captcha|ma xac thuc|xac thuc|ma xac nhan/.test(khongDau([e.placeholder, e.name, e.id, e.getAttribute('aria-label')].join(' ')))) || null;
  };
  // ảnh mã. Trang EasyInvoice thật: thẻ <img class="captcha-img"> bị ẨN (display:none), ảnh hiện ra chỉ là NỀN của khung .captcha
  // -> lấy điểm ảnh từ chính thẻ ẩn đó (cùng một lần tải với ảnh nền). Không có thì lấy ảnh nằm ngang gần ô nhập nhất.
  const anhMa = o => {
    const ds = [...document.querySelectorAll('img')];
    const ro = ds.find(i => /captcha/i.test([i.getAttribute('src'), i.id, i.className, i.alt].join(' ')));
    if (ro) return ro;
    const r = o.getBoundingClientRect();
    let tot = null, diem = 700;
    for (const i of ds) {
      if (!hien(i)) continue;
      const a = i.getBoundingClientRect();
      if (a.width < 60 || a.height < 20 || a.height > 150 || a.width / a.height < 1.4) continue;
      const xa = Math.abs((a.top + a.height / 2) - (r.top + r.height / 2)) * 3 + Math.abs(a.right - r.left);
      if (xa < diem) { diem = xa; tot = i; }
    }
    return tot;
  };
  // Ảnh EasyInvoice là dải dài 330×30, chữ số nằm giữa, hai bên chỉ có gạch nhiễu (đọc cả dải thì hay ra thừa ký tự) -> cắt lấy phần giữa.
  const anhCat = anh => {
    const W = anh.naturalWidth, H = anh.naturalHeight, dai = W / H > 6;
    const x = dai ? Math.round(W * 130 / 330) : 0, w = dai ? Math.round(W * 102 / 330) : W;
    const c = document.createElement('canvas'); c.width = w; c.height = H;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, w, H); g.drawImage(anh, x, 0, w, H, 0, 0, w, H);
    return c.toDataURL('image/png');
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
  // tài khoản: đổi mã trên địa chỉ lấy tài khoản đã lưu (xoá mã khỏi địa chỉ ngay), mỗi lần tải trang điền 1 lần
  let coTk = false, loiTk = '', duocBam = false, daDung = false, nguoiGo = false, henBam = 0, henLai = 0;
  const layXong = (async () => {
    const m = /ketoan-dn=([\w-]+)(?:&p=(\d+))?/.exec(location.hash || '');
    if (m) {
      try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { }
      const r = await hoiNen({ loai: 'ei-lay', kt: m[1], p: m[2] });
      if (r && r.loi) loiTk = r.loi;
    }
  })().catch(() => { });
  globalThis.ketoanEiLay = layXong;          // easyinvoice_nhap.js đợi lấy xong file rồi mới hỏi (đang đăng nhập sẵn thì trang trong nhận mã luôn)
  const dienTk = (async () => {
    await layXong;
    const t = await hoiNen({ loai: 'ei-tk' });
    if (!t || !t.user) return;
    daDung = daDung || !t.bam; duocBam = !daDung;
    if (nguoiGo) return;                       // người dùng đang gõ: không đè
    for (let i = 0; i < 20; i++) {
      const mk = [...document.querySelectorAll('input[type=password]')].find(hien);
      const ten = mk && [...document.querySelectorAll('input')].filter(e => hien(e) && !e.disabled && /^(text|email|)$/i.test(e.getAttribute('type') || '') &&
        (e.compareDocumentPosition(mk) & Node.DOCUMENT_POSITION_FOLLOWING)).pop();
      if (ten) { gan(ten, t.user); gan(mk, t.pass); coTk = true; return; }
      await new Promise(ok => setTimeout(ok, 300));
    }
  })().catch(() => { });
  let daDoc = null, daDien = '', dang = false, lanAnh = 0;
  document.addEventListener('load', e => { const o = oMa(); if (o && e.target === anhMa(o)) lanAnh++; }, true);      // bấm đổi mã: ảnh mã nạp lại -> đọc lại
  // mở lại trang đăng nhập bằng địa chỉ (không dùng reload: trang vừa gửi đăng nhập mà reload thì Chrome hỏi "gửi lại biểu mẫu")
  const moLai = ms => { clearTimeout(henLai); henLai = setTimeout(() => location.assign(location.pathname + location.search), ms); };
  const tayNguoi = e => {      // người dùng tự gõ / bấm vào ô nhập (sửa mật khẩu…): ngừng tự bấm
    if (!e.isTrusted || !(e.target instanceof HTMLInputElement) || !oMa()) return;
    nguoiGo = true;
    if (daDung) return;
    daDung = true; duocBam = false; clearTimeout(henBam); clearTimeout(henLai);
    hoiNen({ loai: 'ei-dung' });
    const o = oMa(); if (o) bao(o, 'đã ngừng tự bấm vì bạn đang nhập tay — xong thì bấm ĐĂNG NHẬP.', true);
  };
  document.addEventListener('keydown', tayNguoi, true);
  document.addEventListener('pointerdown', tayNguoi, true);
  const bamDangNhap = (o, ma) => {
    duocBam = false;
    bao(o, 'đã điền tài khoản và mã ' + ma + ' — đang bấm ĐĂNG NHẬP…');
    henBam = setTimeout(async () => {      // chờ trang kiểm tra ô mã xong rồi mới bấm
      const mk = [...document.querySelectorAll('input[type=password]')].find(hien), f = mk && mk.closest('form');
      const nut = [...(f || document).querySelectorAll('button, input[type=submit]')].find(e => hien(e) && /dang nhap/.test(khongDau(e.innerText || e.value)));
      if (!nut || o.value !== ma) { bao(o, 'đã điền tài khoản và mã — bạn bấm ĐĂNG NHẬP.', true); return; }
      const r = await hoiNen({ loai: 'ei-bam' });
      if (daDung) return;
      if (!r || !r.ok) { bao(o, 'đã điền tài khoản và mã — bạn bấm ĐĂNG NHẬP.', true); return; }
      bao(o, 'đang đăng nhập (lần ' + r.lan + ')… gõ vào ô bất kỳ để dừng.');
      nut.click();
      moLai(10000);      // bấm mà trang đứng yên (mã bị trang từ chối…): lấy mã mới rồi bấm tiếp
    }, 900);
  };
  let choTu = 0;
  const lam = async () => {
    if (dang) return;
    const o = oMa(); if (!o) return;
    const anh = anhMa(o);
    if (!anh || !anh.complete || !anh.naturalWidth) {          // đợi ảnh tải; quá 6 giây thì báo (đừng im lặng)
      if (!choTu) { choTu = Date.now(); bao(o, 'đang chờ ảnh mã xác thực…'); }
      else if (Date.now() - choTu > 6000) {
        bao(o, 'không lấy được ảnh mã trên trang này — gõ mã tay.', true);
        if (coTk && duocBam) { duocBam = false; moLai(3000); }
      }
      return;
    }
    choTu = 0;
    const khoa = anh.src + '|' + lanAnh;
    if (khoa === daDoc) return;
    if (o.value && o.value !== daDien && o.value !== o.defaultValue) return;          // người dùng đã tự gõ: không đè (mã cũ trang trả lại thì đè)
    dang = true;
    try {
      bao(o, 'đang đọc mã xác thực…');
      let cong = 8686;
      try { cong = (await chrome.storage.local.get('cong')).cong || 8686; } catch (e) { }
      let kq = null;
      try { kq = await hoiNen({ loai: 'nh-ocr-captcha', p: cong, b64: anhCat(anh) }); } catch (e) { kq = null; }
      daDoc = khoa;
      if (anh.src + '|' + lanAnh !== khoa) return;      // ảnh đã đổi trong lúc đọc
      if (o.value && o.value !== daDien && o.value !== o.defaultValue) return;
      const ma = chuanMa(kq && kq.ma);
      await dienTk;
      if (ma) {
        gan(o, ma); daDien = ma;
        if (coTk && duocBam) bamDangNhap(o, ma);
        else if (coTk && daDung) bao(o, 'đã ngừng tự bấm — kiểm tra rồi bấm ĐĂNG NHẬP (đã điền mã ' + ma + ').', true);
        else bao(o, loiTk ? 'đã điền mã ' + ma + '; chưa điền được tài khoản (' + loiTk + ').' : 'đã điền mã ' + ma + '. So với ảnh rồi bấm ĐĂNG NHẬP.', !!loiTk);
      }
      else {
        if (daDien) { gan(o, ''); daDien = ''; }
        if (kq && kq.ok && coTk && duocBam) { duocBam = false; bao(o, 'không đọc được mã này — đang đổi mã khác…', true); moLai(1500); }
        else bao(o, kq && kq.ok ? 'không đọc được mã này — gõ tay, hoặc tải lại trang (F5) để đổi mã.' : 'chưa kết nối được — hãy mở phần mềm kế toán rồi tải lại trang (F5), hoặc gõ mã tay.', true);
      }
    } finally { dang = false; }
  };
  setInterval(lam, 700);
  lam();
})();
