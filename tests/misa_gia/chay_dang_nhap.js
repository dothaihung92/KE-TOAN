// Thử tự đăng nhập MISA trên trang GIẢ: node tests/misa_gia/chay_dang_nhap.js <thư mục tiện ích> <tình huống> <cổng>   (GAN=mat|khong: thử khi mất quyền điều khiển; LOG=1 in nhật ký; HAN=<giây> giới hạn)
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const [,,goc,ca,port]=process.argv,CHO={form:'vao',formcham:'vao',formjwt:'vao',formsai:'dung',formsaikin:'dung',formda:'dung',formchamsai:'dung',dung:'vao',submit:'vao',that:'vao',nho_khac:'vao',nho_dung:'vao',velai:'vao',xoatrang:'vao',tailai:'vao',tailai2:'vao',cham:'vao',chamb2:'vao',sai:'dung',otp:'dung',chet:'dung',b1sai:'dung',khong:'dung',mktoast:'dung',mkkin:'dung',mkform:'dung',mkxoa:'dung',nhothat:'vao',mkgia:'vao',mkchu:'vao',anuser:'vao',mkla:'dung'};
(async()=>{const tam=fs.mkdtempSync(path.join(os.tmpdir(),'misadn_')),ext=tam+'/ext';fs.cpSync(goc,ext,{recursive:true});
 fs.writeFileSync(ext+'/manifest.json',fs.readFileSync(ext+'/manifest.json','utf8').replaceAll('https://*.meinvoice.vn/*','http://127.0.0.1/*'));
 // GAN=mat: phần nền quên là đã gắn điều khiển (khởi động lại); GAN=khong: Chrome không cho gắn điều khiển
 // NEN=<tệp>: chạy với phần nền CŨ (Chrome giữ phần nền cũ sau khi cập nhật) -> phải báo rõ, không được im lặng
 if(process.env.NEN)fs.copyFileSync(process.env.NEN,ext+'/nen2.js');
 if(process.env.GAN){const f=ext+'/nen2.js',x=fs.readFileSync(f,'utf8');fs.writeFileSync(f,process.env.GAN==='khong'?x.replaceAll('chrome.debugger.attach(t','(async()=>{throw new Error("khong cho gan")})(t'):x.replace('chrome.runtime.onMessage.addListener(','setInterval(()=>GAN.clear(),700);chrome.runtime.onMessage.addListener('))}
 const sv=spawn('python3',[path.join(__dirname,/^form/.test(ca)?'trang_dang_nhap_form.py':'trang_dang_nhap.py'),ca,port]);await new Promise(r=>setTimeout(r,900));
 const ctx=await chromium.launchPersistentContext(tam+'/prof',{headless:false,args:['--headless=new','--disable-extensions-except='+ext,'--load-extension='+ext,'--no-sandbox']});
 const p=await ctx.newPage(),t0=Date.now();await p.goto(`http://127.0.0.1:${port}/V3#ketoan-import=thuong&kt=abc&p=${port}`);
 let t='',vao=false,dung=false;const han=(+process.env.HAN||80)*1000;
 while(Date.now()-t0<han){await p.waitForTimeout(500);t=await p.evaluate(()=>location.pathname+' | '+((document.getElementById('ketoan-ih')||{}).textContent||'')).catch(()=>'');if(/nhap-khau/.test(t)){vao=true;break}if(/Hãy ĐĂNG NHẬP|PHẦN NỀN CŨ/.test(t)){dung=true;break}}
 if(process.env.ANH)await p.screenshot({path:process.env.ANH});
 const st=await(await fetch(`http://127.0.0.1:${port}/st`)).json();await p.waitForTimeout(1800);const st2=await(await fetch(`http://127.0.0.1:${port}/st`)).json();
 const lo=/Mk#1|TOKENBIMAT/.test(JSON.stringify(st2)),dat=(process.env.NEN?/PHẦN NỀN CŨ/.test(t)&&/PHẦN NỀN CŨ/.test(JSON.stringify(st.kq)):CHO[ca]==='vao'?vao:dung)&&!lo&&st.nop<=(ca==='sai'?1:/^(mk(toast|kin|form|la)|formsaikin|formda|formchamsai)$/.test(ca)?2:ca in{mkxoa:1,otp:1,chet:1,khong:1,b1sai:1}?0:1);
 if(process.env.LOG)console.log((st2.log||[]).join('\n'));
 console.log(`${dat?'ĐẠT':'HỎNG'} [${ca}] ${Math.round((Date.now()-t0)/1000)}s | nộp mật khẩu ${st.nop} lần | tải trang ${st.tai_login} | lộ mật khẩu: ${lo}\n   ${t}`);
 await ctx.close();sv.kill();fs.rmSync(tam,{recursive:true,force:true});process.exit(dat?0:1)})();
