# Trang đăng nhập MISA GIẢ (2 bước) để thử tiện ích: python3 trang_dang_nhap.py <tình huống> <cổng>. Tài khoản trong file là giả.
# dung, submit, that (chỉ nhận chuột/phím thật), sai, otp, nho_khac, nho_dung, chet, khong (chưa lưu tài khoản),
# velai (trang vẽ lại form 3 lần khi khởi động), xoatrang (giá trị gõ giả lập bị bỏ, bấm Tiếp tục thì form trắng lại), tailai (bấm trước khi trang sẵn sàng thì tải lại trang), tailai2 (như tailai nhưng 9 giây mới sẵn sàng),
# mkgia (có thêm ô mật khẩu ẨN đứng trước ô thật), mkchu (ô thật là type=text che bằng CSS, ô type=password là ô ẩn), anuser (có ô tên đăng nhập ẨN, điền vào đó thì trang xoá mật khẩu),
# nhothat (MISA nhớ tài khoản, chỉ nhận chữ gõ thật, bấm khi trống thì viền đỏ), mkla (sai mật khẩu, lệnh đăng nhập đi qua địa chỉ không có chữ login),
# mktoast (sai mật khẩu, trả lời sau 9 giây, chữ báo lạ hiện 0,9 giây rồi mất, ô trắng lại), mkkin (sai mật khẩu, không hiện gì, ô trắng lại), mkform (sai mật khẩu, trang tự tải lại), mkxoa (ô mật khẩu bị xoá liên tục, không gửi được),
# cham (máy chủ trả lời bước 1 sau 9 giây), chamb2 (máy chủ trả lời mật khẩu sau 9 giây), b1sai (MISA báo tài khoản không hợp lệ ở bước 1)
import http.server,json,base64,sys,time
CA=sys.argv[1]; PORT=int(sys.argv[2]); ST={"vao":False,"nop":0,"tai_login":0,"kq":[]}
NHO={'nho_khac':'0307293740','nho_dung':'0316267842','nhothat':'0316267842','mkla':'0316267842'}.get(CA,'')
LOGIN='''<!doctype html><meta charset=utf-8><body><h1>Phần mềm hóa đơn điện tử MISA meInvoice</h1><p>'''+'Trụ sở chính: Tầng 9, tòa nhà Technosoft, phố Duy Tân. '*12+'''</p><div id=f></div>
<script>const V={},$=i=>document.getElementById(i);let nho='@NHO';const O=(id,ty,l)=>'<div class=g><div class=fl>'+l+'</div><input id='+id+' type='+ty+'></div>';
function noi(){for(const i of ['a','b','m'])if($(i))$(i).addEventListener('input',x=>{if(('@CA'==='that'||'@CA'==='xoatrang'||'@CA'==='nhothat')&&!x.isTrusted)return;V[i]=x.target.value})}
function kieu(){const n=$('n');if('@CA'==='submit'){const t=n.innerText,s=document.createElement('input');s.type='submit';s.id='n';s.value=t;n.replaceWith(s)}
 if('@CA'==='that'||'@CA'==='chet')n.addEventListener('click',x=>{if('@CA'==='chet'||!x.isTrusted)x.stopImmediatePropagation()},true)}
function b1(){$('f').innerHTML='<h3>Đăng nhập tài khoản MISA</h3>'+O('a','text','Mã số thuế hoặc CCCD chủ hộ')+O('b','text','Email hoặc số điện thoại')+'<button id=n>Tiếp tục</button>';noi();kieu();$('n').onclick=async()=>{if('@CA'==='xoatrang'&&(!V.a||!V.b)){b1();return}if(!V.a||!V.b)return;await fetch('/login/b1',{method:'POST',body:'{}'});if('@CA'==='b1sai'){if(!$('e1'))$('f').insertAdjacentHTML('beforeend','<div id=e1>Mã số thuế hoặc email không hợp lệ</div>');return}b2(V.a)}}
function b2(mst){$('f').innerHTML='<h3>Chào mừng, NGƯỜI DÙNG</h3><p>Hãy nhập mật khẩu để tiếp tục làm việc với mã số thuế<br><b>'+mst+'</b></p>'+('@CA'==='otp'?O('o','text','Mã xác thực OTP'):'@CA'==='mkgia'?'<input type=password name=password tabindex=-1 style="position:absolute;opacity:0;width:200px;height:20px">'+O('m','password','Mật khẩu'):'@CA'==='mkchu'?'<input type=password style="position:absolute;opacity:0;width:200px;height:20px">'+O('m','text','Mật khẩu').replace('type=text','type=text style="-webkit-text-security:disc"'):'@CA'==='anuser'?'<input id=u name=username type=text style="position:absolute;opacity:0;width:200px;height:20px">'+O('m','password','Mật khẩu'):O('m','password','Mật khẩu'))+'<button id=n>Đăng nhập</button> <a id=k href="javascript:void 0">Quên mật khẩu?</a> <a id=kh href="javascript:void 0">Đăng nhập tài khoản khác</a><div id=e></div>';noi();kieu();
 if($('u'))$('u').addEventListener('input',()=>{$('m').value='';delete V.m});
 $('kh').onclick=()=>{delete V.a;delete V.b;setTimeout(b1,400)};
 $('n').onclick=async()=>{if(!V.m){$('m').value='';$('m').style.border='1px solid red';return}const r=await(await fetch('@CA'==='mkla'?'/api/v3/nguoidung/ktra':'/login/nop',{method:'POST',body:JSON.stringify(V)})).json();if(r.ok)location.href='/v3/hoa-don';else if('@CA'==='mktoast'||'@CA'==='mkkin'||'@CA'==='mkla'){$('m').value='';delete V.m;if('@CA'==='mktoast'){$('e').innerText='Đăng nhập chưa thành công, xin thử lại';setTimeout(()=>$('e').innerText='',900)}}else if('@CA'==='mkform')location.reload();else $('e').innerText='Tên đăng nhập hoặc mật khẩu không chính xác'};if('@CA'==='mkxoa')setInterval(()=>{if($('m')){$('m').value='';delete V.m}},400)}
nho?b2(nho):b1();
if('@CA'==='velai'){for(const g of [900,2600,4300])setTimeout(()=>{if($('a')){for(const k in V)delete V[k];b1()}},g)}
if('@CA'.startsWith('tailai')){let sang=false;setTimeout(()=>sang=true,'@CA'==='tailai2'?9000:2500);if('@CA'==='tailai2')document.addEventListener('keydown',x=>{if(x.key==='Enter'&&!sang)location.reload()},true);document.addEventListener('click',x=>{if(x.target.id==='n'&&!sang){x.stopImmediatePropagation();location.reload()}},true)}</script>'''.replace('@CA',CA).replace('@NHO',NHO)
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def gui(s,b,ct='text/html; charset=utf-8',c=200,h={}):
        b=b.encode();s.send_response(c);s.send_header('Content-Type',ct);[s.send_header(k,v) for k,v in h.items()];s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s):
        p=s.path
        if p.startswith('/api/import-hd/mot-lan'):
            s.gui(json.dumps({"ten":"X.xlsx","b64":base64.b64encode(b'PK').decode(),"loai":"thuong","target":f"http://127.0.0.1:{PORT}/v3/hoa-don/nhap-khau/3","mau":"","dc":False,"mst":"0316267842","dn":None if CA=='khong' else {"mst":"0316267842","user":"ke.toan@vd.vn","pass":"Mk#1đúng"}}),'application/json')
        elif p=='/st': s.gui(json.dumps(ST),'application/json')
        elif p.startswith('/login'): ST["tai_login"]+=1; s.gui(LOGIN)
        elif p.startswith('/v3') or p.startswith('/V3'):
            if not ST["vao"]: s.gui('',c=302,h={'Location':'/login/1?ReturnUrl=%2F'})
            else: s.gui('<meta charset=utf-8><body>Mã số thuế: 0316267842<p>'+'dòng hóa đơn '*60)
        else: s.gui('',c=404)
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        if s.path=='/login/b1': ST['b1']=ST.get('b1',0)+1; time.sleep(9 if CA=='cham' else .5); s.gui('{}','application/json'); return
        if s.path in('/login/nop','/api/v3/nguoidung/ktra'): ST["nop"]+=1; time.sleep(9 if CA in('chamb2','mktoast') else 0); ok=CA not in('sai','mkla','mktoast','mkkin','mkform','otp','chet','khong') and b=={"a":"0316267842","b":"ke.toan@vd.vn","m":"Mk#1đúng"}; ST["vao"]=ok; s.gui(json.dumps({"ok":ok,"Success":ok,"UserMessage":"" if ok else "MK_SAI_TU_MAY_CHU","AccessToken":"TOKENBIMAT"}),'application/json')
        elif s.path.endswith("/nhat-ky"): ST.setdefault("log",[]).extend(b["dong"])
        else: ST["kq"].append(b.get("msg",""))
        if s.path not in('/login/nop','/api/v3/nguoidung/ktra'): s.gui('{}','application/json')
http.server.ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
