#!/usr/bin/env python3
"""Build the Excel workbooks and the month's totals from the expense ledger.

    python3 build_excel.py build LEDGER --config config.json --out DIR [--today YYYY-MM-DD] [--month YYYY-MM] [--dry-run]
    python3 build_excel.py template --out DIR [--config config.json]

LEDGER is the complete ledger, in one of these forms:
  .json   a list of rows (or {"rows": [...]}) using the English field names below
  .csv    a Notion or Google Sheets export, with the Vietnamese column names
  .xlsx   a workbook with a "Giao dịch" sheet; budgets in its "Danh mục" sheet are used if present

Row: date, desc, cat, type ("Chi"/"Thu"), amount (>= 0), currency, account, source, note, key

"build" writes two files, both rebuilt from scratch every time, so running it twice is harmless:
  Quản lý chi tiêu YYYY.xlsx     every transaction of the year, any month selectable
  Chi tiêu tháng MM-YYYY.xlsx    one month, day by day
"template" writes an empty "Sổ chi tiêu (mẫu).xlsx" to upload to Google Drive as the ledger.

Formulas are saved together with their results, so previews and phones show real numbers
without LibreOffice or Excel having opened the file. Needs only openpyxl. No network access.
"""
import argparse
import calendar
import csv
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import zipfile
from xml.sax.saxutils import escape

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

FIELDS = ["date", "desc", "cat", "type", "amount", "currency", "account", "source", "note", "key"]
HEADERS = ["Ngày", "Mô tả", "Danh mục", "Loại", "Số tiền", "Tiền tệ", "Tài khoản", "Nguồn", "Ghi chú", "Mã"]
INCOME_CATS = ["Thu nhập", "Hoàn tiền"]
DEFAULT_CATS = ["Nhà ở", "Ăn uống", "Đi chợ", "Mua sắm", "Hóa đơn & điện thoại", "Phần mềm & đăng ký", "Di chuyển",
                "Sức khỏe & làm đẹp", "Giải trí", "Học tập", "Chuyển tiền", "Khác"] + INCOME_CATS
NO_DECIMALS = {"VND", "JPY", "KRW"}
GD, DM, OV, CF = "Giao dịch", "Danh mục", "Tổng quan", "Cấu hình"

FONT = "Arial"
BODY, BOLD = Font(name=FONT), Font(name=FONT, bold=True)
HEAD, HEAD_FILL = Font(name=FONT, bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78")
SECTION, SMALL = Font(name=FONT, bold=True, size=12, color="1F4E78"), Font(name=FONT, italic=True, color="808080")
YELLOW, GREEN = PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="E2EFDA")
_s = Side(style="thin", color="BFBFBF")
BOX = Border(left=_s, right=_s, top=_s, bottom=_s)


def nfc(s):
    """Normalize Vietnamese accents and drop characters that Excel files cannot hold."""
    return unicodedata.normalize("NFC", re.sub("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", str(s))).strip()


def cat_name(s):
    """Category names are used as SUMIFS criteria, where * ? ~ and a leading < > = have a special meaning."""
    return re.sub(r"[*?~]", "", nfc(s)).lstrip("<>= ")


def fail(msg):
    raise SystemExit("ERROR: " + msg)


def num_format(cur):
    return '#,##0;-#,##0;"-"' if cur in NO_DECIMALS else '#,##0.00;-#,##0.00;"-"'


# ------------------------------------------------------------------ input
def parse_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    s = nfc(v)
    for f in ("%Y-%m-%d", "%B %d, %Y", "%b %d, %Y"):  # ISO, and Notion's CSV export
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    try:
        return dt.datetime.fromisoformat(s).date()
    except ValueError:
        raise ValueError(f"date {s!r} is not YYYY-MM-DD") from None


