// BẢN của phần nền — PHẢI bằng "version" trong manifest.json (có test kiểm). Chrome mở lại sau khi file tiện ích được cập nhật thì hiển thị bản mới nhưng VẪN chạy phần nền CŨ đã nhớ sẵn
// (đã tái hiện trên Chromium) -> phần nền tự thấy lệch bản thì tự nạp lại tiện ích, mỗi bản đúng 1 lần để không lặp mãi.
const BAN='3.5';
(async()=>{try{const v=chrome.runtime.getManifest().version;if(v===BAN||(await chrome.storage.local.get('nap_lai')).nap_lai===v)return;await chrome.storage.local.set({nap_lai:v});chrome.runtime.reload()}catch(e){}})();
// Phần nền của tiện ích: (1) đổi mã dùng 1 lần lấy tài khoản sàn của công ty từ phần mềm kế toán trên máy (127.0.0.1);
// (2) xoá cookie đăng nhập của sàn để đăng xuất tài khoản đang mở; (3) giữ tài khoản tạm + việc đang chờ (bộ nhớ phiên, theo TỪNG SÀN — trang đăng nhập có thể mở ở thẻ mới).
const MIEN={'banhang.shopee.vn':'shopee.vn','accounts.shopee.vn':'shopee.vn','seller-vn.tiktok.com':'tiktok.com','sellercenter.lazada.vn':'lazada.vn'};
const GAN=new Map();      // thẻ đang gắn debugger -> hẹn giờ gỡ
// Gắn debugger vào thẻ + GIẢ LẬP TRANG ĐANG MỞ. Đo thật: thẻ/cửa sổ Chrome bị che (phần mềm kế toán nằm trên) thì đồng hồ trang chậm 10 lần và cú bấm chuột
// TREO vô thời hạn; bật giả lập này thì chạy bình thường dù bị che, không cần cướp màn hình của người dùng. Trả true nếu vừa gắn mới (trang dịch xuống vì thanh vàng).
const hanCho=(p,ms,ten)=>Promise.race([p,new Promise((_,x)=>setTimeout(()=>x(new Error((ten||'lệnh')+' quá '+ms/1000+' giây')),ms))]);
const ganThe=async(id,giu)=>{const t={tabId:id};let moi=false;
  if(!GAN.has(id)){try{await hanCho(chrome.debugger.attach(t,'1.3'),5000,'gắn');moi=true}
    catch(e){try{await hanCho(chrome.debugger.sendCommand(t,'Emulation.setFocusEmulationEnabled',{enabled:true}),3000)}catch(_){throw e}}      // phần nền vừa khởi động lại nên QUÊN là đã gắn: Chrome báo 'đã gắn' nhưng lệnh vẫn chạy được -> dùng tiếp
    GAN.set(id,0)}
  clearTimeout(GAN.get(id));GAN.set(id,setTimeout(async()=>{GAN.delete(id);try{await chrome.debugger.detach(t)}catch(e){}},giu||60000));
  try{await hanCho(chrome.debugger.sendCommand(t,'Emulation.setFocusEmulationEnabled',{enabled:true}),3000)}catch(e){}
  return moi};
