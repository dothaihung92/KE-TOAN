// Sau khi đăng nhập EasyInvoice (mở từ phần mềm, có file cần nhập): tìm mục tải hoá đơn từ Excel, TỰ CHỌN FILE vào ô chọn tệp.
// KHÔNG tự bấm tải lên / phát hành / ký — người dùng kiểm tra rồi tự bấm (hoá đơn đã phát hành không xoá được).
(() => {
  const khongDau = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase().replace(/\s+/g, ' ').trim();
  const hien = e => { if (!e) return false; const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const hoiNen = m => new Promise(ok => { try { chrome.runtime.sendMessage(m, k => ok(chrome.runtime.lastError ? null : k)); } catch (e) { ok(null); } });
  const trangDangNhap = () => /\/account\/log(on|in)/i.test(location.pathname) || [...document.querySelectorAll('input[type=password]')].some(hien) && !!document.querySelector('#captch, [name=captch]');
  const bao = (chu, loi) => {
    let b = document.getElementById('ketoan-ei-nhap');
    if (!b) {
      b = document.createElement('div'); b.id = 'ketoan-ei-nhap';
      b.style.cssText = 'position:fixed;right:14px;bottom:14px;z-index:2147483647;max-width:380px;padding:10px 14px;border-radius:8px;font:14px/1.4 sans-serif;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.25);pointer-events:none';
      (document.body || document.documentElement).appendChild(b);
    }
    b.style.background = loi ? '#b45309' : '#1d4ed8'; b.textContent = 'Phần mềm kế toán: ' + chu;
  };
  // mục "tải / upload / nhập hoá đơn từ Excel" trên menu (chỉ là ĐƯỜNG DẪN trong trang, bỏ các mục tải mẫu / tải về / phát hành / xoá / huỷ / ký)
  const timMuc = () => [...document.querySelectorAll('a[href]')].find(a => {
    const h = a.getAttribute('href') || '', t = khongDau(a.textContent + ' ' + (a.title || ''));
    if (!h || h.startsWith('#') || /^javascript:/i.test(h) || a.origin !== location.origin) return false;
    if (/mau|tai ve|download|phat hanh|xoa|huy|ky so|thay the|dieu chinh/.test(t)) return false;
    return /(upload|import|tai len|tai|nhap)\b.{0,30}(hoa don|excel)/.test(t) || (/upload|import/i.test(h) && /hoa don|excel/.test(t));
  });
  const oTep = () => [...document.querySelectorAll('input[type=file]')].find(e => {
    const nhan = (e.getAttribute('accept') || '').toLowerCase();
    if (nhan && !/xls|excel|spreadsheet/.test(nhan)) return false;
    if (!hien(e) && !hien(e.parentElement)) return false;          // ô nằm trong hộp thoại đang đóng: đợi mở ra
    return !!nhan || /upload|import/i.test(location.pathname) || /excel|upload/.test(khongDau((e.closest('form, .modal, [role=dialog]') || document.body).textContent).slice(0, 2000));
  });
  // nhật ký cấu trúc trang (địa chỉ, tên mục menu, chữ trên nút, ô chọn tệp — KHÔNG ghi dữ liệu trong ô) để chỉnh cho đúng trang thật
  const nhatKy = v => {
    const ten = e => String(e.innerText || e.value || e.title || '').replace(/\s+/g, ' ').trim().slice(0, 60);
    const link = [...document.querySelectorAll('a[href]')].filter(a => a.origin === location.origin && ten(a)).map(a => ten(a) + ' -> ' + a.pathname);
    const nut = [...document.querySelectorAll('button, input[type=submit], input[type=button], a.btn')].filter(hien).map(ten).filter(Boolean);
    const tep = [...document.querySelectorAll('input[type=file]')].map(e => `id=${e.id} name=${e.name} accept=${e.getAttribute('accept') || ''} hien=${hien(e) || hien(e.parentElement)}`);
    return ['trang ' + location.pathname, '  menu: ' + [...new Set(link)].slice(0, 50).join(' | '), '  nút: ' + [...new Set(nut)].slice(0, 30).join(' | '), '  ô tệp: ' + (tep.join(' ; ') || '(không có)')]
      .map(x => x.slice(0, 390));
  };
  (async () => {
    if (trangDangNhap()) return;
    await globalThis.ketoanEiLay;
    const v = await hoiNen({ loai: 'ei-vao' });
    if (!v || !v.b64) return;
    const ghi = dong => hoiNen({ loai: 'ih-nk', ma: v.ma, p: v.p, dong });
    await ghi(nhatKy(v));
    bao('có file ' + v.ten + ' chờ nhập — mở mục tải hoá đơn từ Excel, tiện ích sẽ tự chọn file.');
    if (!v.mo && !oTep()) {
      const a = timMuc();
      if (a) { await hoiNen({ loai: 'ei-mo' }); await ghi(['  tự mở mục: ' + String(a.textContent).replace(/\s+/g, ' ').trim().slice(0, 60) + ' -> ' + a.pathname]); location.assign(a.href); return; }
    }
    let soO = -1;
    const hen = setInterval(async () => {
      const n = document.querySelectorAll('input[type=file]').length + [...document.querySelectorAll('input[type=file]')].filter(e => hien(e) || hien(e.parentElement)).length * 100;
      if (soO >= 0 && n !== soO) ghi(nhatKy(v));          // hộp thoại mới mở ra: ghi lại cấu trúc
      soO = n;
      const o = oTep();
      if (!o) return;
      clearInterval(hen);
      try {
        const nhi = Uint8Array.from(atob(v.b64), c => c.charCodeAt(0));
        const dt = new DataTransfer();
        dt.items.add(new File([nhi], v.ten, { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
        o.files = dt.files;
        for (const s of ['input', 'change']) o.dispatchEvent(new Event(s, { bubbles: true }));
        await hoiNen({ loai: 'ei-xong' });
        bao('đã chọn file ' + v.ten + '. Kiểm tra rồi bấm nút tải lên. Xem lại hoá đơn trước khi phát hành.');
        setTimeout(() => ghi(['  đã chọn file vào ô tệp'].concat(nhatKy(v))), 2500);
      } catch (e) { bao('không tự chọn được file (' + String(e.message || e).slice(0, 80) + ') — chọn tay file trong thư mục Tải xuống.', true); ghi(['  lỗi chọn file: ' + e.message]); }
    }, 1000);
  })();
})();