def parse_amount(v):
    """Numbers, or plain/US-formatted text. Anything that could be read two ways is refused, never guessed."""
    if isinstance(v, bool) or v is None or v == "":
        raise ValueError("amount is missing")
    if isinstance(v, (int, float)):
        n = float(v)
    else:
        s = str(v).strip()
        if not re.fullmatch(r"\d+(\.\d{1,2})?|\d{1,3}(,\d{3})+(\.\d{1,2})?", s):
            raise ValueError(f"amount {s!r} is ambiguous; send a plain number such as 1234.5")
        n = float(s.replace(",", ""))
    if not 0 <= n < 1e15:  # also refuses NaN and infinity
        raise ValueError(f"amount {v!r} must be zero or more")
    return n


def read_ledger(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        raw = data.get("rows") if isinstance(data, dict) else data
        if not isinstance(raw, list):
            fail("the JSON ledger must be a list of rows")
        return [(i, dict(r)) for i, r in enumerate(raw, 1)]
    if ext == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as f:
            table = list(csv.reader(f))
    elif ext == ".xlsx":
        wb = load_workbook(path, data_only=True, read_only=True)
        name = next((n for n in wb.sheetnames if nfc(n) == GD), None)
        if not name:
            fail(f"no sheet named {GD!r} in the workbook")
        table = [list(r) for r in wb[name].iter_rows(values_only=True)]
        wb.close()
    else:
        fail("the ledger must be .json, .csv or .xlsx")
    if not table:
        fail("the ledger is empty; even an empty ledger needs its header row")
    head = [nfc(h) if h is not None else "" for h in table[0]]
    missing = [h for h in HEADERS[:6] if h not in head]
    if missing:
        fail(f"missing columns: {', '.join(missing)}")
    cols = [(f, head.index(h)) for f, h in zip(FIELDS, HEADERS) if h in head]
    out = []
    for i, r in enumerate(table[1:], 2):
        rec = {f: (r[c] if c < len(r) else None) for f, c in cols}
        if any(v not in (None, "") for v in rec.values()):
            out.append((i, rec))
    return out


def clean(raw, cfg):
    """Return (rows, incomplete, warnings). Incomplete rows are reported, never repaired."""
    rows, bad, warn, seen = [], [], [], set()
    names = {c["name"].casefold(): c["name"] for c in cfg["categories"]}  # SUMIFS ignores case, so do the same here
    for i, r in raw:
        try:
            typ = nfc(r.get("type") or "")
            if typ not in ("Chi", "Thu"):
                raise ValueError(f"type must be Chi or Thu, not {typ!r}")
            cur = nfc(r.get("currency") or "").upper()
            if not re.fullmatch(r"[A-Z]{3}", cur):
                raise ValueError(f"currency {cur!r} is not a 3-letter code")
            row = {"date": parse_date(r.get("date") or ""), "type": typ, "amount": parse_amount(r.get("amount")),
                   "currency": cur, "cat": cat_name(r.get("cat") or "") or ("Thu nhập" if typ == "Thu" else "Khác")}
            if cur in NO_DECIMALS and row["amount"] % 1:
                raise ValueError(f"{cur} has no decimals; check {r.get('amount')!r}")
        except ValueError as e:
            bad.append({"row": i, "desc": nfc(r.get("desc") or "")[:60], "problem": str(e)})
            continue
        row["cat"] = names.setdefault(row["cat"].casefold(), row["cat"])
        if cur == "VND" and 0 < row["amount"] < 1000:
            warn.append(f"SMALL_VND row {i}: {row['amount']:g} VND; were the thousands lost, as in 45.000 read as 45?")
        for f in ("desc", "account", "source", "note", "key"):
            row[f] = nfc(r[f]) if r.get(f) not in (None, "") else None
        if row["key"]:
            if row["key"] in seen:
                warn.append(f"DUPLICATE_KEY row {i}: {row['key']} appears twice; only the first is counted")
                continue
            seen.add(row["key"])
        rows.append(row)
    emailed = {(r["date"], r["amount"], r["currency"], r["type"]) for r in rows if r["key"]}
    for r in rows:
        if not r["key"] and "[id:" not in (r["note"] or "") and r["amount"] and (r["date"], r["amount"], r["currency"], r["type"]) in emailed:
            warn.append(f"POSSIBLE_DUPLICATE {r['date']} {r['desc']}: a bank email has the same date and amount")
    known = {c["name"] for c in cfg["categories"]}
    for c in sorted({r["cat"] for r in rows} - known):
        warn.append(f"NEW_CATEGORY {c!r} is used in the ledger but missing from the configuration")
        cfg["categories"].append({"name": c, "budget": None})
    for c in sorted({r["currency"] for r in rows} - set(cfg["currencies"])):
        warn.append(f"NEW_CURRENCY {c} is used in the ledger but missing from the configuration")
        cfg["currencies"].append(c)
    rows.sort(key=lambda r: r["date"])
    return rows, bad, warn


def read_config(path):
    raw = {}
    if path:
        with open(path, encoding="utf-8-sig") as f:
            raw = json.load(f)
    main = str(raw.get("main_currency") or "VND").upper()
    curs = list(dict.fromkeys([main] + [str(x).upper() for x in raw.get("currencies") or []]))
    for c in curs:
        if not re.fullmatch(r"[A-Z]{3}", c):
            fail(f"currency {c!r} in the configuration is not a 3-letter code")
    return {"currencies": curs, "categories": categories(raw.get("categories") or DEFAULT_CATS)}


def categories(items):
    out = {}
    for c in items:
        c = {"name": c} if isinstance(c, str) else c
        name, budget = cat_name(c.get("name") or ""), c.get("budget")
        if name:
            try:
                budget = parse_amount(budget) if budget not in (None, "") else None
            except ValueError as e:
                fail(f"budget of category {name!r}: {e}")
            out.setdefault(name.casefold(), {"name": name, "budget": budget})
    return list(out.values())


def sheet_categories(path):
    """The user edits budgets in the ledger's own 'Danh mục' tab, so that tab wins over the configuration."""
    if not path.lower().endswith(".xlsx"):
        return None
    wb = load_workbook(path, data_only=True, read_only=True)
    name = next((n for n in wb.sheetnames if nfc(n) == DM), None)
    found = [{"name": r[0], "budget": r[1]} for r in wb[name].iter_rows(min_row=2, max_col=2, values_only=True)
             if len(r) == 2 and r[0]] if name else None
    wb.close()
    return categories(found) if found else None


# ------------------------------------------------------------------ totals
def total(rows, typ, cur, cat=None, start=None, end=None):
    return round(sum(r["amount"] for r in rows if r["type"] == typ and r["currency"] == cur
                     and (cat is None or r["cat"] == cat) and (start is None or start <= r["date"] < end)), 2)


def month_range(y, m):
    return dt.date(y, m, 1), dt.date(y + m // 12, m % 12 + 1, 1)


def summary(rows, cfg, y, m):
    a, b = month_range(y, m)
    cur = [r for r in rows if a <= r["date"] < b]
    out = {"month": f"{y}-{m:02d}", "spend_count": sum(r["type"] == "Chi" and r["amount"] > 0 for r in cur),
           "spend": {}, "income": {}, "top_categories": {}}
    for c in cfg["currencies"]:
        out["spend"][c], out["income"][c] = total(cur, "Chi", c), total(cur, "Thu", c)
        cats = {k: total(cur, "Chi", c, k) for k in {r["cat"] for r in cur}}
        out["top_categories"][c] = [[k, v] for k, v in sorted(cats.items(), key=lambda kv: (-kv[1], kv[0])) if v][:3]
    budgets = [c["budget"] for c in cfg["categories"] if c["budget"]]
    if budgets:
        out["budget"] = round(sum(budgets), 2)
        out["budget_left"] = round(sum(budgets) - out["spend"][cfg["currencies"][0]], 2)
    return out


# ------------------------------------------------------------------ workbook
class Sheet:
    """Writes formulas and remembers each result, so save() can store both."""

    def __init__(self, ws):
        self.ws, self.results = ws, {}

    def set(self, ref, value, result=None, fmt=None, font=BODY, fill=None, box=False):
        c = self.ws[ref]
        c.value = value
        if result is not None:
            self.results[ref] = result
        elif isinstance(value, str):
            c.data_type = "s"  # text from an email must never become a formula
        c.font = font
        if fmt:
            c.number_format = fmt
        if fill:
            c.fill = fill
        if box:
            c.border = BOX

    def header(self, row, names):
        for j, t in enumerate(names, 1):
            self.set(f"{L(j)}{row}", t, font=HEAD, fill=HEAD_FILL)
            self.ws.cell(row, j).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def widths(self, *w):
        for j, x in enumerate(w, 1):
            self.ws.column_dimensions[L(j)].width = x


def chart(ws, title, head, last, anchor, kind, h, w):
    c = BarChart()
    c.type, c.title, c.style, c.legend, c.height, c.width = kind, title, 10, None, h, w
    c.x_axis.delete = c.y_axis.delete = False
    if kind == "bar":
        c.x_axis.scaling.orientation = "maxMin"
    c.add_data(Reference(ws, min_col=2, min_row=head, max_row=last), titles_from_data=True)
    c.set_categories(Reference(ws, min_col=1, min_row=head + 1, max_row=last))
    c.title.overlay, c.varyColors = False, False
    c.series[0].graphicalProperties.solidFill = "2E75B6"
    c.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="D9D9D9"))
    ws.add_chart(c, anchor)


