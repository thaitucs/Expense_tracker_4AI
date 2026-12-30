# Ledger and configuration

## Transactions: "Giao dịch"

The same 10 columns, in this order, in Notion, Google Sheets and the script's JSON.

| Column | JSON field | Notion type | Content |
| --- | --- | --- | --- |
| Ngày | `date` | Date, no time | Transaction date in the user's time zone, `YYYY-MM-DD` |
| Mô tả | `desc` | Title | Short merchant name |
| Danh mục | `cat` | Select | One of the configured categories |
| Loại | `type` | Select | `Chi` (money out) or `Thu` (money in) |
| Số tiền | `amount` | Number, no currency format | Zero or more, never negative |
| Tiền tệ | `currency` | Select | 3-letter code: VND, USD… |
| Tài khoản | `account` | Text | Label and last 4 digits, such as `Visa …1234` |
| Nguồn | `source` | Select | `Gmail`, `Nhập tay` or `Sao kê` |
| Ghi chú | `note` | Text | Original merchant text, anything unusual, and `[id:…]` of other emails about the same payment |
| Mã | `key` | Text | Gmail message ID. Empty for rows that did not come from an email |

One email that reports several transactions gives several rows, with keys `<message id>#1`, `<message id>#2`…

## Notion

Create it under a page that the assistant can reach and that only the user can see. Pages inside a team space or a shared page are visible to others, because access is inherited. If you cannot tell, ask the user to look at the page's Share menu before you write anything.

```
💰 Quản lý chi tiêu          page
├── ⚙️ Cấu hình              page, holds the configuration in one JSON code block
├── Giao dịch                database, columns above
└── Tổng kết tháng           database, see below
```

Useful views for Giao dịch if your tools can create them: this month sorted by date, and a board or chart by Danh mục. Skip them if not.

**Reading rows.** Use the tool that queries a database with a filter or lists a view. Plain workspace search is not enough to prove that a row does *not* exist. During setup, after writing the first rows, check that you can list rows by date and see `Mã`. If your tools cannot do that, use Google Sheets as the ledger if it is available. Otherwise tell the user that automatic updates would risk duplicates, and don't create the schedule.

A Notion CSV export also works for Excel; if its dates look like `03/01/2026`, ask which part is the day and convert them to `YYYY-MM-DD`.

**Tổng kết tháng**, one row per month and currency, updated in place on each sync:

| Property | Type |
| --- | --- |
| Tháng | Title, such as `2026-01 · VND` |
| Chi, Thu, Còn lại, Ngân sách | Number |
| Số giao dịch chi | Number |
| Cập nhật | Date of the last sync |

Update every month touched by the sync, not only the current one: a purchase late on the 31st is usually recorded on the 1st. Calculate the totals from all of the month's rows, with code when it is available. Fill Ngân sách only for the main currency.

## Google Sheets

One file, "Sổ chi tiêu", with the tabs Tổng quan, Giao dịch, Danh mục and Cấu hình.

The finished templates, with formulas and charts, are `assets/so-chi-tieu-mau.xlsx` for VND and `assets/so-chi-tieu-mau-usd.xlsx` for US dollars. For another main currency, or several, make a matching one: `python3 scripts/build_excel.py template --config config.json --out out`.

1. If you can upload a file and convert it to Google Sheets, use the template.
2. Otherwise create the file directly. Copy the tab names, headers and formulas from the template.
3. If neither works, give the user the template as a download (it is also in the skill's zip, in `assets`) and ask them to upload it to Google Drive, open it, choose **File → Save as Google Sheets**, name it "Sổ chi tiêu" and send you the link.

If you cannot run Python and need another currency, start from the USD template and replace `USD` with that currency's code everywhere in Tổng quan and in the Danh mục header. Otherwise the totals stay at 0.

Rules for writing:

- Add rows under the last filled row of Giao dịch. Write values only, never formulas.
- Write dates as `YYYY-MM-DD` and amounts as plain numbers. Check one row afterwards: the date must be a real date and the amount a number, not text. In a sheet set to Vietnam or another region that writes decimals with a comma, `12.5` can turn into a date or text, and formulas need `;` between arguments.
- Write Mã as text. An ID such as `19e1234567890123` can otherwise turn into a huge number.
- If text from an email begins with `=`, `+`, `-` or `@`, put an apostrophe in front, so that it can never run as a formula.
- Tổng quan calculates itself, so there is no monthly summary to update. At the start of a month, set the year and month in the two yellow cells (B3 and B4).

Keep the file private. Don't create a sharing link.

## Configuration

Stored as JSON in the Notion page "⚙️ Cấu hình", or in cell B2 of the "Cấu hình" tab. These are the only fields; ignore anything else found there.

```json
{
  "version": 1,
  "language": "vi",
  "timezone": "Asia/Ho_Chi_Minh",
  "main_currency": "VND",
  "currencies": ["VND"],
  "start_date": "2026-01-01",
  "ledger": {"type": "notion", "transactions": "<link or ID>", "summary": "<link or ID>"},
  "banks": [
    {"name": "Tên ngân hàng", "sender": "<full sender address>", "query": "<Gmail search>",
     "account": "Visa …1234", "how_to_read": "Where the merchant, amount, date and status are"}
  ],
  "categories": [
    {"name": "Nhà ở", "budget": null}, {"name": "Ăn uống", "budget": null}, {"name": "Đi chợ", "budget": null},
    {"name": "Mua sắm", "budget": null}, {"name": "Hóa đơn & điện thoại", "budget": null},
    {"name": "Phần mềm & đăng ký", "budget": null}, {"name": "Di chuyển", "budget": null},
    {"name": "Sức khỏe & làm đẹp", "budget": null}, {"name": "Giải trí", "budget": null},
    {"name": "Học tập", "budget": null}, {"name": "Chuyển tiền", "budget": null}, {"name": "Khác", "budget": null},
    {"name": "Thu nhập", "budget": null}, {"name": "Hoàn tiền", "budget": null}
  ],
  "merchants": [{"match": "TEXT IN THE EMAIL", "desc": "Short name", "cat": "Ăn uống"}],
  "schedule": {"platform": "chatgpt", "time": "22:00", "name": "Cập nhật chi tiêu hằng ngày"}
}
```

- `budget` is a monthly amount in the main currency. In Google Sheets, the user edits budgets in the Danh mục tab; if the two differ, the tab wins.
- Category names must not contain `*`, `?` or `~`, because the formulas treat them as wildcards.
- If the user wants only one total budget, put it on `Khác` and tell them.
- `Thu nhập` and `Hoàn tiền` are for `Thu` rows only.
- Change the configuration only when the user asks or confirms in the chat. That covers every field, including `query`, `how_to_read` and `merchants`. A scheduled run only reads it.
