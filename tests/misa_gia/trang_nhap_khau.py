# Trang nhập khẩu MISA GIẢ để thử tiện ích import_hd.js: thuong | hut (hụt vài lần bấm) | that (chỉ nhận chuột thật) | chat (bong bóng chat che nút) | cat (nút bị cắt mép dưới) | cham | khoa | hop | dc | che (Chrome bị cửa sổ khác che) | nkhut (bấm Nhập khẩu lần đầu: nút khoá 1,5 giây rồi sáng lại, không nhập) | tai3 (vào bước 3 còn đang tải xem trước bằng lệnh /import/preview, bấm sớm bị bỏ qua — ca thật 23/12) | tuchoi (MISA trả lỗi khi nhập)
import http.server,json,base64,sys
CA=sys.argv[1]; PORT=int(sys.argv[2]); ST={"nk":0,"kq":[]}
DC=CA.startswith('dc')
PAGE=r'''<!doctype html><meta charset=utf-8><style>body{margin:0;font:14px Arial}#nd{height:calc(100vh - 110px);overflow:auto;padding:10px}#ft{position:fixed;left:0;right:0;bottom:@DAY;height:40px;text-align:right;padding-right:10px}#ft button{height:34px;width:90px}
.phu{position:fixed;inset:0;background:#0005;display:none;z-index:50}.hop{position:absolute;left:30%;top:30%;background:#fff;padding:20px}#chat{position:fixed;right:20px;bottom:0;width:70px;height:60px;background:#0a07;z-index:40;display:none}</style>
<div>Mã số thuế: 0316267842</div><div id=nd></div><div id=ft><button id=kt class="btn btn-item btn-item-validate btn-next" style="display:none;width:130px">Kiểm tra dữ liệu</button> <button id=n>Tiếp theo</button></div><div id=chat></div>
<div class=phu id=tai><div class=hop>Đang tải...</div></div><div class=phu id=h1><div class=hop><b>Nhập khẩu hóa đơn điều chỉnh</b><p>Bạn có muốn tiếp tục nhập khẩu không?</p><button>Hủy bỏ</button> <button class=css></button></div></div><style>.css::after{content:"Tiếp tục nhập khẩu"}</style>
<div class=phu id=h2><div class=hop><b>Nhập khẩu hóa đơn</b><p>Cột đang được ghép.</p><p>Bạn có muốn tiếp tục không?</p><button id=kh>Không</button> <button id=co>Có</button></div></div>
<script>const CA='@CA',$=i=>document.getElementById(i);let b=1,tep=0,dc=0,okdc=0,okh=CA!=='hop'&&CA!=='dc',boqua=CA==='hut'?{2:3,3:1}:{},ban=0;const cham=CA==='cham'?6000:700;
if(CA==='chat')$('chat').style.display='block';
function ve(){$('nd').className='i-step step-'+b;$('n').className='btn btn-primary blue btn-item ml-8 '+(b==3?'btn-import':'btn-next');$('kt').style.display=b==3?'':'none';$('nd').innerHTML=b==1?'<div>Chọn mẫu hóa đơn muốn nhập khẩu</div><div class=combo>1C26TSG - Hóa đơn GTGT</div><div>Trạng thái hóa đơn cần nhập khẩu</div><span>Hóa đơn mới</span> <span id=rd>Hóa đơn điều chỉnh</span><div><button id=ch>Chọn tệp dữ liệu</button></div>'+(tep?'<div>Chọn Sheet chứa dữ liệu</div>':''):b==2?'<table><tr><td>Cột thông tin trên MISA meInvoice<td>Cột thông tin trên tệp dữ liệu</table>'+'<p>dòng cột</p>'.repeat(40):'<p>Dòng số 1 dữ liệu xem trước</p>'.repeat(20);
 $('n').textContent=b==3?'Nhập khẩu':'Tiếp theo';$('n').disabled=b==1&&!tep||b==3&&ban;
 if($('rd'))$('rd').onclick=()=>{dc=1;$('h1').style.display='block'};if($('ch'))$('ch').onclick=()=>{const i=document.createElement('input');i.type='file';i.onchange=()=>{tep=1;ve()};i.click()}}
function sang(){$('tai').style.display='block';setTimeout(()=>{$('tai').style.display='none';b++;if(b==3&&CA==='tai3'){window.dangTai=1;fetch('/api/import/preview',{method:'POST',body:'{}'}).then(()=>dangTai=0)}if(b==3&&CA==='khoa'){ban=1;setTimeout(()=>{ban=0;ve()},9000)}ve()},cham)}
document.addEventListener('visibilitychange',()=>fetch('/vet',{method:'POST',body:JSON.stringify({buoc:1,v:document.visibilityState})}));fetch('/vet',{method:'POST',body:JSON.stringify({buoc:1,v:document.visibilityState})});
$('n').onclick=e=>{fetch('/vet',{method:'POST',body:JSON.stringify({buoc:1,v:'bấm '+$('n').textContent+' thật='+e.isTrusted+' '+document.visibilityState})});if((CA==='that'||CA==='che'||CA==='chat'||CA==='cat')&&!e.isTrusted)return;if(boqua[b]>0){boqua[b]--;return}if(b==1&&dc&&!okdc){$('h1').style.display='block';return}if(b==2&&!okh){$('h2').style.display='block';$('kh').focus();return}
 if(b<3)return sang();if(CA==='nkhut'&&!window.lan1){window.lan1=1;$('n').disabled=true;setTimeout(()=>$('n').disabled=false,1500);return}if(window.dangTai)return;if(CA==='tuchoi'){fetch('/api/import/save',{method:'POST',body:'{}'});return}fetch('/api/import/nk',{method:'POST',body:'{}'});$('nd').innerHTML='<div role=dialog>Đang thực hiện nhập khẩu hóa đơn</div>';$('n').disabled=true;setTimeout(()=>$('nd').innerHTML='<div role=dialog>Nhập khẩu thành công 5 hóa đơn</div>',4000)};
addEventListener('keydown',e=>{if(e.key==='Escape'&&$('h1').style.display==='block'){$('h1').style.display='none';if(b==1&&tep){okdc=1;sang()}}if(e.key==='Enter'&&$('h2').style.display==='block'){e.preventDefault();$('h2').style.display='none';okh=1;sang()}});ve()</script>'''.replace('@CA',CA).replace('@DAY','-24px' if CA=='cat' else '6px')
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def gui(s,b,ct='text/html; charset=utf-8',c=200):
        b=b.encode();s.send_response(c);s.send_header('Content-Type',ct);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if s.path.startswith('/api/import-hd/mot-lan'): s.gui(json.dumps({"ten":"X.xlsx","b64":base64.b64encode(b'PK').decode(),"loai":"thuong","target":f"http://127.0.0.1:{PORT}/v3/hoa-don/nhap-khau/3","mau":"","dc":DC,"mst":"0316267842","dn":None}),'application/json')
        elif s.path=='/st': s.gui(json.dumps(ST),'application/json')
        elif s.path.startswith('/v3'): s.gui(PAGE)
        else: s.gui('',c=404)
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers['Content-Length'])) or '{}')
        if s.path=='/api/import/preview':
            import time; time.sleep(7)
        elif s.path=='/api/import/save': return s.gui('{"Success":false,"ErrorMessage":"Mẫu hóa đơn chưa được duyệt","Data":[{"ten":"KHACH BI MAT"}]}','application/json')
        elif s.path=='/api/import/nk': ST["nk"]+=1
        elif s.path=='/vet': ST.setdefault("vet",[]).append(b["v"])
        elif s.path.endswith('/nhat-ky'): ST.setdefault("log",[]).extend(b["dong"])
        elif not b.get("buoc"): ST["kq"].append(b)
        s.gui('{}','application/json')
http.server.ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
