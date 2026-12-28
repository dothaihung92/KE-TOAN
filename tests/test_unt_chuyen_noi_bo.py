# Import UNT/UNC thẳng vào MISA: chuyển tiền giữa 2 TK ngân hàng của mình phải được ghi (vào sổ CẢ 2 TK) và không ghi lần 2. CSDL giả.
import os
_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# dùng lại khung CSDL giả của test_unt_unc_ledger.py
_khung = open(os.path.join(_R, 'tests', 'test_unt_unc_ledger.py'), encoding='utf-8').read().split('\ncur = FakeCursor()')[0]
exec(_khung)
for _n in ('_misa_chon_tk_ngan_hang', '_misa_tk_fallback'):
    exec(extract_fn(_n), ns)


class Cur(FakeCursor):
    def __init__(self, co_san=()):
        super().__init__()
        self.co_san = list(co_san)

    def fetchall(self):
        if 'SELECT AccountNumber FROM Account' in self._last_sql:
            return [('1121',), ('1121-ACB',), ('1121-SCB',), ('131',)]
        if 'SELECT RefNo FROM GeneralLedger WHERE AccountNumber=?' in self._last_sql:
            return [(x,) for x in self.co_san]
        return super().fetchall()


def chay(ds, co_san=()):
    c = Cur(co_san)
    ns['_misa_cot_bang_that'] = fake_cot_bang_that
    ns['_misa_mau_dong_that'] = fake_mau_dong_that
    ns['_misa_sql_connect'] = lambda cid, database=None: FakeConn(c)
    exec(extract_fn('_misa_ghi_thu_chi'), ns)
    return ns['_misa_ghi_thu_chi'](1, 'DB', 'unt', ds, preview=False, ghi_de=False, ma_tk_nh='1121-SCB'), c


def gd(so_ct, tk='1121-ACB'):
    return {'so_ct': so_ct, 'ngay': '10/02/2022', 'mst': '', 'ten_doi_tuong': '', 'dien_giai': 'chuyen tien', 'tk_doi_ung': tk, 'so_tien': 300000000}


r, c = chay([gd('UNT1')])
assert r['so_them'] == 1, r
cot = list(c.gl_store[REAL_M_ID][0].keys())
so = [dict(zip(cot, p)) for p in c.inserted['GeneralLedger']]
assert sorted((g['AccountNumber'], g['CorrespondingAccountNumber'], g['DebitAmount'], g['CreditAmount']) for g in so) == [
    ('1121-ACB', '1121-SCB', 0, 300000000), ('1121-SCB', '1121-ACB', 300000000, 0)], so
assert not c.inserted['AccountObjectLedger'], 'chuyển nội bộ không có sổ công nợ'

r, c = chay([gd('UNT1')], co_san=['NTTK-TAY'])
assert r['so_them'] == 0 and 'đã có chứng từ chuyển tiền' in r['danh_sach'][0]['trang_thai'] and not c.inserted['GeneralLedger'], r
r, c = chay([gd('UNT1'), gd('UNT2')], co_san=['NTTK-TAY'])
assert r['so_them'] == 1 and len(c.inserted['BADeposit']) == 1, 'MISA có 1 chứng từ thì chỉ bỏ 1 trong 2 khoản giống nhau: %s' % r
r, c = chay([gd('UNT1'), gd('UNT2')], co_san=['UNT1'])
assert r['so_them'] == 2, 'chứng từ cùng số của chính lượt này do kiểm tra theo số chứng từ lo, không tính ở đây: %s' % r
r, c = chay([gd('UNT1', '1121-SCB')])
assert r['so_them'] == 0 and 'trùng TK ngân hàng' in r['danh_sach'][0]['trang_thai'], r
print('PASS: chuyển tiền nội bộ ghi đủ 2 tài khoản, không ghi trùng')