// sửa việc import đang nhớ: XẾP HÀNG từng lần đọc-sửa-ghi, hai lần cùng lúc sẽ đè mất nhau (từng làm quên số lần đã gửi mật khẩu)
let HANG=Promise.resolve();const suaJob=f=>{const p=HANG.then(async()=>{const o=(await chrome.storage.session.get('ih_job')).ih_job;if(!o)return null;const k=f(o);await chrome.storage.session.set({ih_job:o});return k===undefined?null:k});HANG=p.catch(()=>{});return p};
chrome.debugger.onDetach.addListener((src)=>{if(src.tabId)GAN.delete(src.tabId)});
chrome.runtime.onMessage.addListener((m,s,tl)=>{(async()=>{
  let h='';try{h=new URL(s.url||(s.tab&&s.tab.url)||'').host}catch(e){}
  const site=MIEN[h]||h,k='tk_'+site,kc='cho_'+site,kl='lenh_'+site;
  try{
    if(m.loai==='ih-ban'){tl({ban:BAN});return}
    if(m.loai==='giu-lenh'){await chrome.storage.session.set({[kl]:{c:String(m.c||''),han:Date.now()+600000,chay:false}});tl({});return}
    if(m.loai==='lay-lenh'){const o=(await chrome.storage.session.get(kl))[kl];tl(o&&o.han>Date.now()?{c:o.c,chay:o.chay}:{});return}
    if(m.loai==='da-chay'){const o=(await chrome.storage.session.get(kl))[kl];if(o){o.chay=true;await chrome.storage.session.set({[kl]:o})}tl({});return}
    if(m.loai==='bo-lenh'){await chrome.storage.session.remove(kl);tl({});return}
    if(m.loai==='lay-tk'){
      const cu=(await chrome.storage.session.get(k))[k];      // mã chỉ đổi được 1 lần: trang thứ hai (sau khi sàn chuyển trang) dùng lại tài khoản đã đổi
      if(cu&&cu.kt===m.kt&&cu.han>Date.now()){tl({user:cu.user,ten_shop:cu.ten_shop||''});return}
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/san-tmdt/tk-mot-lan?t='+encodeURIComponent(m.kt));
      if(!r.ok){tl({loi:'Không lấy được tài khoản từ phần mềm kế toán ('+r.status+') — mã đã dùng/hết hạn, hãy bấm Mở trang lại.'});return}
      const t=await r.json();await chrome.storage.session.set({[k]:{user:t.user,pass:t.pass,ten_shop:t.ten_shop||'',kt:m.kt,han:Date.now()+600000,lan:0}});
      tl({user:t.user,ten_shop:t.ten_shop||''});return}
    if(m.loai==='dang-xuat'){
      const d=MIEN[m.host];if(!d){tl({n:0});return}
      const cs=await chrome.cookies.getAll({domain:d});let n=0;
      for(const c of cs){try{await chrome.cookies.remove({url:'https://'+c.domain.replace(/^\./,'')+c.path,name:c.name,storeId:c.storeId});n++}catch(e){}}
      tl({n});return}
    if(m.loai==='tk-cho-tab'){
      const o=(await chrome.storage.session.get(k))[k];
      if(!o||o.han<Date.now()||o.lan>=2){tl({});return}
      o.lan++;await chrome.storage.session.set({[k]:o});tl({user:o.user,pass:o.pass});return}
    if(m.loai==='co-tk'){const o=(await chrome.storage.session.get(k))[k];tl({co:!!(o&&o.han>Date.now()&&o.lan<2),chua_dung:!!(o&&o.han>Date.now()&&o.lan===0)});return}
    if(m.loai==='xoa-tk'){await chrome.storage.session.remove(k);tl({});return}
    if(m.loai==='click-that'){      // chuột THẬT (isTrusted) qua chrome.debugger; giữ kết nối ~20 giây để các lần bấm liên tiếp không chớp thanh 'đang gỡ lỗi'
      const t={tabId:s.tab.id};await ganThe(t.tabId);
      for(const ty of ['mouseMoved','mousePressed','mouseReleased'])await hanCho(chrome.debugger.sendCommand(t,'Input.dispatchMouseEvent',{type:ty,x:m.x,y:m.y,button:'left',buttons:ty==='mousePressed'?1:0,clickCount:ty==='mouseMoved'?0:1}),5000,'bấm chuột');
      await new Promise(r=>setTimeout(r,200));tl({ok:1});return}
    if(m.loai==='gan-debugger'){tl({ok:1,moi:await ganThe(s.tab.id,m.giu)});return}
    if(m.loai==='chu-that'){      // gõ chữ THẬT (isTrusted) vào ô đang chọn, thay chữ đang bôi đen
      const t={tabId:s.tab.id};await ganThe(t.tabId);
      if(m.phim){for(const c of String(m.chu||'')){await hanCho(chrome.debugger.sendCommand(t,'Input.dispatchKeyEvent',{type:'keyDown',key:c,text:c,unmodifiedText:c}),3000,'gõ phím');await hanCho(chrome.debugger.sendCommand(t,'Input.dispatchKeyEvent',{type:'keyUp',key:c}),3000,'gõ phím')}tl({ok:1});return}      // gõ TỪNG PHÍM: cho trang nghe keydown/keyup
      await hanCho(chrome.debugger.sendCommand(t,'Input.insertText',{text:String(m.chu||'')}),5000,'gõ chữ');tl({ok:1});return}
    if(m.loai==='phim-that'){      // phím THẬT (isTrusted) qua chrome.debugger — vd Esc để đóng hộp thông báo
      const t={tabId:s.tab.id};await ganThe(t.tabId);
      const k=m.key||'Escape',ma={Escape:27,Enter:13}[k]||0;
      for(const ty of [m.chu?'keyDown':'rawKeyDown','keyUp'])await hanCho(chrome.debugger.sendCommand(t,'Input.dispatchKeyEvent',Object.assign({type:ty,key:k,code:k,windowsVirtualKeyCode:ma,nativeVirtualKeyCode:ma},m.chu&&ty==='keyDown'?{text:m.chu}:{})),5000,'phím');      // chu:'\r' -> Enter gửi được form
      await new Promise(r=>setTimeout(r,200));tl({ok:1});return}
    if(m.loai==='cho-tai'){await chrome.storage.session.set({cho_tai:{san:m.san,tabId:s.tab&&s.tab.id,han:Date.now()+(+m.ms||180000)}});await chrome.storage.session.remove('kq_tai_'+m.san);tl({});return}
    if(m.loai==='kq-tai'){tl((await chrome.storage.session.get('kq_tai_'+m.san))['kq_tai_'+m.san]||{});return}
    if(m.loai==='luu-cong'){await chrome.storage.local.set({cong:+m.p||8686});tl({});return}
    if(m.loai==='file-moi'){      // hỏi phần mềm kế toán: đã có file MỚI tải xong trong Downloads chưa (luu=1: chép ra Desktop)
      const cong=(await chrome.storage.local.get('cong')).cong||8686;
      const r=await fetch('http://127.0.0.1:'+cong+'/api/san-tmdt/file-moi?san='+encodeURIComponent(m.san)+'&tu='+(+m.tu||0)+'&luu='+(m.luu?1:0)+'&khoang='+encodeURIComponent(m.khoang||''));
      tl(r.ok?await r.json():{loi:'Phần mềm kế toán trả lỗi '+r.status});return}
    if(m.loai==='ei-lay'){      // EasyInvoice: đổi mã 1 lần lấy tài khoản đã lưu; giữ ở bộ nhớ phiên 10 phút, riêng theo tên miền công ty
      if(!h.endsWith('.easyinvoice.com.vn')){tl({});return}
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/import-hd/dn-mot-lan?t='+encodeURIComponent(m.kt)+'&h='+encodeURIComponent(h));
      if(!r.ok){tl({loi:'mã hết hạn — bấm “Mở trang đăng nhập” trong phần mềm lại'});return}
      const t=await r.json();await chrome.storage.local.set({cong:+m.p||8686});
      if(t.dn)await chrome.storage.session.set({['ei_'+h]:{user:t.dn.user,pass:t.dn.pass,han:Date.now()+600000,bam:0,dung:0}});else await chrome.storage.session.remove('ei_'+h);
      if(t.file)await chrome.storage.session.set({['ei_f_'+h]:{ten:t.file.ten,b64:t.file.b64,ma:m.kt,p:+m.p||8686,han:Date.now()+1800000,mau:t.mau||'',nam:t.nam||'',tab:s.tab&&s.tab.id}});else await chrome.storage.session.remove('ei_f_'+h);
      tl({ok:1});return}
    if(m.loai==='ei-tk'){const o=(await chrome.storage.session.get('ei_'+h))['ei_'+h];tl(o&&o.han>Date.now()?{user:o.user,pass:o.pass,bam:!o.dung}:{});return}
    if(m.loai==='ei-bam'||m.loai==='ei-dung'){const o=(await chrome.storage.session.get('ei_'+h))['ei_'+h],f=(await chrome.storage.session.get('ei_f_'+h))['ei_f_'+h];      // tự bấm ĐĂNG NHẬP tới khi vào được (đếm số lần); người dùng nhập tay thì dừng
      if(o){if(m.loai==='ei-dung')o.dung=1;else o.bam=(o.bam||0)+1;await chrome.storage.session.set({['ei_'+h]:o})}tl({ok:!!o&&!o.dung&&o.han>Date.now(),lan:o?o.bam:0});
      if(o&&f)fetch('http://127.0.0.1:'+f.p+'/api/import-hd/bao',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ma:f.ma,buoc:true,msg:o.dung?'bạn đang đăng nhập tay':'đăng nhập EasyInvoice (lần '+o.bam+')'})}).catch(()=>{});return}
    if(m.loai==='ei-vao'){await chrome.storage.session.remove('ei_'+h);const o=(await chrome.storage.session.get('ei_f_'+h))['ei_f_'+h];      // đã vào được trang trong: bỏ tài khoản tạm; chỉ TAB được mở từ phần mềm mới nhận file (tab EasyInvoice khác đang mở không tự import thêm lần nữa)
      tl(o&&o.han>Date.now()&&(o.tab==null||(s.tab&&s.tab.id===o.tab))?o:{});return}
    if(m.loai==='ei-buoc'){const o=(await chrome.storage.session.get('ei_f_'+h))['ei_f_'+h],x=m.o||{};      // ghi bước import (b: 2 đã xem danh sách, 3 ĐÃ bấm Upload — chỉ được 1 lần)
      if(!o||(x.b===3&&o.b===3)){tl({ok:false});return}
      for(const k of ['b','gui','ds','mo','ghe','xem','veDs','tinh'])if(k in x)o[k]=x[k];await chrome.storage.session.set({['ei_f_'+h]:o});tl({ok:true});return}
    if(m.loai==='ei-xong'){await chrome.storage.session.remove('ei_f_'+h);tl({});return}
    if(m.loai==='nh-lay-tk'){      // đổi mã dùng 1 lần lấy tài khoản internet banking đã lưu trong thông tin công ty; giữ ở bộ nhớ phiên 10 phút, mỗi trang đăng nhập lấy tối đa 3 lần
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/ngan-hang/tk-mot-lan?t='+encodeURIComponent(m.kt));
      if(!r.ok){tl({loi:'mã hết hạn hoặc đã dùng — bấm “Mở ngân hàng” trong phần mềm lại'});return}
      const t=await r.json();await chrome.storage.session.set({nh_tk:{user:t.user,pass:t.pass,han:Date.now()+600000,lan:0}});tl({ok:1});return}
    if(m.loai==='nh-tk-cho'){const o=(await chrome.storage.session.get('nh_tk')).nh_tk;
      if(!o||o.han<Date.now()||o.lan>=3){tl({});return}
      o.lan++;await chrome.storage.session.set({nh_tk:o});tl({user:o.user,pass:o.pass});return}
    if(m.loai==='nh-xoa-tk'){await chrome.storage.session.remove('nh_tk');tl({});return}
    if(m.loai==='nh-ocr-captcha'){      // OCR captcha: debugger screenshot vùng captcha
      let b64=m.b64;
      if(!b64&&m.clip&&s.tab&&s.tab.id){
        try{
          await chrome.debugger.attach({tabId:s.tab.id},'1.3');
          const r=await chrome.debugger.sendCommand({tabId:s.tab.id},'Page.captureScreenshot',{
            format:'png',
            clip:{x:m.clip.x,y:m.clip.y,width:m.clip.w,height:m.clip.h,scale:1},
            fromSurface:true
          });
          b64='data:image/png;base64,'+r.data;
          await chrome.debugger.detach({tabId:s.tab.id});
        }catch(e){try{await chrome.debugger.detach({tabId:s.tab.id})}catch(e2){}}
      }
      if(!b64){tl({ok:false,ma:''});return}
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/ocr-captcha',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({b64})});
      tl(r.ok?await r.json():{ok:false,ma:''});return}
    if(m.loai==='tk-lay'){      // thống kê: đổi mã dùng 1 lần lấy tài khoản + số liệu phiếu của công ty; giữ ở bộ nhớ phiên (trang đăng nhập đổi địa chỉ)
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/thong-ke/mot-lan?t='+encodeURIComponent(m.kt));
      if(!r.ok){tl({loi:'mã hết hạn hoặc đã dùng — bấm “Mở trang Thống kê” trong phần mềm lại'});return}
      const t=await r.json();await chrome.storage.session.set({tk_thongke:Object.assign(t,{han:Date.now()+900000})});tl(t);return}
    if(m.loai==='tk-giu'){await chrome.storage.session.set({tk_thongke:Object.assign({},m.d,{han:Date.now()+900000})});tl({});return}
    if(m.loai==='tk-cho'){const o=(await chrome.storage.session.get('tk_thongke')).tk_thongke;tl(o&&o.han>Date.now()?o:{});return}
    if(m.loai==='tk-xoa'){await chrome.storage.session.remove('tk_thongke');tl({});return}
    if(m.loai==='nh-file-moi'){      // sao kê ngân hàng: hỏi phần mềm kế toán đã đọc được file sao kê mới tải về chưa
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/ngan-hang/file-moi?j='+encodeURIComponent(m.j||''));
      tl(r.ok?await r.json():{loi:['Phần mềm kế toán trả lỗi '+r.status]});return}
    if(m.loai==='ih-lay'){      // TỰ ĐỘNG IMPORT hoá đơn: đổi mã (trong địa chỉ trang) lấy file + loại nhập khẩu từ phần mềm kế toán, giữ cho tới khi xong
      const r=await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/import-hd/mot-lan?t='+encodeURIComponent(m.kt));
      if(!r.ok){tl({loi:'Không lấy được file từ phần mềm kế toán ('+r.status+') — mã hết hạn, hãy bấm Import lại trong phần mềm.'});return}
      const t=await r.json();await chrome.storage.session.set({ih_job:Object.assign(t,{ma:m.kt,p:+m.p||8686,han:Date.now()+1800000,lan:0})});tl({ok:true,ten:t.ten});return}
    if(m.loai==='ih-hoi'){      // không thấy mã trong địa chỉ (MISA tự chuyển trang làm mất #): hỏi phần mềm kế toán có việc import đang chờ không
      const p=(await chrome.storage.local.get('cong')).cong||8686;let r=null;
      try{const x=await fetch('http://127.0.0.1:'+p+'/api/import-hd/cho');if(x.ok)r=await x.json()}catch(e){}
      tl(r&&r.ma?{ma:r.ma,p}:{});return}
    if(m.loai==='ih-cho'){await HANG;const o=(await chrome.storage.session.get('ih_job')).ih_job;tl({job:o&&o.han>Date.now()?o:null});return}
    if(m.loai==='ih-lan'){tl({lan:(await suaJob(o=>o.lan=(o.lan||0)+1))||0});return}
    if(m.loai==='ih-dn'){      // đếm số lần đã tự điền đăng nhập (nhớ qua các lần tải trang): tránh thử sai mật khẩu nhiều lần làm khoá tài khoản
      const k='dn_'+(m.buoc||'b1');tl({lan:(await suaJob(o=>o[k]=(o[k]||0)+1))||0});return}
    if(m.loai==='ih-ghi'){      // nhớ qua các lần tải trang: nop = lúc bấm gửi mật khẩu, vao = đã vào được MISA sau khi gửi, vet = nhật trình ngắn các lần thử
      await suaJob(o=>{if('nop' in m)o.nop=m.nop;if('vao' in m)o.vao=m.vao;if(m.vet)o.vet=[...(o.vet||[]),String(m.vet).slice(0,160)].slice(-6)});tl({ok:1});return}
    if(m.loai==='ih-bam'){await suaJob(o=>{o.daBam=Date.now()});tl({});return}
    if(m.loai==='ih-xoa'){await HANG;await chrome.storage.session.remove('ih_job');tl({});const id=s.tab&&s.tab.id;if(GAN.has(id)){clearTimeout(GAN.get(id));GAN.delete(id);try{await chrome.debugger.detach({tabId:id})}catch(e){}}return}
    if(m.loai==='ih-nk'){try{await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/import-hd/nhat-ky',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ma:m.ma,dong:m.dong})})}catch(e){}tl({});return}
    if(m.loai==='ih-bao'){try{await fetch('http://127.0.0.1:'+(+m.p||8686)+'/api/import-hd/bao',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ma:m.ma,ok:!!m.ok,msg:m.msg||'',buoc:!!m.buoc})})}catch(e){}tl({});return}
    if(m.loai==='luu-cho'){await chrome.storage.session.set({[kc]:m.cho});tl({});return}
    if(m.loai==='lay-cho'){const o=(await chrome.storage.session.get(kc))[kc];tl({cho:o&&o.han>Date.now()?o:null});return}
    if(m.loai==='xoa-cho'){await chrome.storage.session.remove(kc);tl({});return}
    tl({})
  }catch(e){tl({loi:String(e&&e.message||e)})}})();return true});

