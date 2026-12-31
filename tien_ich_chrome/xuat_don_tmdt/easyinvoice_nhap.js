// EasyInvoice, sau khi đăng nhập (mở từ phần mềm, có file cần nhập) — TỰ ĐỘNG IMPORT theo đúng các bước trên trang:
//   Quản lý hoá đơn > Upload hóa đơn 78 (danh sách giao dịch) > Tạo mới > chọn Ký hiệu mẫu số, Bảng mã, file > Upload dữ liệu > đọc cột Trạng thái.
// Mỗi lần chạy từ phần mềm chỉ bấm "Upload dữ liệu" ĐÚNG 1 LẦN; file cùng tên đã có trong danh sách (không phải dòng lỗi) thì KHÔNG upload lại (tránh trùng hoá đơn).
// KHÔNG ký số / phát hành: người dùng xem lại hoá đơn rồi tự ký.
(() => {
  const khongDau = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase().replace(/\s+/g, ' ').trim();
  const gon = s => String(s || '').replace(/\s+/g, ' ').trim();
  const hien = e => { if (!e) return false; const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const cho = ms => new Promise(ok => setTimeout(ok, ms));
  const hoiNen = m => new Promise(ok => { try { chrome.runtime.sendMessage(m, k => ok(chrome.runtime.lastError ? null : k)); } catch (e) { ok(null); } });
  const trangDangNhap = () => /\/account\/log(on|in)/i.test(location.pathname) || [...document.querySelectorAll('input[type=password]')].some(hien) && !!document.querySelector('#captch, [name=captch]');
  const chuNut = e => gon(e.innerText || e.value || e.title);
  const DUONG_UPLOAD = '/Transaction/Upload?TypeTran=78';
  const RE_KY_HIEU = /\b([1-6]?[CK]\d{2}[A-Z]{3})\b/;
  const bao = (chu, loi) => {
    let b = document.getElementById('ketoan-ei-nhap');
    if (!b) {
      b = document.createElement('div'); b.id = 'ketoan-ei-nhap';
      b.style.cssText = 'position:fixed;right:14px;bottom:14px;z-index:2147483647;max-width:380px;padding:10px 14px;border-radius:8px;font:14px/1.4 sans-serif;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.25);pointer-events:none';
      (document.body || document.documentElement).appendChild(b);
    }
    b.style.background = loi ? '#b45309' : '#1d4ed8'; b.textContent = 'Phần mềm kế toán: ' + chu;
  };
  // nhật ký cấu trúc trang (địa chỉ, mục menu, chữ trên nút, ô chọn) để chỉnh cho đúng khi trang thật khác dự kiến — KHÔNG ghi dữ liệu hoá đơn
  const nhatKy = () => {
    const link = [...document.querySelectorAll('a[href]')].filter(a => a.origin === location.origin && /upload|transaction/i.test(a.href)).map(a => gon(a.textContent).slice(0, 40) + ' -> ' + a.pathname + a.search);
    const nut = [...document.querySelectorAll('button, input[type=submit], input[type=button], a.btn')].filter(hien).map(e => e.tagName + (e.id ? '#' + e.id : '') + ' ' + chuNut(e).slice(0, 40));
    const chon = [...document.querySelectorAll('select')].map(s => `${s.id || s.name}[${[...s.options].slice(0, 8).map(o => gon(o.text).slice(0, 25)).join(',')}]=${gon((s.selectedOptions[0] || {}).text).slice(0, 25)}`);
    const tep = [...document.querySelectorAll('input[type=file]')].map(e => `id=${e.id} name=${e.name} accept=${e.getAttribute('accept') || ''} hien=${hien(e)}`);
    return ['trang ' + location.pathname + location.search, '  link upload: ' + [...new Set(link)].join(' | '), '  nút: ' + [...new Set(nut)].slice(0, 30).join(' | '), '  ô chọn: ' + chon.join(' ; '), '  ô tệp: ' + (tep.join(' ; ') || '(không có)')]
      .map(x => x.slice(0, 390));
  };

  // ---- trang danh sách "Upload hóa đơn thông tư 78" ----
  const bangDs = () => {
    for (const t of document.querySelectorAll('table')) {
      const hang = [...t.querySelectorAll('tr')].find(r => { const c = [...r.cells].map(x => khongDau(x.textContent)); return c.includes('ten file') && c.includes('trang thai'); });
      if (!hang) continue;
      const cot = [...hang.cells].map(x => khongDau(x.textContent));
      return { t, iTen: cot.indexOf('ten file'), iTt: cot.indexOf('trang thai'), n: cot.length };
    }
    return null;
  };
  const dongDs = () => {      // [{ten, tt}] — bảng chưa có dòng nào thì []
    const b = bangDs(); if (!b) return [];
    // tiêu đề và dữ liệu có thể nằm ở 2 bảng (tiêu đề cố định): lấy mọi hàng cùng số cột
    return [...(b.t.closest('.portlet, .panel, .box, form') || b.t.parentElement || document).querySelectorAll('tr')]
      .filter(r => r.cells.length === b.n && r.querySelector('td')).map(r => ({ ten: gon(r.cells[b.iTen].textContent), tt: gon(r.cells[b.iTt].textContent) }))
      .filter(x => x.ten && khongDau(x.ten) !== 'ten file');
  };
  const boDuoi = s => khongDau(s).replace(/\.xlsx?$/, '');
  const laLoi = tt => /loi|that bai|khong thanh cong|tu choi|khong hop le/.test(khongDau(tt));
  const laXong = tt => !laLoi(tt) && !/chua|dang/.test(khongDau(tt)) && /thanh cong|hoan thanh|hoan tat|da upload|da xu ly|da tao/.test(khongDau(tt));

  // ---- trang "Upload dữ liệu" ----
  const oTep = () => { const ds = [...document.querySelectorAll('input[type=file]')].filter(e => { const a = (e.getAttribute('accept') || '').toLowerCase(); return !e.disabled && (!a || /xls|excel|spreadsheet|\*\/\*/.test(a)); }); return ds.find(hien) || ds[0] || null; };
  const nutUpload = () => { const ds = [...document.querySelectorAll('button, input[type=submit], input[type=button], a')].filter(e => hien(e) && !e.closest('.breadcrumb, .page-breadcrumb, .page-sidebar, nav, li') && khongDau(chuNut(e)) === 'upload du lieu'); return ds.find(e => e.tagName !== 'A') || ds[0] || null; };
  const giaTriThat = o => !!o && String(o.value).trim() !== '' && !/^(chon|-+|\.+)/.test(khongDau(o.text)) && khongDau(o.text) !== '';
  const daChon = s => giaTriThat(s.selectedOptions[0]);
  const chonO = (s, o) => { s.value = o.value; if (s.selectedOptions[0] !== o) s.selectedIndex = [...s.options].indexOf(o); for (const e of ['input', 'change']) s.dispatchEvent(new Event(e, { bubbles: true })); };
  const kyHieu = o => (RE_KY_HIEU.exec(gon(o.text).toUpperCase()) || [])[1] || '';
  const cacO = f => {      // ô Ký hiệu mẫu số + các ô chọn còn lại (Bảng mã…)
    const vung = f.closest('form') || f.closest('.portlet, .panel, .box, .card, .modal') || document, ds = [...vung.querySelectorAll('select')].filter(s => !s.disabled);
    const nhan = s => khongDau([s.id, s.name, (s.closest('.form-group, .row, tr') || {}).textContent].join(' ').slice(0, 300));
    const kh = ds.find(s => [...s.options].some(kyHieu)) || ds.find(s => /ky hieu|mau so|pattern|serial/.test(nhan(s))) || null;
    return { kh, khac: ds.filter(s => s !== kh && (/bang ma/.test(nhan(s)) || [...s.options].some(o => /unicode/i.test(o.text)))) };
  };
  const chonKyHieu = (s, v) => {      // -> '' đã chọn; 'cho' cần người dùng chọn; chuỗi khác = lỗi
    const ds = [...s.options].filter(o => giaTriThat(o) && kyHieu(o)); if (!ds.length) return 'cho';
    const bo1 = k => k.replace(/^\d/, ''), muon = String(v.mau || '').toUpperCase().replace(/\s/g, '');
    if (muon) { const o = ds.find(o => kyHieu(o) === muon) || ds.find(o => bo1(kyHieu(o)) === bo1(muon)); if (o) { chonO(s, o); return ''; } return 'cho'; }
    const nam = String(v.nam || ''), dung = nam ? ds.filter(o => bo1(kyHieu(o)).slice(1, 3) === nam) : ds;
    if (!dung.length) return 'EasyInvoice không có ký hiệu hoá đơn năm 20' + nam + ' (đang có: ' + ds.map(kyHieu).join(', ') + ') — kiểm tra ngày hoá đơn trong file';
    const thuong = dung.filter(o => bo1(kyHieu(o))[3] !== 'M');      // nhiều ký hiệu: ưu tiên hoá đơn thường (T), không phải máy tính tiền (M)
    const con = dung.length > 1 && thuong.length ? thuong : dung;
    if (con.length !== 1) return 'cho';
    chonO(s, con[0]); return '';
  };
  const RE_LOI = /nhap thong tin|vui long|bat buoc|khong hop le|khong dung|khong duoc|khong thanh cong|that bai|loi/;
  const loiTrang = () => [...new Set([...document.querySelectorAll('.field-validation-error, .validation-summary-errors, .alert, .toast-message, .toast-error, .help-block, .text-danger, .error, .noty_text, .modal, .bootbox, [role=dialog]')]
    .filter(hien).map(e => gon(e.innerText).slice(0, 300)).filter(t => t && !/chon file \.?xlsx? upload/.test(khongDau(t)) && !/^\(?\*\)?$/.test(t)))];

  (async () => {
    if (trangDangNhap()) return;
    await globalThis.ketoanEiLay;
    let v = await hoiNen({ loai: 'ei-vao' });
    if (!v || !v.b64) return;
    const ghi = dong => hoiNen({ loai: 'ih-nk', ma: v.ma, p: v.p, dong });
    const buoc = (chu, loi) => { bao(chu, loi); return hoiNen({ loai: 'ih-bao', ma: v.ma, p: v.p, buoc: true, msg: chu }); };
    const luu = async o => { const r = await hoiNen({ loai: 'ei-buoc', o }); if (r && r.ok) Object.assign(v, o); return !!(r && r.ok); };
    const ket = async (ok, msg) => { bao(msg, !ok); await ghi(['  KẾT QUẢ: ' + (ok ? 'xong — ' : 'chưa xong — ') + msg].concat(ok ? [] : nhatKy())); await hoiNen({ loai: 'ih-bao', ma: v.ma, p: v.p, ok, msg }); await hoiNen({ loai: 'ei-xong' }); };
    const di = async (url, chu) => { await buoc(chu); await ghi(['  ' + chu + ' -> ' + new URL(url, location.href).pathname]); location.assign(url); };
    const DS_78 = () => [...document.querySelectorAll('a[href]')].find(a => a.origin === location.origin && !/^(#|javascript:)/i.test(a.getAttribute('href')) && !/\/upload\b/i.test(a.pathname) && (/^upload hoa don( thong tu)?( 78)?$/.test(khongDau(a.textContent)) || /\/transaction\b/i.test(a.pathname) && /typetran=78/i.test(a.search)));
    const urlDs = () => v.ds || (DS_78() || {}).href || '/Transaction/Index?TypeTran=78';
    const laUpload = () => /\/transaction\/upload/i.test(location.pathname);
    await ghi(nhatKy());

    // (3) đã bấm Upload: đọc trạng thái
    if (v.b === 3) {
      if (laUpload()) {      // trang Upload nạp lại sau khi gửi: có báo lỗi thì dừng, không thì xem danh sách
        await cho(1500); const t = loiTrang().filter(x => !(v.tinh || []).includes(x) && RE_LOI.test(khongDau(x))).join(' / ');
        if (t) return ket(false, 'EasyInvoice báo: ' + t.slice(0, 300));
      }
      for (let i = 0; i < 8 && !bangDs(); i++) await cho(500);
      if (!bangDs()) {
        if (!v.veDs && await luu({ veDs: 1 })) return di(urlDs(), 'mở danh sách upload để xem kết quả');
        return ket(false, 'đã bấm Upload dữ liệu nhưng không mở được danh sách để xem kết quả — xem mục Upload hóa đơn 78 trước khi import lại.');
      }
      let d = null;
      for (let i = 0; i < 8 && !(d = dongDs().find(x => boDuoi(x.ten).startsWith(boDuoi(v.gui)))); i++) await cho(500);
      if (d && laLoi(d.tt)) return ket(false, 'EasyInvoice báo «' + d.tt + '» — bấm biểu tượng ở cột File lỗi của dòng ' + d.ten + ' để xem lý do.');
      if (d && laXong(d.tt)) return ket(true, 'EasyInvoice đã nhận file (' + d.tt + '). Xem lại hoá đơn trong Danh sách hóa đơn rồi ký số.');
      const lan = (v.xem || 0) + 1;
      if (lan > (d ? 36 : 6)) return ket(false, d ? 'đã upload, trạng thái vẫn là «' + d.tt + '» — xem lại mục Upload hóa đơn 78 sau ít phút (đừng import lại).' : 'đã bấm Upload nhưng không thấy file trong danh sách — kiểm tra mục Upload hóa đơn 78 trước khi import lại.');
      await luu({ xem: lan });
      await buoc('đã upload, đang chờ EasyInvoice xử lý' + (d ? ' («' + d.tt + '»)' : '') + '…');
      await cho(5000);
      location.assign(v.ds || location.href.split('#')[0]);
      return;
    }

    // (1) danh sách: kiểm tra file đã upload chưa -> Tạo mới
    if (!laUpload() && !bangDs() && /\/transaction/i.test(location.pathname)) for (let i = 0; i < 8 && !bangDs(); i++) await cho(500);
    if (!laUpload() && bangDs()) {
      await buoc('đang kiểm tra danh sách đã upload…');
      for (let i = 0; i < 5 && !dongDs().length; i++) await cho(500);
      const goc = boDuoi(v.ten), cu = dongDs().filter(x => boDuoi(x.ten).startsWith(goc)), co = cu.find(x => !laLoi(x.tt));
      if (co) return ket(false, 'file này ĐÃ upload trước đó (' + co.ten + ' — «' + co.tt + '») nên không upload lại để khỏi trùng hoá đơn. Muốn upload lại: xoá dòng đó trên EasyInvoice rồi import lại.');
      const gui = cu.length ? v.ten.replace(/(\.xlsx?)$/i, '_L' + (cu.length + 1) + '$1') : v.ten;      // lần trước lỗi: đổi tên để đọc đúng dòng của lần này
      await luu({ b: 2, gui, ds: location.href.split('#')[0] });
      const nut = [...document.querySelectorAll('a, button, input[type=button]')].find(e => hien(e) && khongDau(chuNut(e)) === 'tao moi');
      if (nut) {
        await buoc('bấm Tạo mới');
        if (nut.tagName === 'A' && nut.origin === location.origin && !/^(#|javascript:)/i.test(nut.getAttribute('href') || '#')) { location.assign(nut.href); return; }
        nut.click(); for (let i = 0; i < 16 && !oTep(); i++) await cho(500);
        if (!oTep()) return di(DUONG_UPLOAD, 'mở trang Upload dữ liệu');
      } else return di(DUONG_UPLOAD, 'mở trang Upload dữ liệu');
    } else if (!laUpload()) {
      // (0) trang chủ / trang khác: Quản lý hoá đơn > Upload hóa đơn 78
      for (let i = 0; i < 10 && !DS_78(); i++) await cho(500);
      const a = DS_78(), lan = (v.mo || 0) + 1;
      if (lan > 3) return buoc('chưa vào được mục Upload hóa đơn 78 — bạn mở Quản lý hóa đơn > Upload hóa đơn 78, tiện ích làm tiếp.', true);
      await luu({ mo: lan });
      if (lan < 3 && a) return di(a.href, 'mở Quản lý hóa đơn > Upload hóa đơn 78');
      return di(DUONG_UPLOAD, 'mở trang Upload dữ liệu');
    } else if (v.b !== 2) {
      // vào thẳng trang Upload: ghé danh sách trước để chắc chắn file chưa upload
      const a = DS_78() || [...document.querySelectorAll('a[href]')].find(a => a.origin === location.origin && khongDau(a.textContent) === 'danh sach giao dich');
      if (a && !v.ghe && await luu({ ghe: 1 })) return di(a.href, 'xem danh sách đã upload trước');
      await luu({ b: 2, gui: v.ten });
    }

    // (2) trang Upload dữ liệu
    let f = null;
    for (let i = 0; i < 30 && !(f = oTep()); i++) await cho(500);
    if (!f) return ket(false, 'không thấy ô Chọn file trên trang Upload dữ liệu.');
    let kh = null, khac = [], nhac = 0;
    for (let i = 0; ; i++) {
      ({ kh, khac } = cacO(f));
      let can = '';
      if (kh && !daChon(kh)) { const r = chonKyHieu(kh, v); if (r && r !== 'cho') return ket(false, r); if (r) can = 'Ký hiệu mẫu số hoá đơn'; }
      else if (!kh) can = 'Ký hiệu mẫu số hoá đơn';
      for (const s of khac) if (!daChon(s)) {
        const ds = [...s.options].filter(giaTriThat), o = ds.find(o => /unicode/i.test(o.text)) || (ds.length === 1 ? ds[0] : null);
        if (o) chonO(s, o); else if (ds.length && hien(s.closest('.form-group, .row, tr') || s)) can = can || 'Bảng mã';
      }
      if (!can) break;
      if (i >= 6 && i - nhac >= 30 || i === 6) { nhac = i; await buoc('bạn chọn ' + can + ' trên trang, tiện ích sẽ làm tiếp.', true); if (i === 6) await ghi(nhatKy()); }      // vài giây đầu: trang còn đang nạp danh sách
      if (i > 600) return ket(false, 'chưa chọn ' + can + ' — import lại sau.');
      await cho(1000);
    }
    await cho(700);
    const kyDung = gon(kh.selectedOptions[0].text);
    if (v.nam && kyHieu(kh.selectedOptions[0]) && kyHieu(kh.selectedOptions[0]).replace(/^\d/, '').slice(1, 3) !== String(v.nam)) return ket(false, 'ký hiệu ' + kyDung + ' không cùng năm với ngày hoá đơn trong file (20' + v.nam + ').');
    await buoc('chọn ký hiệu ' + kyDung + ' và file ' + v.gui);
    try {
      const nhi = Uint8Array.from(atob(v.b64), c => c.charCodeAt(0)), dt = new DataTransfer();
      dt.items.add(new File([nhi], v.gui, { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
      f = oTep(); f.files = dt.files;
      for (const s of ['input', 'change']) f.dispatchEvent(new Event(s, { bubbles: true }));
    } catch (e) { return ket(false, 'không tự chọn được file (' + String(e.message || e).slice(0, 80) + ').'); }
    await cho(1500);
    ({ kh, khac } = cacO(oTep() || f));
    const nut = nutUpload();
    if (!nut) return ket(false, 'đã chọn ký hiệu và file nhưng không thấy nút Upload dữ liệu — bạn bấm tay.');
    if (!kh || !daChon(kh)) return ket(false, 'trang bỏ mất ký hiệu vừa chọn — bạn chọn lại rồi bấm Upload dữ liệu.');
    await ghi(nhatKy());
    const truoc = new Set(loiTrang());      // chữ có sẵn trên trang (hướng dẫn, nhắc nhập): không coi là lỗi
    if (!await luu({ b: 3, tinh: [...truoc] })) return ket(false, 'chưa bấm được Upload dữ liệu — import lại trong phần mềm.');      // ghi "đã bấm" TRƯỚC khi bấm: trang nạp lại cũng không upload lần hai
    await buoc('bấm Upload dữ liệu (' + kyDung + ')…');
    nut.click();
    // trang tự chuyển thì đoạn này dừng theo trang; đứng yên thì xem trang báo gì
    for (let i = 0; i < 40; i++) {
      await cho(3000);
      const t = loiTrang().filter(x => !truoc.has(x)).join(' / ').slice(0, 300);
      if (i >= 1 && t && RE_LOI.test(khongDau(t))) return ket(false, 'EasyInvoice báo: ' + t);
      if (t && i % 5 === 1) await buoc('trang đang báo: ' + t, true);
      if (bangDs()) break;
    }
    return di(urlDs(), 'mở danh sách upload để xem kết quả');
  })();
})();
