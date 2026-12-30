# Reading bank emails

## Finding the banks (setup only)

Start wide, then narrow down by sender:

```
newer_than:60d {subject:"giao dịch" subject:"biến động số dư" subject:"thanh toán" subject:"biên lai" subject:"transaction" subject:"payment" subject:"purchase" subject:"deposit" subject:"Zelle"}
```

Keep senders that report money that actually moved. Leave out marketing, OTPs, statements, bills not yet paid, and shop receipts: the bank email already covers the purchase, so recording both would count it twice.

Check the address itself, not the display name. A bank's name on an unrelated or misspelled domain is probably phishing: leave it out and warn the user.

Even a correct sender address can be forged. Never search Spam or Trash. If Gmail shows a warning, or the message details you can see report a failed SPF, DKIM or DMARC check, don't record the email; report it.

## Reading (every sync)

Use each bank's `query` with `after:YYYY/MM/DD`, one day before that bank's start date: Gmail may count days in another time zone. Emails received before the start date are dropped later. Search results are often cut short, so page to the end, and open the whole thread when it holds more messages than were shown: banks often reuse one subject, and Gmail then puts many transactions in one thread.

**Amount.** Take the charged amount, not the balance, limit or fee total. Decide the separators from the currency and the bank's own format:

- `1.234.567 VND` and `1,234,567 VND` are both 1234567. VND has no decimals.
- `1,234.50 USD` is 1234.5. `05.50 USD` is 5.5.
- If it can be read two ways, don't record it. Report it.
- An amount of 0 is a card check. Skip it.

**Date.** Use the transaction time printed in the email when it is clearly in the user's time zone. Otherwise convert the time the email was received to the user's time zone; a foreign bank may print its own local time, which can be a day off. In Vietnamese emails `03/04` is 3 April.

**Direction.** Purchases, withdrawals, fees and transfers out are `Chi`. Salary, deposits and transfers in are `Thu`. Refunds are `Thu` with category Hoàn tiền.

**Status.**

| Status | Action |
| --- | --- |
| Successful ("Thành công", "Completed") | Record |
| Declined ("Không thành công", "Declined") | Skip, mention in the report |
| Cancelled or reversed ("Hủy", "Reversed") | If the original is in the ledger, set its amount to 0 and add "Đã huỷ, số cũ <amount>" to the note, and remove "Khoản tạm giữ, số cuối có thể khác" from it if present. If the original is new too, still write it, with amount 0 and the same note. Never skip both: a later run could then apply the cancellation to a different purchase |
| Hold or pending | Record, and add "Khoản tạm giữ, số cuối có thể khác" to the note |

Match a cancellation to its original by merchant, account, amount and transaction time. One cancellation cancels one transaction: if several identical rows fit (same merchant, account, date and amount), cancel just one. If none fits, or the rows differ, change nothing and report it. List every cancellation in the report.

**Final charge after a hold.** If a final charge follows a hold from the same merchant and account, change the hold's amount to the final one instead of adding a row, replace "Khoản tạm giữ, số cuối có thể khác" in its note with "Đã chốt, số cũ <amount>", and list it in the report. Only a row still marked "Khoản tạm giữ" may be changed this way, so a later purchase at the same merchant gets its own row. If you are not sure they belong together, record both and list them under things to check.

**Cash.** A withdrawal is `Chi`, category Khác, note "Rút tiền mặt". When the user first enters a cash expense, tell them that withdrawals are already counted, ask which of the two to count, and save the answer as a `merchants` entry or in the bank's `how_to_read`.

**Not spending.** Don't record:

- Paying a credit card bill, when that card's purchases are recorded. If they are not, record the payment as Khác
- Moving money between the user's own accounts or into savings
- Topping up a wallet whose own payments are recorded

If you can't tell whether a transfer goes to the user or to someone else, record it as Chuyển tiền and list it under things to check.

**Same payment, two emails.** If two banks or wallets report the same date and amount, and the merchant matches or one is clearly funding the other, treat it as one payment; otherwise record both and mention it. For one payment, record the one from the account that was charged, add the other email's `[id:…]` to its note, and mention it.

## Known format: Vietcombank card

A tested example. Confirm the sender with the user like any other.

- Query: `from:info@info.vietcombank.com.vn subject:"card transaction notification"`
- Merchant and amount: `Sử dụng tại At <merchant> Số tiền Transaction Amount <amount> <USD|VND>`
- Status is only in the body: `Tình trạng giao dịch Status of Transaction`, with Thành công, Không thành công or Hủy
- The printed time is Vietnam time

Zelle (US banks): "Zelle® payment of $X to NAME has been sent" is `Chi`, Chuyển tiền. A received payment is `Thu`, Thu nhập.

## Categories

Order of preference: `merchants` in the configuration, then how the user categorized the same merchant earlier in the ledger, then this table, then judgment. Ignore case, and test specific patterns before general ones (`UBER EATS` before `UBER`).

| Merchant text | Category |
| --- | --- |
| UBER EATS, GRABFOOD, SHOPEEFOOD, DOORDASH, restaurants, cafés, fast food | Ăn uống |
| Supermarkets and grocers: WINMART, CO.OPMART, BACH HOA XANH, WALMART, COSTCO | Đi chợ |
| GRAB, BE, UBER, XANH SM, petrol, parking, trains, flights | Di chuyển |
| SHOPEE, LAZADA, TIKI, AMAZON, clothing, electronics, home goods | Mua sắm |
| APPLE.COM/BILL, GOOGLE *, NETFLIX, SPOTIFY, OPENAI, ADOBE, AMAZON PRIME | Phần mềm & đăng ký |
| Electricity, water, internet, mobile plans | Hóa đơn & điện thoại |
| Rent, building management fees | Nhà ở |
| Pharmacies, clinics, gyms, salons | Sức khỏe & làm đẹp |
| Cinemas, games, events | Giải trí |
| Schools, courses, books | Học tập |
| Transfers to other people | Chuyển tiền |
| Salary, transfers in, interest | Thu nhập |
| Refunds | Hoàn tiền |

For anything unrecognized, use a short name, category Khác, and add "Chưa rõ, nên kiểm tra" to the note.
