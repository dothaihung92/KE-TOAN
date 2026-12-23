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
 // Ghi nhận lệnh trang gửi lên máy chủ MISA (chỉ phương thức + đường dẫn + mã trả về, KHÔNG đọc nội dung): biết chắc cú bấm Nhập khẩu đã ăn hay chưa
 const bao=(m,u,s)=>{try{const x=new URL(u,location.href);if(/^(GET|HEAD|OPTIONS)$/i.test(m))return;document.dispatchEvent(new CustomEvent('ketoan-ih-mang',{detail:m.toUpperCase()+' '+x.host+x.pathname+' '+s}))}catch(_){}};
 const mo=XMLHttpRequest.prototype.open,gu=XMLHttpRequest.prototype.send;
 XMLHttpRequest.prototype.open=function(m,u){this.__ih=[String(m),String(u)];return mo.apply(this,arguments)};
 XMLHttpRequest.prototype.send=function(){const i=this.__ih;if(i){bao(i[0],i[1],'gửi');this.addEventListener('loadend',()=>bao(i[0],i[1],this.status))}return gu.apply(this,arguments)};
 const f0=window.fetch;window.fetch=function(a,o){const u=a&&a.url||String(a),m=(o&&o.method)||(a&&a.method)||'GET';bao(m,u,'gửi');const r=f0.apply(this,arguments);r.then(x=>bao(m,u,x.status),()=>bao(m,u,'rớt'));return r};
})();
