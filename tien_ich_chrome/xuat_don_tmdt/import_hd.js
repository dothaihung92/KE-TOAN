// TỰ ĐỘNG IMPORT file hoá đơn vào MISA meInvoice (trang Hóa đơn > Nhập khẩu). Phần mềm kế toán mở trang kèm #ketoan-import=<loại>&kt=<mã>&p=<cổng>.
// Quy trình: (đăng nhập nếu cần — tiện ích chờ) -> trang nhập khẩu -> chọn mẫu hoá đơn -> chọn tệp dữ liệu -> Tiếp theo -> Tiếp theo -> Nhập khẩu -> báo kết quả về phần mềm.
(async()=>{
 const sl=ms=>new Promise(r=>setTimeout(r,ms));
 const gui=m=>new Promise(r=>{const h=setTimeout(()=>r({loi_nen:1}),10000);try{chrome.runtime.sendMessage(m,x=>{void chrome.runtime.lastError;clearTimeout(h);r(x||{})})}catch(e){clearTimeout(h);r({loi_nen:1})}});
 // 1) mã trong địa chỉ -> đổi lấy file NGAY (trang đăng nhập có thể xoá phần #)
 let hs=location.hash||'';try{if(!/ketoan-import=/.test(hs)){const k=sessionStorage.getItem('ketoanXuat')||'';if(/ketoan-import=/.test(k)){hs=k;sessionStorage.removeItem('ketoanXuat')}}}catch(e){}
 const mm=/ketoan-import=(\w+)&kt=([\w-]+)(?:&p=(\d+))?/.exec(hs);
 let mm2=mm;if(!mm2&&!(await gui({loai:'ih-cho'})).job){const h=await gui({loai:'ih-hoi'});if(h.ma)mm2=[0,'',h.ma,String(h.p)]}      // dự phòng: hỏi phần mềm kế toán có việc đang chờ không
 let loiLay='';
 // phần nền có cùng bản với phần này không? Khác bản thì đếm lượt, nhật ký, gõ phím… đều không chạy mà không báo gì -> dừng ngay và nói rõ cách sửa
 if(mm2||(await gui({loai:'ih-cho'})).job){const b=chrome.runtime.getManifest().version;let r=await gui({loai:'ih-ban'});if(r.ban!==b){await sl(1500);r=await gui({loai:'ih-ban'})}
   if(r.ban!==b){loiLay='Chrome ở hồ sơ này còn chạy PHẦN NỀN CŨ của tiện ích ('+(r.ban||'trước 2.7')+', cần '+b+'). Mở chrome://extensions, bấm nút ⟳ (tải lại) ở tiện ích "Kế toán", rồi bấm Import lại trong phần mềm.';if(mm2)await gui({loai:'ih-bao',ma:mm2[2],p:mm2[3],ok:false,msg:loiLay})}}
 if(mm2&&!loiLay){if(mm)try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
   const r=await gui({loai:'ih-lay',kt:mm2[2],p:mm2[3]});if(r.loi)loiLay=r.loi;else if(r.loi_nen)loiLay='Phần nền của tiện ích không trả lời — vào chrome://extensions bấm tải lại tiện ích rồi bấm Import lại.'}
 if(!mm2&&!loiLay&&!(await gui({loai:'ih-cho'})).job)return;
 if(document.readyState==='loading')await new Promise(r=>document.addEventListener('DOMContentLoaded',r,{once:true}));
 if(window.__ketoanIh)return;window.__ketoanIh=1;
 // NHẬT KÝ từng bước gửi về phần mềm (nút 📋 Copy nhật ký import) để biết chính xác kẹt ở đâu, không phải đoán
 const NK=[];let nkCuoi='',nkHen=0;const ghiNK=t=>{t=String(t).replace(/đã chờ \d+ giây/,'đã chờ …');if(t===nkCuoi)return;nkCuoi=t;NK.push(new Date().toLocaleTimeString('vi-VN')+' '+location.pathname.slice(-24)+(document.hidden?' [BỊ CHE]':'')+' | '+t);if(!nkHen)nkHen=setTimeout(dayNK,1500)};
 const dayNK=async()=>{nkHen=0;if(!NK.length||!window.__ihMa)return;const d=NK.splice(0);await gui({loai:'ih-nk',ma:window.__ihMa,p:window.__ihP,dong:d})};
 const MANG=new Map();      // số thứ tự lệnh -> {t0 gửi lúc, m, u, s mã trả về, tt tóm tắt}
 document.addEventListener('ketoan-ih-mang',e=>{let d;try{d=JSON.parse(e.detail)}catch(_){return}if(!/meinvoice|misa|127\.0\.0\.1/i.test(d.u)||/(^|[/._-])logs?([/._-]|$)|logging|track|notif|signalr|hub|ping|heartbeat|analytic|socket/i.test(d.u))return;
   const nhap=/import|nhap-?khau/i.test(d.u);
   if(d.k==='gui'){MANG.set(d.id,{t0:Date.now(),m:d.m,u:d.u,nhap});if(MANG.size>400)MANG.delete(MANG.keys().next().value)}else{const x=MANG.get(d.id);if(x){x.s=d.s;x.tt=d.t||'';x.t1=Date.now()}}
   if(nhap||d.m!=='GET')ghiNK('  ↳ trang '+(d.k==='gui'?'gửi':'nhận trả lời')+' #'+d.id+' '+d.m+' '+d.u+(d.k==='gui'?'':' -> '+d.s+(d.t?' ('+d.t+')':'')))});
 const mangDangCho=()=>[...MANG.values()].filter(x=>x.s===undefined&&Date.now()-x.t0<90000).length;
 const doiMangYen=async(toiDa,chu)=>{      // chờ trang tải xong: không còn lệnh nào đang chạy trong 1,5 giây liền
   const t=Date.now();let yen=Date.now();while(Date.now()-t<toiDa){if(mangDangCho()){yen=Date.now();if(Date.now()-t>3000)bao(chu+' — đã chờ '+Math.round((Date.now()-t)/1000)+' giây…')}else if(Date.now()-yen>=1500)return true;await sl(250)}return false};
 addEventListener('click',e=>{const n=e.target&&e.target.closest&&(e.target.closest('button,[role=button],a')||e.target);if(n)ghiNK('  ↳ trang NHẬN bấm '+(e.isTrusted?'thật':'giả lập')+': <'+n.tagName.toLowerCase()+'> '+(n.matches('button,[role=button],a,input[type=submit],input[type=button]')?String(n.innerText||n.value||'').trim().slice(0,30):''))},true);
 const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const bao=(chu,mau)=>{let b=document.getElementById('ketoan-ih');if(!b){b=document.createElement('div');b.id='ketoan-ih';b.style.cssText='pointer-events:none;position:fixed;left:50%;transform:translateX(-50%);top:12px;z-index:2147483647;max-width:560px;font-size:14px;font-weight:700;padding:8px 12px;border-radius:8px;font:13px/1.4 Arial,sans-serif;color:#fff;box-shadow:0 2px 8px rgba(0,0,0,.35);white-space:pre-wrap';(document.body||document.documentElement).appendChild(b)}window.__ihTxt=[chu,mau];b.style.background=mau||'#1565c0';b.textContent='Kế toán — Import MISA: '+chu+'  ·  v'+chrome.runtime.getManifest().version;ghiNK(chu);if(window.__ihMa)gui({loai:'ih-bao',ma:window.__ihMa,ok:false,msg:chu,buoc:true,p:window.__ihP})};      // mỗi bước báo về phần mềm để màn Import hiện tiến trình
 const vanBan=()=>{const t=document.body?(document.body.innerText||''):'';const b=document.getElementById('ketoan-ih');return b?t.split(b.innerText||'\u0000').join(''):t};      // chữ trên trang KHÔNG tính thanh báo của tiện ích (thanh báo có thể chứa chữ "Tiếp tục nhập khẩu")
 setInterval(()=>{if(window.__ihTxt&&!document.getElementById('ketoan-ih'))bao(window.__ihTxt[0],window.__ihTxt[1])},1500);      // MISA vẽ lại trang có thể xoá thanh báo -> dựng lại
 const khung=e=>{let b=e.getBoundingClientRect();if(!(b.width>0)){try{const g=document.createRange();g.selectNodeContents(e);b=g.getBoundingClientRect()}catch(_){}}return b};      // phần tử display:contents: lấy khung của chính dòng chữ
 const kich=e=>{if(!e||!e.getBoundingClientRect)return;e.scrollIntoView&&e.scrollIntoView({block:'center'});const r=khung(e),o={bubbles:true,cancelable:true,view:window,clientX:r.left+r.width/2,clientY:r.top+r.height/2,button:0};
   for(const t of ['pointerdown','mousedown','pointerup','mouseup','click']){try{e.dispatchEvent(new (t.startsWith('pointer')&&window.PointerEvent?PointerEvent:MouseEvent)(t,o))}catch(_){}}};
 const chu=e=>(e.innerText||e.value||'').normalize('NFC').trim().replace(/^[^\p{L}\p{N}]+/u,'').replace(/\s+/g,' ').trim();      // NFC + gộp khoảng trắng: chữ có dấu của MISA có thể ở dạng tổ hợp khác
 const BTN='button,[role=button],a,[class*=btn],[class*=button]';
 const bat=e=>{for(let p=e,k=0;p&&k<5;p=p.parentElement,k++){if(p.disabled||p.getAttribute&&p.getAttribute('disabled')!==null||/disabled/i.test((p.getAttribute&&p.getAttribute('class'))||''))return false;if(p.matches&&p.matches(BTN))break}return getComputedStyle(e).pointerEvents!=='none'};
 const timNut=(re,chiBat)=>{const ds=[...document.querySelectorAll('button,[role=button],a,div,span')].filter(e=>vis(e)&&e.children.length<=3&&re.test(chu(e))&&!e.closest('nav,aside,[class*=sidebar],[class*=menu-left]'));
   const diem=e=>(e.closest(BTN)?0:1);const e=ds.sort((a,b)=>diem(a)-diem(b)||chu(a).length-chu(b).length).filter(x=>!chiBat||bat(x))[0];return e&&(e.closest(BTN)||e)};
 const doi=async(f,ms,buoc)=>{const t0=Date.now();let v;while(Date.now()-t0<ms){v=f();if(v)return v;if(window.__ihDung)return null;await sl(400)}return null};
 const sao=t=>{try{const x=document.createElement('textarea');x.value=t;x.style.cssText='position:fixed;left:-9999px';document.body.appendChild(x);x.select();document.execCommand('copy');x.remove();return true}catch(e){return false}};
 const nutHien=()=>[...document.querySelectorAll('button,[role=button],input,select,[class*=combo],[class*=select]')].filter(vis).slice(0,60).map(e=>e.tagName.toLowerCase()+'.'+((e.getAttribute('class')||'').split(/\s+/).slice(0,2).join('.'))+'['+chu(e).slice(0,40)+']'+(bat(e)?'':'(khoá)')).join('\n');
 let job=(await gui({loai:'ih-cho'})).job;
 const ketThuc=async(ok,msg,mau)=>{bao(msg,mau||(ok?'#2e7d32':'#b00020'));clearTimeout(nkHen);await dayNK();if(job)await gui({loai:'ih-bao',ma:job.ma,ok,msg,p:job.p});window.__ihXong=1;await gui({loai:'ih-xoa'})};
 if(job){window.__ihMa=job.ma;window.__ihP=job.p;bao('đã nhận việc import file '+job.ten+' (tiện ích '+chrome.runtime.getManifest().version+')')}
 if(loiLay||!job){bao(loiLay||'Không có việc import đang chờ — bấm Import trong phần mềm kế toán.','#b00020');return}
 const ganDbg=()=>gui({loai:'gan-debugger',giu:600000});      // gắn + giả lập trang đang mở (xem nen.js); không gắn được thì trả {loi…} và quay về bấm giả lập
 {const bc=document.hidden,g=await ganDbg();ghiNK('gắn điều khiển: '+(g.ok?'được':'KHÔNG được ('+(g.loi||g.loi_nen||'?')+')')+(bc?' — trang đang bị che, đã bật giả lập đang mở':''));if(g.moi)await sl(1000)}      // gắn SỚM và giữ suốt lượt: Chrome bị che vẫn chạy đúng tốc độ, bấm không treo, trang không nhảy lên xuống
 const giuGan=setInterval(()=>{if(window.__ihXong)clearInterval(giuGan);else ganDbg()},45000);
 // giám sát kết quả nhập khẩu: dùng cho cả lần bấm Nhập khẩu vừa rồi lẫn khi trang bị MISA tải lại/chuyển đi giữa chừng
 const giamSat=async()=>{
 let kq='',gioi=Date.now(),thayTT=false,luTT=Date.now();
 const dangNhap=()=>/Đang thực hiện nhập khẩu/i.test(vanBan().normalize('NFC'));
 const vungKq=()=>{const d=[...document.querySelectorAll('[role=dialog],.modal,[class*=dialog],[class*=popup],[class*=modal],[class*=toast],[class*=notif]')].filter(vis).map(e=>(e.innerText||'')).join('\n');return (d.trim()?d:vanBan()).normalize('NFC')};
 while(Date.now()-gioi<40*60000&&!window.__ihDung){
   await sl(2000);
   if(dangNhap()){thayTT=true;luTT=Date.now();bao('MISA đang nhập khẩu hoá đơn (dữ liệu nhiều có thể mất vài phút) — đã chờ '+Math.round((Date.now()-gioi)/1000)+' giây…');continue}
   const xn=!thayTT&&[...document.querySelectorAll('[role=dialog],.modal,[class*=dialog],[class*=popup],[class*=modal]')].filter(vis).map(d=>timNut.call(null,/^(Đồng ý|Đồng ý nhập khẩu|Có|Xác nhận|Tiếp tục)$/,true)).filter(Boolean)[0];
   if(xn){kich(xn);bao('xác nhận nhập khẩu…');await sl(1500);continue}
   const m=vungKq().match(/[^\n]*(nhập khẩu thành công|thành công|không hợp lệ|thất bại|không thành công|lỗi)[^\n]*/i);
   if(m&&(thayTT||Date.now()-gioi>8000)){kq=m[0].trim();break}
   if(!thayTT&&Date.now()-gioi>150000&&location.pathname.startsWith(new URL(job.target).pathname)){const gn=[...MANG.values()].filter(x=>x.nhap&&x.m!=='GET').pop();await ketThuc(false,'Đã gửi lệnh Nhập khẩu nhưng sau 2,5 phút MISA không hiện kết quả'+(gn?' (máy chủ MISA trả '+(gn.s===undefined?'chưa trả lời':gn.s)+(gn.tt?': '+gn.tt:'')+')':'')+'. HÃY XEM danh sách hoá đơn trong MISA trước khi import lại, để không nhập trùng.');return}
   if(thayTT&&Date.now()-luTT>25000)break}      // hộp tiến trình đã tắt >25 giây mà không thấy thông báo -> dừng chờ
 const ton=vungKq().split('\n').filter(l=>/(hợp lệ|thành công|thất bại|lỗi|không)/i.test(l)).slice(0,6).join(' | ').slice(0,500);
 const thanhCong=/thành công/i.test(kq)&&!/không hợp lệ|thất bại|không thành công/i.test(kq);
 await ketThuc(thanhCong,thanhCong?('Đã nhập khẩu xong: '+kq):('Đã bấm Nhập khẩu — kết quả: '+(kq||ton||'MISA không hiện thông báo kết quả, hãy xem trang MISA')),thanhCong?'#2e7d32':'#b26a00');
 };
 const dich=new URL(job.target).pathname;
 // điểm bấm được trên phần tử: nằm TRONG màn hình và không bị bong bóng chat / thanh nổi che (MISA có nút chat nổi ngay trên "Tiếp theo")
 const cua=(e,t)=>!!t&&(t===e||e.contains(t)||!!(t.closest&&t.closest(BTN)&&t.closest(BTN)===e.closest(BTN)));
 const diemBam=e=>{const b=khung(e);for(const fy of [.5,.3,.7,.12,.88])for(const fx of [.5,.3,.7,.12,.88]){const x=b.left+b.width*fx,y=b.top+b.height*fy;if(x<1||y<1||x>innerWidth-2||y>innerHeight-2)continue;if(cua(e,document.elementFromPoint(x,y)))return [x,y]}return null};
 const cheBoi=e=>{const b=khung(e),x=Math.min(Math.max(b.left+b.width/2,2),innerWidth-3),y=Math.min(Math.max(b.top+b.height/2,2),innerHeight-3),t=document.elementFromPoint(x,y);return cua(e,t)?null:t};
 const manLon=t=>{for(let p=t;p&&p!==document.body&&p!==document.documentElement;p=p.parentElement){const c=getComputedStyle(p);if(c.position==='fixed'||c.position==='absolute'){const b=p.getBoundingClientRect();if(b.width*b.height>innerWidth*innerHeight*.4)return true}}return false};      // lớp phủ cả màn hình = MISA đang xử lý hoặc đang hiện hộp thoại
 const biPhu=e=>{if(diemBam(e))return false;const t=cheBoi(e);return !!t&&manLon(t)};
 const thatBam=async(e,conDung)=>{      // conDung: kiểm tra lần cuối ngay trước khi bấm (nút còn đúng là nút đó, chưa sang bước khác)
   const g=await ganDbg();if(g.moi)await sl(1000);      // thanh vàng 'đang gỡ lỗi' hiện ra làm trang dịch xuống -> đo toạ độ SAU khi gắn
   let p=diemBam(e);if(!p){e.scrollIntoView&&e.scrollIntoView({block:'center'});await sl(300);p=diemBam(e)}
   const tat=[];for(let k=0;!p&&k<4;k++){const t=cheBoi(e);if(!t||manLon(t))break;t.style.setProperty('pointer-events','none','important');tat.push(t);p=diemBam(e)}      // vật nhỏ che nút: cho chuột xuyên qua trong lúc bấm
   if(!p&&!e.matches('button,[role=button],input')){const b=khung(e);if(b.width>0)p=[b.left+b.width/2,b.top+b.height/2]}
   let kq={};if(p&&(!conDung||conDung()))kq=await gui({loai:'click-that',x:p[0],y:p[1]});
   ghiNK('  chuột thật '+(p?Math.round(p[0])+','+Math.round(p[1]):'KHÔNG có chỗ bấm')+' -> '+(kq.ok?'đã gửi':'lỗi '+(kq.loi||kq.loi_nen||'')));
   tat.forEach(t=>t.style.removeProperty('pointer-events'));return kq};
 // ---- TRANG ĐĂNG NHẬP MISA: bước 1 = mã số thuế + email/SĐT -> "Tiếp tục"; bước 2 = mật khẩu -> "Đăng nhập" ----
 // ô người dùng NHÌN THẤY thật: trang đăng nhập có thể có ô ẨN (trong suốt / nằm ngoài màn hình / bị cắt) để bẫy trình quản lý mật khẩu — gõ vào đó thì ô thật vẫn trống
 const thayRo=e=>{if(!vis(e))return false;const r=e.getBoundingClientRect();if(r.width<30||r.height<8||r.right<=0||r.left>=innerWidth||r.bottom+scrollY<=0)return false;
   for(let p=e,k=0;p&&p!==document.documentElement&&k<15;p=p.parentElement,k++){const c=getComputedStyle(p);if(+c.opacity<.1||/inset\((50|100)%|circle\(0/.test(c.clipPath)||/^rect\((0px|1px),? (0px|1px),? (0px|1px),? (0px|1px)\)$/.test(c.clip))return false;if(k&&c.overflow!=='visible'){const b=p.getBoundingClientRect();if(b.width<10||b.height<5)return false}}
   const x=r.left+r.width/2,y=r.top+r.height/2;if(y>0&&y<innerHeight){const t=document.elementFromPoint(x,y);if(t&&t!==e&&t.tagName==='INPUT'&&!t.contains(e))return false}      // một ô khác nằm đè lên trên -> ô kia mới là ô thật
   return true};
 const chuGan=e=>[e.placeholder,e.name,e.id,e.getAttribute('aria-label'),e.getAttribute('formcontrolname'),...[...(e.labels||[])].map(l=>l.innerText),(e.parentElement&&e.parentElement.querySelectorAll('input').length===1?(e.parentElement.innerText||''):'').slice(0,40)].join(' ').normalize('NFC');
 const laOMk=e=>e.type==='password'||/^(text|)$/i.test(e.getAttribute('type')||'')&&(!/^(none|)$/.test(getComputedStyle(e).webkitTextSecurity||'')||/mật khẩu|password/i.test(chuGan(e)));      // có trang dùng ô chữ thường rồi che bằng CSS
 const dungDuoc=e=>thayRo(e)||vis(e)&&![...document.querySelectorAll('input')].some(thayRo);      // dự phòng: không xác định được ô nào rõ thì dùng cách nhận cũ
 const oChu=()=>[...document.querySelectorAll('input')].filter(e=>dungDuoc(e)&&!laOMk(e)&&!e.disabled&&!e.readOnly&&/^(text|email|tel|number|search|)$/i.test(e.getAttribute('type')||''));
 const moTaO=e=>{let t=[e.placeholder,e.name,e.id,e.getAttribute('aria-label'),e.getAttribute('formcontrolname'),...[...(e.labels||[])].map(l=>l.innerText)].join(' ');
   for(let p=e.parentElement,k=0;p&&k<3;p=p.parentElement,k++){if(p.querySelectorAll('input').length>1)break;t+=' '+(p.innerText||'').slice(0,80)}return t.normalize('NFC')};      // MISA dùng nhãn nổi trên ô (không phải placeholder) -> đọc cả chữ quanh ô
 const oMk=()=>[...document.querySelectorAll('input')].find(e=>dungDuoc(e)&&!e.disabled&&laOMk(e));
 const keO=()=>[...document.querySelectorAll('input')].filter(e=>e.type!=='hidden'&&!/checkbox|radio|file|submit|button/.test(e.type)).slice(0,8).map(e=>{const r=e.getBoundingClientRect();return e.type+(e.name?' name='+e.name:'')+(e.id?' id='+e.id:'')+' '+Math.round(r.width)+'x'+Math.round(r.height)+(thayRo(e)?' THẤY':' ẨN')+(e.readOnly?' chỉ-đọc':'')+(e.value?' có chữ':' trống')}).join(' | ')+' | iframe: '+document.querySelectorAll('iframe').length;      // mô tả các ô, KHÔNG ghi giá trị
 const laDangNhap=()=>/\/(login|dang-nhap|signin)(\/|$)/i.test(location.pathname)||!!oMk();
 const go=async(e,v)=>{e.focus();e.select();if(document.activeElement===e){document.execCommand('insertText',false,v);await sl(150);if(e.value===v)return true}      // execCommand sinh sự kiện THẬT -> trang chỉ nhận chữ gõ thật vẫn nhận
   Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,v);for(const t of ['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}));await sl(200);
   if(e.value!==v){e.focus();e.select();document.execCommand('insertText',false,v);await sl(200)}e.dispatchEvent(new Event('blur',{bubbles:true}));return e.value===v};
 const nenDn=gui;      // có hạn chờ 10 giây, không treo
 const nutDn=re=>{const ds=[...document.querySelectorAll('button,input[type=submit],input[type=button],[role=button],a,div,span')].filter(e=>vis(e)&&re.test(chu(e)));      // MISA có thể dùng <input type=submit value="Tiếp tục">
   const hang=e=>/^(BUTTON|INPUT)$/.test(e.tagName)?0:e.closest('button,[role=button]')?1:/^A$/.test(e.tagName)?2:3;const e=ds.sort((a,b)=>hang(a)-hang(b)||a.querySelectorAll('*').length-b.querySelectorAll('*').length)[0];return e&&(e.closest('button,[role=button],a')||e)};
 const RE_LOI_DN=/[^\n]*(không chính xác|không đúng|sai mật khẩu|không tồn tại|bị khóa|tạm khóa)[^\n]*/i;
 // ô đang có trên trang: tìm lại MỖI LẦN dùng (trang có thể vẽ lại form -> ô cũ không còn)
 const oDn=()=>{const mk=oMk(),ds=oChu(),tim=re=>ds.find(e=>re.test(moTaO(e)));let om=tim(/mã số thuế|\bmst\b|tax|cccd/i),ou=tim(/email|điện thoại|tên đăng nhập|tài khoản|user|phone/i);
   if(!mk&&!om&&!ou&&ds.length===2){om=ds[0];ou=ds[1]}
   if(ou===om)ou=ds.find(e=>e!==om);
   if(!mk&&ds.length===2){if(om&&!ou)ou=ds.find(e=>e!==om);if(ou&&!om)om=ds.find(e=>e!==ou)}      // nhận ra 1 ô thì ô còn lại là ô kia
   return {mk,ds,tim,om,ou}};
 const khungDn=()=>{let k=oMk()||oChu()[0];for(let n=0;n<8&&k&&k.parentElement&&k.parentElement!==document.body&&!k.querySelector('button,input[type=submit]');n++)k=k.parentElement;return k};
 const loiDn=()=>{const v=vanBan().normalize('NFC').match(RE_LOI_DN);if(v)return v[0].trim();const k=khungDn(),m=k&&(k.innerText||'').normalize('NFC').match(/[^\n]*(không hợp lệ|không tìm thấy|chưa (được )?đăng ký|chưa có tài khoản|chưa được cấp)[^\n]*/i);return m?m[0].trim():''};
 const lenhSau=t=>[...MANG.values()].filter(x=>x.t0>=t&&x.m!=='GET'&&!/chat|support|bot/i.test(x.u));      // lệnh trang gửi đi sau thời điểm t
 // gõ vào 1 ô bằng bàn phím THẬT (trang chỉ nhận chữ do người gõ thì chữ điền giả lập bị xoá trắng khi bấm Tiếp tục); không gõ thật được mới điền giả lập
 const goO=async(o,v,tungPhim)=>{const g=await ganDbg();loiGan=g.ok?'':String(g.loi||'phần nền không trả lời').slice(0,60);if(loiGan)ghiNK('  không gõ được bằng phím thật ('+loiGan+') — điền cách khác');if(g.moi)await sl(1000);
   if(g.ok&&o.isConnected){o.focus();o.select();if(document.activeElement===o){await nenDn({loai:'chu-that',chu:v,phim:tungPhim?1:0});await sl(200);if(o.value===v)return true}}      // chỉ gõ khi con trỏ đang ở đúng ô — không gõ mật khẩu vào chỗ khác
   return o.isConnected&&await go(o,v)};
 const giaTriDn=(b2,dn)=>{const o=oDn();if(b2){const k=khungDn(),trong=(e,re)=>e&&k&&k.contains(e)&&re.test(chuGan(e));      // bước mật khẩu: chỉ đụng ô khác khi nó nằm cùng khung và ghi rõ là ô tài khoản; mật khẩu gõ SAU CÙNG
     return [...(trong(o.om,/mã số thuế|mst|tax|cccd/i)?[[o.om,dn.mst]]:[]),...(trong(o.ou,/email|điện thoại|tên đăng nhập|user|phone/i)?[[o.ou,dn.user]]:[]),[o.mk,dn.pass]]}
   return [[o.om,dn.mst],[o.ou,dn.user]].filter(x=>x[0])};
 const daDu=(b2,dn)=>{const ds=giaTriDn(b2,dn);return ds.length>0&&ds.every(x=>x[0])&&ds.every(([o,v])=>o.value===v)};
 let giuO='';
 const dienDu=async(b2,dn,tungPhim)=>{      // điền tới khi các ô GIỮ được giá trị (trang đang khởi động có thể xoá trắng / vẽ lại)
   for(let k=0;k<5;k++){if(b2?!oMk():!!oMk())return false;for(const [o,v] of giaTriDn(b2,dn))if(o&&o.value!==v)await goO(o,v,tungPhim||k>2);
     await sl(600);if(daDu(b2,dn))return true;const c=giaTriDn(b2,dn).map(([o,v])=>!o?'mất ô':!o.value?'trống':o.value.length===v.length?'khác chữ':'thiếu/thừa chữ').join(', ');giuO=c;ghiNK('  ô đăng nhập không giữ được chữ ('+c+') — điền lại lần '+(k+2))}return false};
 // chờ trang đăng nhập sẵn sàng: tải xong, không còn lệnh đang chạy, ô nhập không bị vẽ lại trong 1,5 giây liền
 const choSan=async toiDa=>{let o=null,yen=Date.now();for(const t=Date.now();Date.now()-t<toiDa;){const m=oMk()||oChu()[0]||null;if(m!==o||document.readyState!=='complete'||mangDangCho()){o=m;yen=Date.now()}else if(o&&Date.now()-yen>=1500)return;await sl(250)}};
 // bấm nút của 1 bước và chờ tới khi trang THẬT SỰ qua bước. Trả: 'qua' | 'gui' (trang đã gửi lên máy chủ nhưng vẫn ở bước này) | '' (trang không nhận)
 const nopBuoc=async(re,b2,dn,tungPhim)=>{
   const qua=()=>!laDangNhap()||(b2?!oMk():!!oMk())||!!loiDn();
   let truoc=new Set();const gom=()=>{if(!b2)return;if(!daGuiMk&&dangNop){const o=oMk();if(o&&o.value==='')demGui()}      // bấm xong ô mật khẩu bị xoá trắng = trang đã xử lý cú bấm -> tính 1 lần, không bấm dồn
     if(!daGuiMk)return;for(const x of dongTrang())if(!truoc.has(x)&&x.length>5&&x.length<200&&!x.includes(dn.pass)){truoc.add(x);ghiNK('  chữ mới hiện trên trang: '+x);if(!traLoiMk)traLoiMk=x}
     const g=lenhSau(daGuiMk-300).filter(x=>x.tt).pop();if(g){const m=/(?:[\w]*Message[\w]*)=([^;]+)/i.exec(g.tt);if(m)traLoiMk=m[1].trim()}};
   const cho=async(tB,n)=>{for(let t=Date.now();Date.now()-t<(dangTai>=tB?90000:lenhSau(tB).some(x=>x.s===undefined)?45000:n&&n.isConnected&&n.disabled?20000:b2&&daGuiMk?10000:6000);){if(dangTai>=tB&&Date.now()-t>4000)bao('đã gửi '+(b2?'mật khẩu':'mã số thuế')+', chờ MISA trả lời — đã chờ '+Math.round((Date.now()-t)/1000)+' giây…');gom();if(qua()){await sl(700);if(qua())return 'qua'}await sl(250)}return qua()?'qua':lenhSau(tB).length||(b2&&daGuiMk)?'gui':''};      // máy chủ chưa trả lời thì chờ, KHÔNG bấm thêm
   for(const cach of tungPhim?['Enter','chuột','giả lập']:['chuột','Enter','giả lập']){
     if(!daDu(b2,dn)&&!await dienDu(b2,dn,tungPhim))return qua()?'qua':'';      // cú bấm trước làm trắng ô -> điền lại rồi mới bấm tiếp
     const n=await doi(()=>{const n=nutDn(re);return n&&bat(n)?n:null},4000);if(!n&&cach!=='Enter')continue;
     truoc=dongTrang();daGuiMk=0;if(b2)await gui({loai:'ih-ghi',nop:Date.now()});dangNop=b2;const tB=Date.now();bao('đang bấm "'+(n?chu(n):'Enter')+'"'+(cach==='chuột'?'':' (cách khác: '+cach+')')+'…');
     if(cach==='chuột'){const r=await thatBam(n);if(!r.ok)continue}
     else if(cach==='giả lập')kich(n);
     else{const o=b2?oMk():giaTriDn(b2,dn).map(x=>x[0]).pop();if(!o)continue;o.focus();if(document.activeElement!==o)continue;await nenDn({loai:'phim-that',key:'Enter',chu:'\r'})}
     const kq=await cho(tB,n);dangNop=false;if(kq)return kq;if(b2)await gui({loai:'ih-ghi',nop:0})}
   return ''};
 // theo dõi việc GỬI MẬT KHẨU: chỉ tính trong lúc tiện ích đang bấm; đếm ngay khi trang gửi đi (trang có thể tải lại liền sau đó)
 let dangNop=false,daGuiMk=0,coLenh=false,loiGan='';const demGui=()=>{if(dangNop&&!daGuiMk){daGuiMk=Date.now();job.nop=0;gui({loai:'ih-dn',buoc:'b2g'});gui({loai:'ih-ghi',nop:-daGuiMk});ghiNK('  ↳ tính là ĐÃ GỬI mật khẩu ('+(coLenh?'trang có gửi lệnh lên MISA':'trang gửi form / xoá trắng ô sau khi bấm')+')')}};
 let dangTai=0;const formDi=()=>{dangTai=Date.now();if(dangNop)demGui()};      // trang đang gửi form lên máy chủ: chờ trang mới, TUYỆT ĐỐI không bấm thêm
 addEventListener('submit',formDi,true);document.addEventListener('ketoan-ih-form',formDi);
 document.addEventListener('ketoan-ih-mang',e=>{if(!dangNop)return;try{const d=JSON.parse(e.detail);if(d.k==='gui'&&d.m!=='GET'&&/meinvoice|misa|127\.0\.0\.1/i.test(d.u)&&!/chat|support|bot|import-hd|(^|[/._-])logs?([/._-]|$)|logging|track|analytic/i.test(d.u)){coLenh=true;demGui()}}catch(_){}});
 addEventListener('pagehide',()=>{if(dangNop)demGui();clearTimeout(nkHen);dayNK()});
 const dongTrang=()=>new Set(vanBan().normalize('NFC').split('\n').map(x=>x.trim()).filter(Boolean));
 const nghiMk=p=>/[^\x20-\x7e]/.test(p)?' (mật khẩu đã lưu có CHỮ CÓ DẤU — có thể do bật Unikey lúc gõ)':p!==p.trim()?' (mật khẩu đã lưu có KHOẢNG TRẮNG ở đầu/cuối)':'';      // chỉ nói dấu hiệu, không lộ mật khẩu
 let traLoiMk='';      // MISA trả lời gì sau khi nhận mật khẩu (câu mới hiện trên trang, hoặc thông báo trong trả lời của máy chủ)
 let quaB1=!!job.dn_b1;      // đã tự nhập mã số thuế + email ở bước 1 trong việc này -> trang mật khẩu đúng là của tài khoản đã lưu
 let dnDung='';      // lý do dừng tự đăng nhập -> chuyển sang chờ người dùng đăng nhập tay
 const tuDangNhap=async()=>{      // làm 1 bước đăng nhập; trả true nếu vừa bấm nút
   const dn=job.dn;if(!dn||dnDung)return false;
   const {mk,tim,om,ou}=oDn();
   if(tim(/captcha|mã xác (nhận|thực|minh)|mã bảo mật|\botp\b/i)){dnDung='MISA đang hỏi mã xác thực/OTP/captcha — bạn nhập tay giúp';return false}
   const loi=loiDn();
   if(loi){dnDung='MISA báo: '+loi.slice(0,150)+' — kiểm tra lại tài khoản đã lưu, hoặc đăng nhập tay';return false}
   if(!mk&&!ou)return false;      // trang chưa vẽ xong
   if(mk&&!om&&!ou){      // trang chỉ hỏi mật khẩu: "Chào mừng, … làm việc với mã số thuế …" = MISA NHỚ tài khoản lần trước, có thể là của CÔNG TY KHÁC
     const m=/mã số thuế\s*:?\s*(\d{10}(?:-?\d{3})?|\d{12})/i.exec(vanBan().normalize('NFC').replace(/\s+/g,' ')),mstTrang=m?m[1].replace(/\D/g,''):'',so=x=>String(x||'').replace(/\D/g,'');
     const khac=mstTrang&&so(dn.mst).length!==12&&mstTrang!==so(dn.mst)&&mstTrang!==so(job.mst);      // đăng nhập bằng CCCD (12 số) thì trang có thể hiện MST khác -> không so
     const nut=nutDn(/^Đăng nhập (bằng )?tài khoản khác$/i);
     if(!quaB1||khac){
       const {lan}=nut?await gui({loai:'ih-dn',buoc:'b0'}):{lan:0};
       if(nut&&lan&&lan<=2){bao('MISA đang nhớ tài khoản '+(mstTrang?'của mã số thuế '+mstTrang:'cũ')+' — chuyển sang đăng nhập tài khoản đã lưu của công ty…');quaB1=false;kich(nut);for(let k=0;k<6&&oMk();k++)await sl(600);if(oMk()){await thatBam(nut);for(let k=0;k<8&&oMk();k++)await sl(600)}return true}
       if(khac){dnDung='MISA đang chờ mật khẩu của mã số thuế '+mstTrang+', không phải công ty này ('+dn.mst+'). Bấm "Đăng nhập tài khoản khác"';return false}}}
   // Bước 1 (chưa có mật khẩu) thử lại nhiều lần được; bước 2 chỉ gửi mật khẩu tối đa 2 lần để không làm khoá tài khoản
   // b2g = số lần MISA THẬT SỰ nhận mật khẩu (tối đa 2); b2 = số lượt thử điền (trang xoá ô / không nhận nút thì chưa phải thử mật khẩu)
   const b2=!!mk,TD=b2?4:6,{lan}=await gui({loai:'ih-dn',buoc:b2?'b2':'b1'}),guiMk=b2?(((await gui({loai:'ih-cho'})).job||{}).dn_b2g||0):0;if(!b2)quaB1=true;
   if(!lan){dnDung='phần nền của tiện ích không trả lời — vào chrome://extensions bấm ⟳ tải lại tiện ích "Kế toán", rồi bấm Import lại';return false}
   if(b2?(lan>TD||guiMk>=2||guiMk&&!job.vao&&/sai|không đúng|không chính xác|chưa khớp|không khớp|khóa|khoá|incorrect|invalid|wrong|locked/i.test(traLoiMk)):lan>TD){const k=khungDn(),hien=k?(k.innerText||'').replace(/\s+/g,' ').trim().slice(0,160):'';
     if(k){const c=k.outerHTML.replace(/ value=("[^"]*"|'[^']*'|[^\s>]+)/g,'').replace(/\s+/g,' ');for(let q=0;q<4&&q*360<c.length;q++)ghiNK('  form '+(q+1)+': '+c.slice(q*360,(q+1)*360))}      // cấu trúc form (KHÔNG kèm giá trị đã điền) để chẩn đoán
     dnDung=b2?(guiMk?(job.vao?'đã đăng nhập ĐƯỢC (mật khẩu đúng) nhưng MISA lại đưa về trang đăng nhập':'đã gửi mật khẩu '+guiMk+' lần nhưng MISA vẫn hỏi lại'+(traLoiMk?' (MISA trả lời: '+traLoiMk.slice(0,120)+')':' và không nói lý do')+(biDay?' — MISA có xử lý rồi đưa về trang đăng nhập, chưa chắc do sai mật khẩu':' — nhiều khả năng mật khẩu đã lưu của công ty này không đúng')+nghiMk(dn.pass))+'. Dừng để tránh khoá tài khoản; hãy đăng nhập tay'+(job.vao?'':' rồi lưu lại mật khẩu trong phần mềm')+((job.vet||[]).length?' ['+job.vet.map((x,i)=>(i+1)+') '+x).join('; ')+']':''):'chưa gửi được mật khẩu: '+(loiGan?'Chrome không cho tiện ích gõ phím ('+loiGan+')':giuO?'ô mật khẩu không giữ được chữ ('+giuO+')':'đã gõ được mật khẩu nhưng trang không nhận nút "Đăng nhập"')+' [các ô: '+keO()+'] — hãy đăng nhập tay, rồi bấm 📋 Copy nhật ký import gửi người hỗ trợ'):'đã thử '+TD+' lần chưa qua được bước nhập mã số thuế/email (trang đang hiện: '+hien+') — hãy đăng nhập tay, rồi bấm 📋 Copy nhật ký import gửi người hỗ trợ';return false}
   bao(b2?'đang điền mật khẩu đã lưu và đăng nhập…':'đang điền mã số thuế và '+dn.user+(lan>1?' (lần '+lan+')':'')+'…');
   if(b2)ghiNK('  các ô trên trang: '+keO());
   await choSan(lan>1?20000:12000);if(lan>1)await sl(Math.min(lan-1,4)*2500);      // lần sau chờ lâu hơn: trang có thể khởi động chậm
   if(!!oMk()!==b2||!laDangNhap())return true;      // trong lúc chờ trang đã sang bước khác
   const tungPhim=lan%2===0;giuO='';
   if(!await dienDu(b2,dn,tungPhim)){ghiNK('  không giữ được chữ trong ô đăng nhập');await sl(1500);return true}      // vòng sau thử lại (đã đếm lượt)
   const kq=await nopBuoc(b2?/^(Đăng nhập|Login|Sign in|Tiếp tục)$/i:/^(Tiếp tục|Tiếp theo|Continue|Next|Đăng nhập)$/i,b2,dn,tungPhim);
   ghiNK('  kết quả bấm bước '+(b2?2:1)+': '+(kq||'trang không nhận'));
   if(b2&&kq==='gui'&&/sai|không|chưa thành công|incorrect|invalid|wrong/i.test(traLoiMk)){dnDung='MISA không nhận mật khẩu đã lưu'+nghiMk(dn.pass)+' (MISA trả lời: '+traLoiMk.slice(0,120)+') — hãy đăng nhập tay rồi lưu lại mật khẩu trong phần mềm';return false}      // MISA đã nói rõ lý do -> không gửi lại lần 2
   if(kq!=='qua')await sl(1500);
   return true};
 let biDay=false;
 // câu báo lỗi MISA để ở thẻ ẩn / chú thích khi rê chuột (không hiện thành chữ trên trang)
 const loiAn=()=>{const ds=[...document.querySelectorAll('.field-validation-error,.validation-summary-errors,.style-warning-login,.text-danger,[class*=error-message]')].map(e=>e.textContent),o=oMk();if(o)ds.push(o.title,o.getAttribute('data-original-title'));return [...new Set(ds.map(x=>(x||'').normalize('NFC').replace(/\s+/g,' ').trim()).filter(x=>x.length>3))].join('; ').slice(0,160)};
 if(job.nop&&!job.daBam){      // trang này là TRẢ LỜI của lần gửi mật khẩu vừa rồi
   const luc=Math.abs(job.nop),giay=Math.max(1,Math.round((Date.now()-luc)/1000));
   if(job.nop>0)await gui({loai:'ih-dn',buoc:'b2g'});      // trang đã tải lại mà lúc bấm chưa kịp đếm
   if(laDangNhap()){traLoiMk=loiAn()||loiDn();let ch=0;try{ch=performance.getEntriesByType('navigation')[0].redirectCount}catch(_){}      // có chuyển hướng = MISA xử lý xong rồi mới đưa về trang đăng nhập (có thể mật khẩu đúng); không = từ chối tại chỗ
     if(ch)biDay=true;const v='sau '+giay+' giây MISA '+(ch?'CHUYỂN HƯỚNG ('+ch+' lần) về':'trả lại')+' trang đăng nhập'+(traLoiMk?' kèm câu: '+traLoiMk:', không kèm lý do');ghiNK('  gửi mật khẩu xong: '+v);await gui({loai:'ih-ghi',nop:0,vet:v})}
   else{const v='sau '+giay+' giây vào được '+location.pathname;ghiNK('  gửi mật khẩu xong: '+v);await gui({loai:'ih-ghi',nop:0,vao:1,vet:v})}
   job=(await gui({loai:'ih-cho'})).job||job}
 else if(job.vao&&laDangNhap()&&!job.daBam){ghiNK('  đã đăng nhập được nhưng MISA đưa về trang đăng nhập');await gui({loai:'ih-ghi',vet:'MISA lại đưa về trang đăng nhập'});job=(await gui({loai:'ih-cho'})).job||job}
 // đã bấm Nhập khẩu ở lần tải trang trước (MISA có thể TẢI LẠI / CHUYỂN về danh sách hoá đơn sau khi nhập) -> không chạy lại từ đầu
 if(job.daBam){
   if(laDangNhap()){await ketThuc(false,'MISA đòi đăng nhập lại ngay sau khi bấm Nhập khẩu — CHƯA chắc đã nhập xong. Hãy đăng nhập, xem danh sách hoá đơn rồi mới quyết định import lại (tránh nhập trùng).');return}
   if(!location.pathname.startsWith(dich)){await ketThuc(true,'MISA đã chuyển về danh sách hoá đơn sau khi bấm Nhập khẩu — coi là đã nhập xong (hãy kiểm tra lại số hoá đơn trong MISA).','#2e7d32');return}
   bao('trang MISA tải lại sau khi bấm Nhập khẩu — tiếp tục theo dõi kết quả…');await giamSat();return}
 // 2) chờ tới trang nhập khẩu (đăng nhập nếu cần)
 let t0=Date.now(),lanDi=0,nhacDn=0;
 const choQuyen=()=>{if(/^\/v3(\/|$)/i.test(location.pathname)||Date.now()-t0>25000)return false;try{return !localStorage.getItem('JwtAuth')}catch(_){return false}};      // trang chủ MISA cấp quyền (JwtAuth) xong mới vào được /v3; vào sớm bị đẩy ra. Chờ tối đa 25 giây
 while(!location.pathname.startsWith(dich)){
   if(Date.now()-t0>20*60000){await ketThuc(false,'Chờ đăng nhập MISA quá 20 phút — hãy đăng nhập rồi bấm Import lại.');return}
   if(laDangNhap()){      // ở trang đăng nhập (kể cả bước 1 CHƯA có ô mật khẩu) thì KHÔNG tự chuyển trang — trước đây cứ chuyển làm mất chữ người dùng đang gõ
     const b=oMk()?2:1;if(b!==window.__ihBuocDn){window.__ihBuocDn=b;if(/bước nhập mã số thuế/.test(dnDung))dnDung=''}      // người dùng bấm tay giúp 1 bước -> bước kế tự làm tiếp
     if(await tuDangNhap()){nhacDn=0;continue}
     if((!job.dn||dnDung||Date.now()-t0>15000)&&nhacDn++%5===0)bao((dnDung||(job.dn?'chưa tự đăng nhập được':'công ty này chưa lưu tài khoản MISA (lưu ở khung 📥 Import vào MISA trong phần mềm)'))+'. Hãy ĐĂNG NHẬP MISA — xong tiện ích tự chạy tiếp.','#b26a00')}
   else if(!choQuyen()&&document.body&&vanBan().length>400&&Date.now()-t0>4000&&Date.now()-lanDi>15000){lanDi=Date.now();bao('đang chuyển tới trang Nhập khẩu hoá đơn…');location.href=job.target;return}
   await sl(1000)}
 // 3) trang nhập khẩu
 // kiểm tra ĐÚNG công ty: MST trên đầu trang MISA phải trùng MST của việc import (tránh nhập nhầm file vào MISA của công ty khác)
 if(job.mst){await sl(2500);const m=/Mã số thuế:?\s*([\d\s-]{10,17})/i.exec(vanBan().normalize('NFC'));const mstTrang=m?m[1].replace(/\D/g,''):'';const mstViec=String(job.mst).replace(/\D/g,'');
   if(mstTrang&&mstViec&&mstTrang.slice(0,10)!==mstViec.slice(0,10)){await ketThuc(false,'Chrome đang mở MISA của công ty có MST '+mstTrang+', không phải công ty cần import (MST '+mstViec+'). Hãy chọn đúng hồ sơ Chrome / công ty trong MISA rồi bấm Import lại.');return}}
 bao('đã vào trang Nhập khẩu — chờ trang tải xong…');
 const choTrang=await doi(()=>[...document.querySelectorAll('label,div,span,p')].find(e=>vis(e)&&e.children.length===0&&/Chọn mẫu hóa đơn|Chọn mẫu hoá đơn/i.test(e.innerText||'')||vis(e)&&e.children.length===0&&/^Chọn tệp dữ liệu$/.test((e.innerText||'').trim())),60000);
 if(!choTrang){sao('Trang MISA không thấy khung chọn tệp:\n'+nutHien());await ketThuc(false,'Trang Nhập khẩu không hiện khung chọn tệp sau 60 giây. Đã COPY danh sách nút — dán (Ctrl+V) cho người hỗ trợ.');return}
 // 3a) chọn mẫu hoá đơn nếu chưa chọn (ô trống thì mở danh sách chọn mục đầu tiên / mục có ký hiệu mẫu đã lưu)
 await sl(2500);
 const nhan=[...document.querySelectorAll('label,div,span,p')].find(e=>vis(e)&&e.children.length===0&&/Chọn mẫu hóa đơn|Chọn mẫu hoá đơn/i.test(e.innerText||''));
 const oMau=()=>{if(!nhan)return null;let p=nhan;for(let k=0;k<4&&p.parentElement;k++){p=p.parentElement;const c=[...p.querySelectorAll('input:not([type=file]),select,[class*=combo],[class*=select],[class*=dropdown]')].filter(vis)[0];if(c)return c}return null};
 const giaTri=c=>c?((c.value||'')+(c.innerText||'')).trim():'x';
 if(nhan&&oMau()&&!giaTri(oMau())){
   bao('chọn mẫu hoá đơn…');kich(oMau());await sl(900);
   let ds=[...document.querySelectorAll('[role=option],li,[class*=option],[class*=item]')].filter(e=>vis(e)&&/^\w{3,10}\s*-/.test(chu(e))&&e.children.length<=4);
   if(!ds.length){kich(oMau());await sl(900);ds=[...document.querySelectorAll('[role=option],li,[class*=option],[class*=item]')].filter(e=>vis(e)&&chu(e)&&!e.closest('nav,aside'))}
   const uuTien=job.mau?ds.find(e=>chu(e).toUpperCase().includes(String(job.mau).toUpperCase())):null;
   const chon=uuTien||ds[0];
   if(chon){kich(chon);await sl(900);bao('đã chọn mẫu: '+chu(chon).slice(0,60))}
   else{sao('Không thấy danh sách mẫu hoá đơn:\n'+nutHien());await ketThuc(false,'Chưa chọn được mẫu hoá đơn trên MISA — hãy tự chọn mẫu rồi bấm Import lại. Đã COPY cấu trúc trang.');return}}
 // ---- hộp xác nhận "Nhập khẩu hóa đơn điều chỉnh" (MISA hỏi khi chọn Hóa đơn điều chỉnh và có thể hỏi lại khi bấm Tiếp theo) ----
 const reTT=/^\s*Tiếp tục nhập khẩu\s*$/i;      // khớp CẢ chữ của nút (không khớp câu "Bạn có muốn tiếp tục nhập khẩu không?")
 const quet=(goc,kq,sau)=>{try{const w=document.createTreeWalker(goc,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())){if(reTT.test((n.nodeValue||'').normalize('NFC'))&&n.parentElement)kq.push(n.parentElement)}
     if(sau<4)for(const e of goc.querySelectorAll('*')){if(e.shadowRoot)quet(e.shadowRoot,kq,sau+1);if(e.tagName==='IFRAME'){try{if(e.contentDocument)quet(e.contentDocument,kq,sau+1)}catch(_){}}}}catch(_){}return kq};
 const hienRa=e=>{for(let p=e,k=0;p&&k<12;p=p.parentElement,k++){const cs=getComputedStyle(p);if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0)return false;const r=p.getBoundingClientRect();if(r.width>0&&r.height>0&&k>0)return true;if(r.width>0&&r.height>0)return true}return false};      // phần tử bọc display:contents (khung 0x0) -> xét lên cha; gặp cha bị ẩn thì coi là ẩn
 const nutTiepTuc=()=>{const ds=quet(document,[],0).filter(hienRa);const inp=[...document.querySelectorAll('input[type=button],input[type=submit]')].filter(e=>reTT.test((e.value||'').normalize('NFC'))&&hienRa(e));if(inp.length)return inp[0];if(!ds.length)return null;return ds.sort((x,y)=>x.querySelectorAll('*').length-y.querySelectorAll('*').length)[0]};      // phần tử TRONG CÙNG chứa chữ (kể cả nút <input value=...>)
 const conHop=()=>!!nutTiepTuc();      // hộp còn = còn nút "Tiếp tục nhập khẩu" đang hiện (không tính thanh báo của tiện ích)
 const choTay=async()=>{bao('CHƯA tự bấm được "Tiếp tục nhập khẩu" — bạn hãy BẤM TAY nút đó, tiện ích chờ rồi tự chạy tiếp (chọn tệp → Tiếp theo → Nhập khẩu). Đã COPY chẩn đoán: mở Notepad, Ctrl+V, gửi người hỗ trợ.','#b26a00');
   const t0=Date.now();while(conHop()&&Date.now()-t0<300000)await sl(800);return !conHop()};
 const nhanEsc=async()=>{const esc=t=>{for(const ty of ['keydown','keyup'])try{t.dispatchEvent(new KeyboardEvent(ty,{key:'Escape',code:'Escape',keyCode:27,which:27,bubbles:true,cancelable:true}))}catch(_){}};
   esc(document.activeElement||document.body);esc(document);await sl(1200);
   await gui({loai:'phim-that',key:'Escape'});await sl(2000)};
 const nhanPhim=async(k)=>{const ma={Escape:27,Enter:13}[k];const ph=t=>{for(const ty of ['keydown','keypress','keyup'])try{t.dispatchEvent(new KeyboardEvent(ty,{key:k,code:k,keyCode:ma,which:ma,bubbles:true,cancelable:true}))}catch(_){}};
   ph(document.activeElement||document.body);await sl(1000);
   await gui({loai:'phim-that',key:k});await sl(2000)};
 // hộp hỏi "Bạn có muốn tiếp tục không?" (Không / Có) — vd cột ghép trùng ở bước Ghép cột: nhấn Enter (người dùng hướng dẫn), còn hộp thì bấm "Có"
 const coHopHoi=()=>/Bạn có muốn tiếp tục không/i.test(vanBan().normalize('NFC').replace(/\s+/g,' '));
 const xuLyHoi=async()=>{for(let l=0;l<4&&coHopHoi();l++){
     if(l<2){bao('hộp "Bạn có muốn tiếp tục không?" — nhấn Enter'+(l?' (lần 2)':'')+'…');await nhanPhim('Enter')}
     else{const co=timNut(/^Có$/,false);bao('hộp hỏi vẫn còn — bấm "Có"…');if(co){kich(co);await sl(1500);if(coHopHoi())await thatBam(co)}await sl(2000)}}
   return !coHopHoi()};
 const oBuoc1=()=>/Chọn Sheet chứa dữ liệu/i.test(vanBan().normalize('NFC'));      // còn ở bước 1 (Chọn tệp nguồn)
 const xacNhanHop=async(choPhepTay)=>{      // bấm "Tiếp tục nhập khẩu" (chuột thật, đúng toạ độ); còn hộp thì chờ người dùng bấm tay
   for(let l=0;l<4&&conHop();l++){const e=nutTiepTuc();bao('bấm "Tiếp tục nhập khẩu"'+(l?' (lần '+(l+1)+')':'')+'…');
     if(e){if(l===0){kich(e);await sl(1500);if(!conHop())break}await thatBam(e)}await sl(2000)}
   if(conHop()&&choPhepTay){const e=nutTiepTuc();sao('Hộp "Tiếp tục nhập khẩu" chưa đóng (tiện ích '+chrome.runtime.getManifest().version+'):\n'+(e?(e.closest('[class*=dialog],[class*=popup],[class*=modal],[role=dialog]')||e.parentElement||e).outerHTML.slice(0,3000):'không thấy phần tử chứa chữ'));
     if(!(await choTay()))return false}
   return !conHop()};
 // 3a') file ĐIỀU CHỈNH: chọn trạng thái "Hóa đơn điều chỉnh" -> hộp thông báo -> "Tiếp tục nhập khẩu" (không được thì Esc như người dùng hướng dẫn)
 if(job.dc){
   bao('chọn trạng thái "Hóa đơn điều chỉnh"…');
   const radio=await doi(()=>timNut(/^H[óo]a đơn điều chỉnh$/i),20000);
   if(!radio){sao('Không thấy lựa chọn Hóa đơn điều chỉnh:\n'+nutHien());await ketThuc(false,'Không thấy lựa chọn "Hóa đơn điều chỉnh" trên trang Nhập khẩu. Đã COPY cấu trúc trang.');return}
   kich(radio);if(!(await doi(conHop,10000))){bao('chọn lại bằng chuột thật…');await thatBam(radio);await doi(conHop,15000)}
   if(conHop())await xacNhanHop(false);
   if(conHop()){bao('nhấn Esc để đóng hộp thông báo…');
     const esc=t=>{for(const ty of ['keydown','keyup'])try{t.dispatchEvent(new KeyboardEvent(ty,{key:'Escape',code:'Escape',keyCode:27,which:27,bubbles:true,cancelable:true}))}catch(_){}};
     esc(document.activeElement||document.body);esc(document);await sl(1200);
     if(conHop()){await gui({loai:'phim-that',key:'Escape'});await sl(1500)}
     if(!conHop()){let o=null;for(let p=radio,k=0;p&&k<4&&!o;p=p.parentElement,k++)o=p.querySelector&&p.querySelector('input[type=radio]');
       if(o&&!o.checked){await ketThuc(false,'Nhấn Esc làm MISA bỏ chọn "Hóa đơn điều chỉnh" — dừng để tránh nhập file điều chỉnh thành hoá đơn mới.');return}}}
   if(conHop()&&!(await xacNhanHop(true))){await ketThuc(false,'Hộp "Nhập khẩu hóa đơn điều chỉnh" chưa được xác nhận sau 5 phút — hãy bấm "Tiếp tục nhập khẩu" rồi bấm Import lại.');return}
   await sl(1500)}
 // 3b) đưa file vào ô chọn tệp (như người dùng chọn tệp): ô <input type=file> có sẵn, hoặc MISA tạo khi bấm nút "Chọn tệp dữ liệu" (world MAIN chặn hộp chọn tệp của Windows)
 bao('đang chọn tệp dữ liệu '+job.ten+'…');
 document.dispatchEvent(new CustomEvent('ketoan-ih-bat',{detail:true}));
 const ghi=()=>{document.documentElement.removeAttribute('data-ih-dat');document.dispatchEvent(new CustomEvent('ketoan-ih-dat',{detail:{ten:job.ten,b64:job.b64}}));return document.documentElement.getAttribute('data-ih-dat')};
 let kqGhi='';
 if(document.querySelector('input[type=file]'))kqGhi=ghi();
 if(kqGhi!=='ok'){const bt=timNut(/^Chọn tệp dữ liệu$/,false);if(bt){kich(bt);await sl(900);kqGhi=ghi()}}
 const bin=atob(job.b64),u8=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);
 const tep=new File([u8],job.ten,{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',lastModified:Date.now()});
 const dt=new DataTransfer();dt.items.add(tep);
 const buoc2=()=>timNut(/^Tiếp theo$/,true);
 let ok2=await doi(buoc2,12000);
 if(!ok2){      // dự phòng: thả tệp vào khung kéo-thả
   const kt=[...document.querySelectorAll('div,span,p')].find(e=>vis(e)&&/Kéo và thả tệp/i.test(e.innerText||'')&&e.children.length<=3);
   const zone=kt&&(kt.closest('[class*=drop],[class*=upload]')||kt.parentElement||kt);
   if(zone){for(const t of ['dragenter','dragover','drop']){zone.dispatchEvent(new DragEvent(t,{bubbles:true,cancelable:true,dataTransfer:dt}))}}
   ok2=await doi(buoc2,20000)}
 if(!ok2){sao('Sau khi chọn tệp, MISA không cho bấm Tiếp theo:\n'+vanBan().slice(0,800)+'\n'+nutHien());await ketThuc(false,'Đã đưa tệp vào nhưng nút "Tiếp theo" chưa sáng (MISA chưa nhận tệp hoặc chưa chọn mẫu). Đã COPY cấu trúc trang — dán (Ctrl+V) cho người hỗ trợ.');return}
 // 4) Tiếp theo -> Tiếp theo -> Nhập khẩu. LUÔN nhìn trang đang ở bước nào rồi mới bấm, và bấm tới khi CHẮC CHẮN đã qua bước (trước đây bấm xong tính luôn là đã qua -> hụt 1 lần là đứng mãi).
 // Cấu trúc thật của trang MISA (kiểm tra 23/12/2026): mỗi bước là .i-step.step-N; nút Nhập khẩu = .btn-import; .btn-next = Tiếp theo (riêng bước 3 lại là "Kiểm tra dữ liệu" -> luôn đối chiếu thêm chữ)
 const khungB=()=>{const d=[1,2,3,4].filter(n=>[...document.querySelectorAll('.i-step.step-'+n)].some(vis));return d.length===1?d[0]:0};
 const nutLop=(lop,re,chi)=>[...document.querySelectorAll(lop)].find(e=>vis(e)&&re.test(chu(e))&&(!chi||bat(e)));
 const nutNK=chi=>nutLop('.btn-import',/^Nhập khẩu$/,chi)||(document.querySelector('.btn-import')&&khungB()?null:timNut(/^Nhập khẩu$/,chi)),nutTT=chi=>nutLop('.btn-next',/^Tiếp theo$/,chi)||timNut(/^Tiếp theo$/,chi);
 const buocNay=()=>{const kb=khungB();if(kb)return Math.min(kb,3);const t=vanBan().normalize('NFC');if(nutNK(false))return 3;if(/Cột thông tin trên (tệp dữ liệu|MISA)/i.test(t))return 2;if(/Chọn mẫu h(óa|oá) đơn muốn nhập khẩu|Trạng thái h(óa|oá) đơn cần nhập khẩu|Chọn Sheet chứa dữ liệu/i.test(t))return 1;return 0};      // 0 = đang chuyển trang / chưa rõ
 const dangNK=()=>/Đang thực hiện nhập khẩu/i.test(vanBan().normalize('NFC'));
 const doiMot=async(f,ms)=>{for(const t=Date.now();Date.now()-t<ms;){if(f())return true;await sl(250)}return !!f()};
 // bấm 1 nút theo lượt: chuột thật (như người dùng) -> giả lập -> Enter thật -> chuột thật -> …
 const bamLuot=async(tim,luot,conDung)=>{const n=tim();if(!n||!conDung())return;
   if(luot%3===1){kich(n);return}
   if(luot%3===2){const g=await ganDbg();if(g.moi)await sl(1000);const m=tim();if(!m||!conDung())return;const o=m.matches('button,input,a,[tabindex]')?m:m.querySelector('button,input,a,[tabindex]');if(o){o.focus();if(document.activeElement===o&&conDung()){await nenDn({loai:'phim-that',key:'Enter',chu:'\r'});return}}}
   const m=tim();if(m){const k=await thatBam(m,()=>conDung()&&m.isConnected);if(!k.ok&&conDung()&&m.isConnected)kich(m)}};
 const TEN_B=['','Chọn tệp nguồn','Ghép cột dữ liệu','Xem trước dữ liệu'];
 const quaBuoc=async tu=>{      // từ bước tu sang bước kế; true = chắc chắn đã qua
   const qua=()=>buocNay()>tu,conO=()=>buocNay()===tu&&!coHopHoi()&&!dangNK();let luot=0,t0=Date.now(),tPhu=0;
   while(Date.now()-t0<6*60000&&luot<9){
     if(qua())return true;
     if(coHopHoi()){await xuLyHoi();await doiMot(qua,2500);continue}
     const n=nutTT(true);
     if(!n||biPhu(n)){      // nút chưa có / đang khoá / bị lớp phủ: MISA đang xử lý (file nhiều dòng có thể lâu) -> CHỜ, không bấm chồng
       tPhu=tPhu||Date.now();
       if(Date.now()-tPhu>2500&&job.dc&&tu===1){tPhu=0;bao('nhấn Esc ở hộp thông báo điều chỉnh…');await nhanEsc();await doiMot(qua,2500);if(!qua()&&nutTiepTuc()){await thatBam(nutTiepTuc());await doiMot(qua,3000)}continue}
       bao('MISA đang xử lý bước "'+TEN_B[tu]+'" — đã chờ '+Math.round((Date.now()-tPhu)/1000)+' giây…');if(Date.now()-tPhu>150000)break;await sl(1000);continue}
     tPhu=0;await doiMangYen(60000,'chờ MISA tải xong bước "'+TEN_B[tu]+'"');if(!conO())continue;bao('bấm Tiếp theo (bước '+tu+' → '+(tu+1)+')'+(luot?' — lần '+(luot+1):'')+'…');
     await bamLuot(()=>nutTT(true),luot,conO);luot++;
     await doiMot(()=>qua()||coHopHoi()||!nutTT(true)||biPhu(nutTT(true)),luot===1?5000:7000);
     if(job.dc&&tu===1&&!qua()&&!coHopHoi()&&nutTT(true)&&!biPhu(nutTT(true))){      // hộp điều chỉnh không kèm lớp phủ
       if(nutTiepTuc())await xacNhanHop(false);if(!qua()){bao('nhấn Esc ở hộp thông báo điều chỉnh…');await nhanEsc();await doiMot(qua,2500)}}}
   if(qua())return true;
   sao('Kẹt ở bước '+tu+' (tiện ích '+chrome.runtime.getManifest().version+', '+innerWidth+'x'+innerHeight+', đã bấm '+luot+' lần):\n'+nutHien()+'\n---\n'+[...document.querySelectorAll('button,[role=button],[class*=btn]')].filter(e=>vis(e)&&/Tiếp theo/.test(chu(e))).map(e=>e.outerHTML.slice(0,500)+' '+JSON.stringify(e.getBoundingClientRect())).join('\n')+'\n---\n'+[...document.querySelectorAll('[class*=dialog],[class*=popup],[class*=modal],[role=dialog]')].filter(vis).map(e=>e.outerHTML.slice(0,2000)).join('\n===\n'));
   bao('chưa tự qua được bước "'+TEN_B[tu]+'" — bạn BẤM TAY "Tiếp theo" giúp, tiện ích chờ rồi tự chạy tiếp. Đã COPY chẩn đoán (Ctrl+V gửi người hỗ trợ).','#b26a00');
   for(let i=0;i<300&&!qua();i++){await sl(1000);if(i%30===29)bao('đang chờ bạn bấm tay "Tiếp theo" ở bước "'+TEN_B[tu]+'"…','#b26a00')}
   return qua()};
 await sl(2500);await doiMangYen(60000,'chờ MISA đọc xong tệp');      // rồi mới bấm
 for(let b,t=Date.now();(b=buocNay())!==3;){
   if(b===0){if(Date.now()-t>120000){sao('Không nhận ra bước nhập khẩu:\n'+vanBan().slice(0,1500)+'\n'+nutHien());await ketThuc(false,'Không nhận ra trang MISA đang ở bước nào sau 2 phút. Đã COPY nội dung trang.');return}await sl(800);continue}
   if(!(await quaBuoc(b))){await ketThuc(false,'Chưa qua được bước "'+TEN_B[b]+'" trên MISA — CHƯA nhập khẩu hoá đơn nào. Đã COPY chẩn đoán.');return}
   t=Date.now()}
 // chờ nút Nhập khẩu sáng (MISA kiểm tra dữ liệu, file lớn có thể lâu)
 for(let i=0;i<240&&!nutNK(true)&&!dangNK();i++){await sl(1000);if(i%5===4)bao('chờ MISA kiểm tra dữ liệu xem trước — '+(i+1)+' giây…')}
 if(!nutNK(true)&&!dangNK()){sao('Nút Nhập khẩu bị khoá:\n'+vanBan().slice(0,1500)+'\n'+nutHien());await ketThuc(false,'Nút "Nhập khẩu" đang bị KHOÁ — xem bước xem trước dữ liệu trên MISA có dòng lỗi/không hợp lệ không. CHƯA nhập khẩu. Đã COPY nội dung trang.');return}
 // Bấm Nhập khẩu. "Đã ăn" CHỈ khi có bằng chứng thật: MISA hiện hộp đang nhập/kết quả, rời trang, hoặc trang GỬI lệnh nhập khẩu MỚI sau cú bấm mà không bị báo lỗi.
 // (Bản 2.0 nhận nhầm lệnh tải dữ liệu xem trước vừa chạy xong là lệnh nhập khẩu -> tưởng đã nhập, không bấm lại.) Bước 3 còn đang tải thì bấm không ăn -> chờ trang yên đã.
 const RE_KQ=/(nhập khẩu thành công|không thành công|thất bại|không hợp lệ|hoàn thành|hoàn tất)/i;
 const hopKq=()=>[...document.querySelectorAll('[role=dialog],.modal,[class*=dialog],[class*=popup],[class*=modal],[class*=toast]')].filter(e=>vis(e)&&RE_KQ.test((e.innerText||'').normalize('NFC'))).map(e=>(e.innerText||'').slice(0,300)).join('|');
 await doiMangYen(120000,'chờ MISA tải xong dữ liệu xem trước');
 await gui({loai:'ih-bam'});
 let tBam=0;const hopTruoc=hopKq(),lenh=()=>[...MANG.values()].filter(x=>tBam&&x.t0>=tBam&&x.nhap&&x.m!=='GET'),hong=x=>x.s!==undefined&&(x.s===0||x.s>=400||/success=false/i.test(x.tt||''));
 const chacAn=()=>dangNK()||(!!hopKq()&&hopKq()!==hopTruoc)||!location.pathname.startsWith(dich)||lenh().some(x=>!hong(x));
 let an=dangNK();
 for(let l=0;l<7&&!an;l++){
   if(l)await doiMangYen(60000,'chờ MISA tải xong');
   bao('bấm Nhập khẩu'+(l?' — lần '+(l+1):'')+'…');tBam=Date.now();await bamLuot(()=>nutNK(true),l,()=>!chacAn()&&!coHopHoi()&&!!nutNK(true)&&!biPhu(nutNK(true)));
   for(let yen=0,t=Date.now();Date.now()-t<180000;){      // yen: trang đứng yên (nút sáng, không hộp nào, không lệnh nào đang chờ)
     if(chacAn()){an=true;break}
     if(coHopHoi()){await xuLyHoi();yen=0;continue}
     const n=nutNK(true);if(!n||biPhu(n)||mangDangCho()){yen=0;if(Date.now()-t>3000)bao('MISA đang xử lý lệnh Nhập khẩu — đã chờ '+Math.round((Date.now()-t)/1000)+' giây…')}else if(++yen>=12)break;
     await sl(500)}
   const loi=lenh().filter(x=>hong(x)&&/success=false/i.test(x.tt||'')).pop();
   if(!an&&loi){await ketThuc(false,'MISA TỪ CHỐI nhập khẩu — CHƯA nhập hoá đơn nào. Lý do MISA trả về: '+(loi.tt.match(/(?:error|message)[^=;]*=([^;]+)/i)||['',loi.tt])[1]);return}}
 if(!an){sao('Không bấm được Nhập khẩu (tiện ích '+chrome.runtime.getManifest().version+'):\n'+nutHien());await ketThuc(false,'Không bấm được nút "Nhập khẩu" sau 7 lần — CHƯA nhập khẩu. Bạn bấm tay giúp trên trang MISA, rồi bấm "📋 Copy nhật ký import" trong phần mềm gửi người hỗ trợ.');return}
 // 5) theo dõi kết quả nhập khẩu (hàm giamSat, định nghĩa phía trên)
 await giamSat();
})();