// Tải file đơn hàng KHÔNG qua hộp "Save As" của Chrome (người dùng bật "Hỏi vị trí lưu từng tệp"): khi tiện ích vừa bấm Tải về trên trang sàn (cờ cho_tai),
// Chrome hỏi tên file -> tiện ích tự lấy nội dung file (theo địa chỉ tải; blob: thì nhờ trang lấy), gửi phần mềm kế toán lưu thẳng ra DESKTOP rồi huỷ lượt tải của Chrome.
// Không lấy được thì để Chrome tải như bình thường (hộp Save As vẫn hiện) và ghi lý do.
const b64Cua=async b=>{const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));return 'data:;base64,'+btoa(s)};
chrome.downloads.onDeterminingFilename.addListener((it,suggest)=>{(async()=>{let xong=false,o=null;
  try{o=(await chrome.storage.session.get('cho_tai')).cho_tai;
    let ten=String(it.filename||'').split(/[\\/]/).pop();
    const duoi=/\.(xlsx|xls|csv)$/i.test(ten),mime=String(it.mime||'');
    if(o&&o.han>Date.now()&&(duoi||/sheet|excel|csv|octet-stream|zip/i.test(mime))){
      if(!duoi)ten=(ten&&!/^download$/i.test(ten)?ten.replace(/\.[^.]*$/,''):o.san+'_DonHang')+(/csv/i.test(mime)?'.csv':'.xlsx');      // blob không mang tên file -> đặt tên theo sàn
      await chrome.storage.session.remove('cho_tai');
      const u=it.finalUrl||it.url||'';let b64=null,ly='';
      try{
        if(/^data:/.test(u))b64=u;
        else if(/^blob:/.test(u)){const r=o.tabId?await chrome.tabs.sendMessage(o.tabId,{loai:'lay-blob',url:u}):null;b64=r&&r.b64;if(!b64)ly='trang không trả nội dung blob'+(r&&r.loi?' ('+r.loi+')':'')}
        else{const r=await fetch(u,{credentials:'include'});if(!r.ok)ly='HTTP '+r.status;else{const b=await r.blob();if(b.size>0)b64=await b64Cua(b);else ly='file rỗng'}}
      }catch(e){ly=String(e&&e.message||e)}
      let kq={ten,host:(()=>{try{return new URL(u).host}catch(e){return u.slice(0,30)}})()};
      if(b64){const cong=(await chrome.storage.local.get('cong')).cong||8686;
        try{const r=await fetch('http://127.0.0.1:'+cong+'/api/san-tmdt/luu-file',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({san:o.san,ten,b64})});
          if(r.ok){Object.assign(kq,await r.json());xong=true}else ly='phần mềm kế toán trả lỗi '+r.status}catch(e){ly='không kết nối được phần mềm kế toán ('+String(e&&e.message||e)+')'}}
      if(xong){try{await chrome.downloads.cancel(it.id)}catch(e){}try{await chrome.downloads.erase({id:it.id})}catch(e){}}
      else kq.loi=ly||'không lấy được nội dung file';
      await chrome.storage.session.set({['kq_tai_'+o.san]:Object.assign(kq,{luc:Date.now()})})}
  }catch(e){}
  try{suggest()}catch(e){}})();return true});
