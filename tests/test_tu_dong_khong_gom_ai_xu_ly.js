// Màn Đối chiếu ngân hàng: mục "Tự động" CHỈ gồm giao dịch PHẦN MỀM tự hạch toán; giao dịch Claude/AI xử lý (r.ai.nguon === "claude")
// chỉ hiện ở mục "🤖 AI xử lý" — trước đây 12 giao dịch AI bị đếm/hiện cả ở "Tự động 25".
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(path.dirname(__dirname), 'static', 'doi_chieu_ngan_hang.html'), 'utf8');
const lay = (re) => { const m = html.match(re); if (!m) throw new Error('Không tìm thấy: ' + re); return m[0].replace(/\s\/\/[^\n]*/g, ''); };   // bỏ chú thích cuối dòng
const autoOkSrc = lay(/const laAiClaude = [^\n]*\n\s*const autoOk = [^\n]*/);
const filterSrc = lay(/if \(filter === "auto" && [^\n]*/);
const rows = [
  { id: 1, confirmed: "yes" },                                                  // tự động (phần mềm)
  { id: 2, confirmed: "yes" },                                                  // tự động
  { id: 3, confirmed: "yes", ai: { nguon: "claude" } },                         // AI xử lý
  { id: 4, confirmed: "yes", ai: { nguon: "claude" }, manualConfirm: false },   // AI xử lý
  { id: 5, confirmed: "yes", manualConfirm: true },                             // thủ công
  { id: 6 },                                                                    // chờ
];
const autoOk = new Function('rows', autoOkSrc + '; return autoOk;')(rows);
if (autoOk !== 2) throw new Error('autoOk phải = 2 (không tính 2 dòng AI), được ' + autoOk);
const ids = rows.filter(r => { const f = new Function('r', 'filter', 'let bo=false; ' + filterSrc.replace('return false;', 'bo=true;') + ' return !bo;'); return f(r, 'auto'); }).map(r => r.id);
if (JSON.stringify(ids) !== '[1,2]') throw new Error('Bộ lọc Tự động phải chỉ gồm giao dịch 1,2; được ' + JSON.stringify(ids));
console.log('PASS: mục "Tự động" chỉ gồm giao dịch phần mềm tự hạch toán (AI xử lý có mục riêng).');
