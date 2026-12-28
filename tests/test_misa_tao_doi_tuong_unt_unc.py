# Nút "➕ Tạo đối tượng còn thiếu trong MISA" ở hộp thoại Import UNT/UNC: chỉ thêm đối tượng thật sự thiếu. Dữ liệu giả, CSDL giả.
import ast, datetime, os, re

src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'server.py'), encoding='utf-8').read()
can = {'_chuan_ten_ncc', '_misa_khncc_chuan_mst', '_misa_khncc_dinh_dang_mst', '_la_mst_that', '_misa_tao_doi_tuong'}
ham = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name in can]
assert {n.name for n in ham} == can


class Cur:
    def __init__(self):
        self.co = [('NCC01', '0300000001', 'CÔNG TY ĐÃ CÓ'), ('KH-CU', None, 'Công ty TNHH Quảng Cáo Minh Vũ')]
        self.them = []

    def execute(self, sql, *tham_so):
        if sql.startswith('INSERT'):
            self.them.append(tham_so)
        return self

    def fetchall(self):
        return self.co


class Conn:
    def __init__(self):
        self.cur, self.da_commit = Cur(), False

    def cursor(self): return self.cur
    def commit(self): self.da_commit = True
    def rollback(self): pass
    def close(self): pass


conn = Conn()
ns = {'re': re, 'datetime': datetime, '_misa_sql_connect': lambda cid, database: conn,
      '_misa_branch_id': lambda cur: 'CN', 'HTTPException': Exception}
exec(compile(ast.Module(body=ham, type_ignores=[]), 'server', 'exec'), ns)
kq = ns['_misa_tao_doi_tuong'](1, 'db', [
    {'mst': '0312345678', 'ten': 'CÔNG TY MỚI'},
    {'mst': '0300951119025', 'ten': 'ĐIỆN LỰC CHI NHÁNH'},
    {'mst': '0312345678', 'ten': 'CÔNG TY MỚI'},                          # lặp trong cùng lượt
    {'mst': '030-000-0001', 'ten': 'TÊN KHÁC'},                           # MST đã có
    {'mst': '0399999999', 'ten': 'CÔNG TY TNHH QUẢNG CÁO MINH VŨ'},       # trùng tên -> không tạo bản thứ 2
    {'mst': '', 'ten': 'THIẾU MST'},
])
assert kq['so_them'] == 2 and conn.da_commit and len(conn.cur.them) == 2, kq
assert conn.cur.them[0][1:4] == ('0312345678', 'CÔNG TY MỚI', '0312345678')
assert conn.cur.them[1][1] == conn.cur.them[1][3] == '0300951119-025'
assert [x['da_them'] for x in kq['danh_sach']] == [True, True, False, False, False, False]
print('PASS: tạo đối tượng còn thiếu — không tạo trùng MST/tên, MST chi nhánh giữ dấu gạch')
