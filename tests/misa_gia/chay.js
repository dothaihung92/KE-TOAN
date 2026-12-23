// Chạy: node tests/misa_gia/chay.js <thư mục tiện ích> <tình huống> <cổng> [nhãn]   (cần Playwright + Chromium). ĐẠT = nhập khẩu đúng 1 lần. Thêm LOG=1 để xem nhật ký.
// Mở Chromium TRỰC TIẾP, không qua Playwright: Playwright tự giữ mọi trang ở trạng thái "đang mở" nên không lộ lỗi khi Chrome bị che.
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs');const [,,goc,ca,port,nhan='mới']=process.argv;
(async()=>{const tam=fs.mkdtempSync(require('os').tmpdir()+'/misa_'),ext=tam+'/ext',cdp=+port+20000,ngu=ms=>new Promise(r=>setTimeout(r,ms));fs.cpSync(goc,ext,{recursive:true});
 fs.writeFileSync(ext+'/manifest.json',fs.readFileSync(ext+'/manifest.json','utf8').replaceAll('https://*.meinvoice.vn/*','http://127.0.0.1/*'));
 const sv=spawn('python3',[__dirname+'/trang_nhap_khau.py',ca,port]);await ngu(900);const t0=Date.now();
 const c=spawn(chromium.executablePath(),['--headless=new','--no-sandbox','--no-first-run','--remote-debugging-port='+cdp,'--user-data-dir='+tam+'/prof','--window-size=1100,690','--disable-extensions-except='+ext,'--load-extension='+ext,'about:blank'],{stdio:'ignore'});
 let ok=0;for(let i=0;i<40&&!ok;i++){await ngu(300);ok=await fetch(`http://127.0.0.1:${cdp}/json/version`).then(()=>1,()=>0)}await ngu(1200);
 const mo=u=>fetch(`http://127.0.0.1:${cdp}/json/new?${encodeURIComponent(u)}`,{method:'PUT'});
 await mo(`http://127.0.0.1:${port}/v3/hoa-don/nhap-khau/3#ketoan-import=thuong&kt=abc&p=${port}`);if(ca.startsWith('che')){const t=await(await mo('about:blank#che')).json();await fetch(`http://127.0.0.1:${cdp}/json/activate/${t.id}`)}      // thẻ khác nằm trên = trang MISA bị che
 let st={kq:[]};while(Date.now()-t0<(+process.env.HAN||(ca==='dc'||ca==='hut'?80000:53000))){await ngu(1000);st=await(await fetch(`http://127.0.0.1:${port}/st`)).json();if(st.kq.length)break}
 console.log(`${(ca==='tuchoi'?st.kq[0]&&/TỪ CHỐI.*chưa được duyệt/.test(st.kq[0].msg)&&st.nk===0:st.kq[0]&&st.kq[0].ok&&st.nk===1)?'ĐẠT ':'HỎNG'} [${nhan}] ${ca.padEnd(6)} ${Math.round((Date.now()-t0)/1000)}s, nhập khẩu ${st.nk} lần | ${(st.kq[0]||{}).msg||'KHÔNG có kết quả (treo)'}${(st.log||[]).some(x=>/BỊ CHE|đang bị che/.test(x))?' | có bị che':''}`);
 if(process.env.LOG)console.log('   trang thấy: '+(st.vet||[]).join(' ; ')+(process.env.LOG>1?'\n'+(st.log||[]).join('\n'):''));c.kill('SIGKILL');sv.kill();await ngu(500);fs.rmSync(tam,{recursive:true,force:true});process.exit()})();
