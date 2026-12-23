// Chạy: node tests/misa_gia/chay.js tien_ich_chrome/xuat_don_tmdt <tình huống> <cổng>   (cần Playwright + Chromium). ĐẠT = nhập khẩu đúng 1 lần.
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs');const [,,goc,ca,port,nhan='mới']=process.argv;
(async()=>{const tam=fs.mkdtempSync(require('os').tmpdir()+'/misa_'),ext=tam+'/ext',pf=tam+'/prof';fs.cpSync(goc,ext,{recursive:true});fs.writeFileSync(ext+'/manifest.json',fs.readFileSync(ext+'/manifest.json','utf8').replaceAll('https://*.meinvoice.vn/*','http://127.0.0.1/*'));
 const sv=spawn('python3',[__dirname+'/trang_nhap_khau.py',ca,port]);await new Promise(r=>setTimeout(r,900));const t0=Date.now();
 const ctx=await chromium.launchPersistentContext(pf,{headless:false,viewport:{width:1100,height:600},args:['--headless=new','--disable-extensions-except='+ext,'--load-extension='+ext,'--no-sandbox']});
 const p=await ctx.newPage();await p.goto(`http://127.0.0.1:${port}/v3/hoa-don/nhap-khau/3#ketoan-import=thuong&kt=abc&p=${port}`);let st={};
 while(Date.now()-t0<(ca==='dc'?80000:52000)){await p.waitForTimeout(1000);st=await(await fetch(`http://127.0.0.1:${port}/st`)).json();if(st.kq.length)break}
 const bn=await p.evaluate(()=>(document.getElementById('ketoan-ih')||{}).textContent).catch(()=>'');
 console.log(`${st.kq[0]&&st.kq[0].ok&&st.nk===1?'ĐẠT ':'HỎNG'} [${nhan}] ${ca.padEnd(5)} ${Math.round((Date.now()-t0)/1000)}s, nhập khẩu ${st.nk} lần | ${(st.kq[0]||{}).msg||bn}`);
 await ctx.close();sv.kill();fs.rmSync(tam,{recursive:true})})();
