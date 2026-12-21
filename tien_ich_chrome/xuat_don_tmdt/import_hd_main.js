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
})();
