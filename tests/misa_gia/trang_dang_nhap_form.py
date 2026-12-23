# Trang đăng nhập MISA GIẢ chạy theo cách trang thật app3.meinvoice.vn (đọc ngày 23/12/2026): form POST tải lại CẢ TRANG, nút <input type=submit> bấm xong tự khoá,
# 0,1 giây sau trang gọi form.submit() (KHÔNG phát sự kiện submit); trang đăng nhập xoá JwtAuth; trang chủ "/" cấp JwtAuth xong mới vào được /v3.
# python3 trang_dang_nhap_form.py <tình huống> <cổng>. Tài khoản trong file là giả.
# form (bình thường), formcham (mỗi lần gửi máy chủ trả lời sau 9 giây), formsai (sai mật khẩu, lý do nằm ở thẻ ẩn), formsaikin (sai mật khẩu, không báo gì),
# formchamsai (sai mật khẩu, trả lời sau 9 giây, không báo gì),
# formda (mật khẩu đúng nhưng trang chủ đẩy ra đăng nhập lại), formjwt (trang chủ cần 7 giây mới cấp quyền; vào /v3 sớm thì bị đẩy ra)
import http.server,json,base64,sys,time,urllib.parse
CA=sys.argv[1];PORT=int(sys.argv[2]);ST={"nop":0,"tai_login":0,"kq":[],"log":[],"buoc":1,"vao":False,"v3":False,"da":0}
DUNG="Mk#1đúng"
def trang(buoc,loi=''):
    o=lambda i,t,l:f'<div class=mdc><input id={i} name={i} type={t} style="width:300px;height:30px"><label>{l}</label></div>'
    than=('<h3>Đăng nhập tài khoản MISA</h3>'+o('TaxCode','text','Mã số thuế hoặc CCCD chủ hộ')+o('UserName','text','Email hoặc số điện thoại')) if buoc==1 else \
        ('<h3>Chào mừng, NGƯỜI DÙNG</h3><p>Hãy nhập mật khẩu để tiếp tục làm việc với mã số thuế<br><b>0316267842</b></p><input type=hidden id=TaxCode name=TaxCode value=0316267842><input type=hidden id=UserName name=UserName value=ke.toan@vd.vn>'+o('Password','password','Mật khẩu'))
    return f'''<!doctype html><meta charset=utf-8><body><p>{'Trụ sở chính: Tầng 9, tòa nhà Technosoft. '*12}</p><form id=LoginForm method=post action="/login/1?ReturnUrl=%2F">{than}
<span class="field-validation-error text-danger" style="display:none">{loi}</span><input type=submit id=btnLogin value="{'Tiếp tục' if buoc==1 else 'Đăng nhập'}"></form>{'<a href="javascript:void 0">Quên mật khẩu?</a> <a href="/khac">Đăng nhập tài khoản khác</a>' if buoc==2 else ''}
<script>localStorage.removeItem('JwtAuth');(document.querySelector('#Password')||document.querySelector('#TaxCode')).focus();
btnLogin.onclick=()=>{{btnLogin.disabled=true;setTimeout(()=>{{if([...document.querySelectorAll('input')].some(e=>e.value===''))btnLogin.disabled=false;else HTMLFormElement.prototype.submit.call(LoginForm)}},100)}}</script>'''
CHU='''<!doctype html><meta charset=utf-8><body>Trang chủ MISA meInvoice — Mã số thuế: 0316267842<p>'''+'Bảng điều khiển hóa đơn '*40+'''<script>setTimeout(async()=>{await fetch('/capquyen',{method:'POST'});localStorage.setItem('JwtAuth','x')},%d)</script>'''
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def gui(s,b,ct='text/html; charset=utf-8',c=200,h={}):
        b=b.encode();s.send_response(c);s.send_header('Content-Type',ct);[s.send_header(k,v) for k,v in h.items()];s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    def di(s,u):s.gui('',c=302,h={'Location':u})
    def do_GET(s):
        p=s.path.split('?')[0]
        if p=='/api/import-hd/mot-lan':s.gui(json.dumps({"ten":"X.xlsx","b64":"UEs=","loai":"thuong","target":f"http://127.0.0.1:{PORT}/v3/hoa-don/nhap-khau/3","mau":"","dc":False,"mst":"0316267842","dn":{"mst":"0316267842","user":"ke.toan@vd.vn","pass":DUNG}}),'application/json')
        elif p=='/st':s.gui(json.dumps(ST),'application/json')
        elif p=='/khac':ST["buoc"]=1;s.di('/login/1?ReturnUrl=%2F')
        elif p=='/login/1':ST["tai_login"]+=1;s.gui(trang(ST["buoc"]))
        elif p=='/Account/Login':s.di('/login/1?ReturnUrl=%2F')
        elif p=='/':
            if ST["vao"] and CA=='formda':ST["vao"]=False;ST["da"]+=1
            s.gui(CHU%(7000 if CA=='formjwt' else 1500)) if ST["vao"] else s.di('/Account/Login?ReturnUrl=/')
        elif p.lower().startswith('/v3'):
            if ST["v3"]:s.gui('<meta charset=utf-8><body>Mã số thuế: 0316267842<p>'+'dòng hóa đơn '*60)
            else:
                if CA=='formjwt':ST["vao"]=False
                s.di('/')
        else:s.gui('',c=404)
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length'])).decode();p=s.path.split('?')[0]
        if p=='/login/1':
            d=dict(urllib.parse.parse_qsl(b));time.sleep(9 if CA in('formcham','formchamsai') else .4)
            if 'Password' not in d:ST["buoc"]=2;s.gui(trang(2));return
            ST["nop"]+=1
            if CA not in('formsai','formsaikin','formchamsai') and d['Password']==DUNG:ST["vao"]=True;s.di('/')
            else:ST["tai_login"]+=1;s.gui(trang(2,'Mật khẩu chưa khớp với tài khoản' if CA=='formsai' else ''))
        elif p=='/capquyen':ST["v3"]=ST["vao"];s.gui('{}','application/json')
        else:
            j=json.loads(b);ST["log"].extend(j["dong"]) if p.endswith('/nhat-ky') else ST["kq"].append(j.get("msg",""));s.gui('{}','application/json')
http.server.ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