def workbook(rows, cfg, y, m, daily, config_tab=False):
    wb, curs, n = Workbook(), cfg["currencies"], len(cfg["currencies"])
    main, cats = curs[0], cfg["categories"]
    ov = Sheet(wb.active)
    ov.ws.title = OV
    gd, dm = Sheet(wb.create_sheet(GD)), Sheet(wb.create_sheet(DM))
    sheets = [ov, gd, dm]

    # --- Giao dịch: plain values only, so rows can be appended without copying formulas
    gd.header(1, HEADERS)
    for i, r in enumerate(rows, 2):
        for j, f in enumerate(FIELDS, 1):
            if r[f] is not None:
                fmt = "dd/mm/yyyy" if f == "date" else num_format(r["currency"]) if f == "amount" else None
                gd.set(f"{L(j)}{i}", r[f], fmt=fmt)
    gd.widths(12, 34, 22, 8, 16, 9, 20, 11, 42, 22)
    gd.ws.freeze_panes, gd.ws.auto_filter.ref = "A2", f"A1:J{max(len(rows) + 1, 2)}"
    if config_tab:
        for col in range(1, 11):
            for r in range(2, 1002):
                gd.ws.cell(r, col).number_format = {1: "yyyy-mm-dd", 5: "#,##0.00"}.get(col, "@")
        for f, ref in (('"Chi,Thu"', "D2:D1001"), (f"'{DM}'!$A$2:$A$60", "C2:C1001")):
            dv = DataValidation(type="list", formula1=f, allow_blank=True, showErrorMessage=False)
            gd.ws.add_data_validation(dv)
            dv.add(ref)

    # --- Danh mục
    dm.header(1, ["Danh mục", f"Ngân sách tháng ({main})"])
    for i, c in enumerate(cats, 2):
        dm.set(f"A{i}", c["name"])
        dm.set(f"B{i}", c["budget"], fmt=num_format(main), fill=YELLOW)
    dm.widths(26, 26)

    # --- Tổng quan
    a, b = month_range(y, m)
    col = lambda k: f"'{GD}'!${k}:${k}"

    def sums(typ, cur, cat_ref=None, start="$B$5", end="$B$6"):
        s = f'SUMIFS({col("E")},{col("D")},"{typ}",{col("F")},"{cur}",{col("A")},">="&{start},{col("A")},"<"&{end}'
        return s + (f',{col("C")},{cat_ref})' if cat_ref else ")")

    ov.set("A1", f"CHI TIÊU THÁNG {m}/{y}" if daily else "QUẢN LÝ CHI TIÊU",
           font=Font(name=FONT, bold=True, size=16, color="1F4E78"))
    for ref, label in (("A3", "Năm"), ("A4", "Tháng"), ("A5", "Từ ngày"), ("A6", "Đến trước ngày")):
        ov.set(ref, label, font=BOLD)
    ov.set("B3", y, fmt="0", fill=None if daily else YELLOW)
    ov.set("B4", m, fmt="0", fill=None if daily else YELLOW)
    ov.set("B5", "=DATE($B$3,$B$4,1)", a, "dd/mm/yyyy")
    ov.set("B6", "=DATE($B$3,$B$4+1,1)", b, "dd/mm/yyyy")
    if not daily:
        ov.set("C3", "Đổi năm và tháng ở hai ô vàng để xem tháng khác.", font=SMALL)
    if not config_tab:
        ov.set("C4", "File này được dựng lại mỗi lần đồng bộ. Hãy sửa dữ liệu ở sổ gốc.", font=SMALL)

    ov.header(8, ["Chỉ số"] + curs)
    spend = {c: total(rows, "Chi", c, None, a, b) for c in curs}
    income = {c: total(rows, "Thu", c, None, a, b) for c in curs}
    for r, label in enumerate(["Tổng chi", "Tổng thu", "Còn lại (thu − chi)", "Số giao dịch chi",
                               f"Ngân sách tháng ({main})", "Còn lại so với ngân sách"], 9):
        ov.set(f"A{r}", label, font=BOLD, box=True, fill=GREEN if r in (9, 11) else None)
    for j, c in enumerate(curs, 2):
        k, nf = L(j), num_format(c)
        ov.set(f"{k}9", "=" + sums("Chi", c), spend[c], nf, box=True, fill=GREEN)
        ov.set(f"{k}10", "=" + sums("Thu", c), income[c], nf, box=True)
        ov.set(f"{k}11", f"={k}10-{k}9", round(income[c] - spend[c], 2), nf, box=True, fill=GREEN)
        cnt = sum(r["type"] == "Chi" and r["currency"] == c and r["amount"] > 0 and a <= r["date"] < b for r in rows)
        ov.set(f"{k}12", "=" + sums("Chi", c).replace(f'SUMIFS({col("E")},', "COUNTIFS(")[:-1] + f',{col("E")},">0")',
               cnt, "0", box=True)
    budget = round(sum(c["budget"] or 0 for c in cats), 2)
    ov.set("B13", f"=SUM('{DM}'!$B$2:$B$60)", budget, num_format(main), box=True)
    ov.set("B14", '=IF(B13=0,"",B13-B9)', round(budget - spend[main], 2) if budget else "", num_format(main), box=True)

    # spending by category; the last line catches categories that are not in the list
    ov.set("A16", "CHI THEO DANH MỤC", font=SECTION)
    cB, cL, cP = L(n + 2), L(n + 3), L(n + 4)
    ov.header(17, ["Danh mục"] + [f"Chi ({c})" for c in curs] + [f"Ngân sách ({main})", "Còn lại", "% tổng chi"])
    first, shown = 18, [(i, c) for i, c in enumerate(cats, 2) if c["name"] not in INCOME_CATS]
    last = first + len(shown) - 1
    other, tot = last + 1, last + 2
    listed = {c: 0 for c in curs}
    share = lambda v: v / spend[main] if spend[main] else 0
    for r, (src, c) in enumerate(shown, first):
        got = {x: total(rows, "Chi", x, c["name"], a, b) for x in curs}
        ov.set(f"A{r}", f"='{DM}'!$A${src}", c["name"], box=True)
        for j, x in enumerate(curs, 2):
            listed[x] += got[x]
            ov.set(f"{L(j)}{r}", "=" + sums("Chi", x, f"$A{r}"), got[x], num_format(x), box=True)
        bud = c["budget"] or 0
        ov.set(f"{cB}{r}", f"='{DM}'!$B${src}", bud, num_format(main), box=True)
        ov.set(f"{cL}{r}", f'=IF({cB}{r}=0,"",{cB}{r}-B{r})', round(bud - got[main], 2) if bud else "",
               num_format(main), box=True)
        ov.set(f"{cP}{r}", f"=IF($B$9=0,0,B{r}/$B$9)", share(got[main]), "0.0%", box=True)
    ov.set(f"A{other}", "Ngoài danh sách", box=True)
    ov.set(f"A{tot}", "TỔNG", font=BOLD, box=True)
    for j, x in enumerate(curs, 2):
        k = L(j)
        ov.set(f"{k}{other}", f"=ROUND({k}9-SUM({k}{first}:{k}{last}),2)", round(spend[x] - listed[x], 2) + 0.0,
               num_format(x), box=True)
        ov.set(f"{k}{tot}", f"=SUM({k}{first}:{k}{other})", spend[x], num_format(x), font=BOLD, box=True)

    # by day (monthly file) or by month (yearly file)
    h = tot + 3
    ov.set(f"A{h - 1}", "CHI THEO NGÀY" if daily else "THEO THÁNG TRONG NĂM", font=SECTION)
    ov.header(h, ["Ngày" if daily else "Tháng"] + [f"Chi ({c})" for c in curs] + [f"Thu ({c})" for c in curs])
    count = calendar.monthrange(y, m)[1] if daily else 12
    for i in range(1, count + 1):
        r = h + i
        if daily:
            s = dt.date(y, m, i)
            e = s + dt.timedelta(days=1)
            ov.set(f"A{r}", f"=$B$5+{i - 1}", s, "dd/mm", box=True)
            fs, fe = f"$A{r}", f"($A{r}+1)"
        else:
            s, e = month_range(y, i)
            ov.set(f"A{r}", i, fmt='"Tháng "0', box=True)
            fs, fe = f"DATE($B$3,$A{r},1)", f"DATE($B$3,$A{r}+1,1)"
        for j, (typ, c) in enumerate([("Chi", c) for c in curs] + [("Thu", c) for c in curs], 2):
            ov.set(f"{L(j)}{r}", "=" + sums(typ, c, None, fs, fe), total(rows, typ, c, None, s, e), num_format(c), box=True)
    ov.widths(30, *[18] * max(2 * n, n + 3))
    side = L(max(2 * n + 1, n + 4) + 2)
    chart(ov.ws, f"Chi theo danh mục ({main})", 17, last, f"{side}3", "bar", 10, 18)
    chart(ov.ws, f"Chi theo {'ngày' if daily else 'tháng'} ({main})", h, h + count, f"{side}25", "col", 8, 18)
    ov.ws.freeze_panes = "A3"

    if config_tab:
        cf = Sheet(wb.create_sheet(CF))
        cf.header(1, ["Mục", "Giá trị"])
        cf.set("A2", "config_json")
        cf.set("A3", "Trợ lý AI lưu cấu hình ở ô B2. Đừng ghi mật khẩu, mã OTP hay số thẻ đầy đủ vào đây.", font=SMALL)
        cf.widths(20, 90)
        sheets.append(cf)
    wb.calculation.fullCalcOnLoad = True
    return wb, sheets


