// Chạy TRONG trang MISA (world MAIN): MISA có thể tạo ô <input type=file> tại lúc bấm "Chọn tệp dữ liệu" rồi gọi .click() -> hộp chọn tệp của Windows hiện ra.
// Khi tiện ích bật chế độ nhận (sự kiện ketoan-ih-bat): chặn hộp chọn tệp, giữ lại ô input đó; khi có sự kiện ketoan-ih-dat thì nhét tệp vào ô như người dùng đã chọn.
(()=>{
 let ultimo=null,bat=false;
 const goc=HTMLInputElement.prototype.click;
 HTMLInputElement.prototype.click=function(){if(bat&&this.type==='file'){ultimo=this;return}return goc.apply(this,arguments)};
 document.addEventListener('ketoan-ih-bat',e=>{bat=!!(e.detail)});
 document.addEventListener('ketoan-ih-dat',e=>{
  let kq='khong';
  try{const d=e.detail||{};const o=ultimo&&document.contains(ultimo)?ultimo:(ultimo||document.querySelector('input[type=file]'));
    if(o){const bin=atob(d.b64),u8=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);
      const dt=new DataTransfer();dt.items.add(new File([u8],d.ten,{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',lastModified:Date.now()}));
      o.files=dt.files;o.dispatchEvent(new Event('input',{bubbles:true}));o.dispatchEvent(new Event('change',{bubbles:true}));kq='ok'}}
  catch(x){kq='loi:'+(x&&x.message||x)}
  document.documentElement.setAttribute('data-ih-dat',kq)});
 // Ghi nhận lệnh trang gửi lên máy chủ MISA: mỗi lệnh 1 số thứ tự để biết lệnh nào gửi SAU cú bấm và lệnh nào còn đang chờ.
 // Chỉ lấy phương thức + đường dẫn + mã trả về; riêng lệnh nhập khẩu lấy thêm vài trường trạng thái (Success/ErrorMessage…), KHÔNG lấy dữ liệu hoá đơn.
 let so=0;
 const bao=d=>{try{document.dispatchEvent(new CustomEvent('ketoan-ih-mang',{detail:JSON.stringify(d)}))}catch(_){}};
 const dau=(m,u)=>{try{const x=new URL(u,location.href);if(!/^http/.test(x.protocol))return null;const d={id:++so,m:String(m||'GET').toUpperCase(),u:x.host+x.pathname};bao(Object.assign({k:'gui'},d));return d}catch(_){return null}};
 const laNhap=d=>/import|nhap-?khau/i.test(d.u)&&d.m!=='GET';
 const laDn=d=>/login|sign-?in|auth|account|password/i.test(d.u)&&d.m!=='GET';      // lệnh đăng nhập: chỉ lấy trường Success/Error/Message/Status, KHÔNG lấy mã/token
 const canTT=d=>laNhap(d)||laDn(d);
 const tomTat=(t,dn)=>{try{const o=JSON.parse(t),kq=[];const lay=(x,sau)=>{if(!x||typeof x!=='object'||Array.isArray(x)||sau>1)return;for(const [k,v] of Object.entries(x)){if(v!==null&&typeof v==='object')lay(v,sau+1);else if((dn?/success|error|message|status/i:/success|error|message|code|status/i).test(k)&&!/token|secret|password/i.test(k)&&v!==null&&v!=='')kq.push(k+'='+String(v).slice(0,150))}};lay(o,0);return kq.slice(0,6).join('; ')}catch(_){return ''}};
 const cuoi=(d,s,t)=>d&&bao(Object.assign({k:'xong',s,t:t&&canTT(d)?tomTat(t,laDn(d)):''},d));
 // trang đăng nhập MISA gửi bằng form.submit() (tải lại cả trang) — kiểu này KHÔNG phát sự kiện submit, phải báo riêng cho tiện ích
 const fs=HTMLFormElement.prototype.submit;HTMLFormElement.prototype.submit=function(){try{document.dispatchEvent(new CustomEvent('ketoan-ih-form'))}catch(_){}return fs.apply(this,arguments)};
 const mo=XMLHttpRequest.prototype.open,gu=XMLHttpRequest.prototype.send;
 XMLHttpRequest.prototype.open=function(m,u){this.__ih=[m,u];return mo.apply(this,arguments)};
 XMLHttpRequest.prototype.send=function(){const i=this.__ih,d=i&&dau(i[0],String(i[1]));if(d)this.addEventListener('loadend',()=>{let t='';try{if(canTT(d))t=this.responseType===''||this.responseType==='text'?this.responseText:this.responseType==='json'?JSON.stringify(this.response):''}catch(_){}cuoi(d,this.status,t)});return gu.apply(this,arguments)};
 const f0=window.fetch;window.fetch=function(a,o){const d=dau((o&&o.method)||(a&&a.method)||'GET',a&&a.url||String(a)),r=f0.apply(this,arguments);if(d)r.then(x=>{if(canTT(d))x.clone().text().then(t=>cuoi(d,x.status,t),()=>cuoi(d,x.status));else cuoi(d,x.status)},()=>cuoi(d,0));return r};
})();