def save(wb, sheets, path):
    """Save, then store each formula's result next to it (openpyxl alone leaves results empty)."""
    tmp = tempfile.mkdtemp(prefix=".build_", dir=os.path.dirname(os.path.abspath(path)))
    raw, done = os.path.join(tmp, "raw.xlsx"), os.path.join(tmp, "done.xlsx")
    try:
        wb.save(raw)
        with zipfile.ZipFile(raw) as src, zipfile.ZipFile(done, "w", zipfile.ZIP_DEFLATED) as dst:
            for item in src.namelist():
                data = src.read(item)
                m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", item)
                if m:
                    data = add_results(data.decode("utf-8"), sheets[int(m.group(1)) - 1].results).encode("utf-8")
                if item == "docProps/core.xml":  # a fixed time, so a shared file says nothing about its author
                    data = re.sub(rb"\d{4}-\d\d-\d\dT[\d:]+Z", b"2026-01-01T00:00:00Z", data)
                info = zipfile.ZipInfo(item, (2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                dst.writestr(info, data)
        os.replace(done, path)  # an earlier file survives if anything above failed
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def add_results(xml, results):
    left = dict(results)

    def one(m):
        v = left.pop(m.group(1))
        if isinstance(v, dt.date):
            v = (v - dt.date(1899, 12, 30)).days
        attrs = re.sub(r'\s+t="[^"]*"', "", m.group(2))
        if isinstance(v, str):
            return f'<c r="{m.group(1)}"{attrs} t="str">{m.group(3)}<v>{escape(v)}</v></c>'
        return f'<c r="{m.group(1)}"{attrs}>{m.group(3)}<v>{v!r}</v></c>'

    xml = re.sub(r'<c r="([A-Z]+\d+)"([^>]*)>(<f>[^<]*</f>)<v\s*(?:/>|></v>)</c>', one, xml)
    if left:
        raise RuntimeError(f"no result stored for {sorted(left)[:5]}")
    return xml


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Build expense workbooks from the ledger.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build")
    p.add_argument("ledger")
    p.add_argument("--today", help="the user's local date, YYYY-MM-DD")
    p.add_argument("--month", help="month to build, YYYY-MM; default: the month of --today")
    p.add_argument("--dry-run", action="store_true", help="check and total everything, write nothing")
    t = sub.add_parser("template")
    for x in (p, t):
        x.add_argument("--config")
        x.add_argument("--out", default=".")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cfg = read_config(a.config)
    os.makedirs(a.out, exist_ok=True)

    if a.cmd == "template":
        today = dt.date.today()
        name = "Sổ chi tiêu (mẫu).xlsx"
        save(*workbook([], cfg, today.year, today.month, daily=False, config_tab=True), os.path.join(a.out, name))
        print(json.dumps({"written": [name]}, ensure_ascii=False))
        return

    try:
        today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
        y, m = map(int, a.month.split("-")) if a.month else (today.year, today.month)
        month_range(y, m)
    except ValueError:
        fail("--today must be YYYY-MM-DD and --month must be YYYY-MM")
    raw = read_ledger(a.ledger)
    cfg["categories"] = sheet_categories(a.ledger) or cfg["categories"]
    rows, bad, warn = clean(raw, cfg)
    if any(r["date"] > today + dt.timedelta(days=1) for r in rows):
        warn.append("FUTURE_DATE at least one row is dated after today")
    if any(r["type"] == "Chi" and r["cat"] in INCOME_CATS for r in rows):
        warn.append("CATEGORY_MISMATCH a Chi row uses an income category; it shows under 'Ngoài danh sách'")
    written = []
    if not a.dry_run:
        in_year = [r for r in rows if r["date"].year == y]
        for name, part, daily in ((f"Quản lý chi tiêu {y}.xlsx", in_year, False),
                                  (f"Chi tiêu tháng {m:02d}-{y}.xlsx", [r for r in in_year if r["date"].month == m], True)):
            save(*workbook(part, cfg, y, m, daily), os.path.join(a.out, name))
            written.append(name)
    print(json.dumps({"written": written, "rows": len(rows), "incomplete_rows": bad, "warnings": warn,
                      "totals": summary(rows, cfg, y, m)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
