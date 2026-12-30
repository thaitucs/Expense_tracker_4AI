# Trợ lý quản lý chi tiêu cho ChatGPT và Gemini

[Tiếng Việt](#tiếng-việt) · [English](#english)

---

## Tiếng Việt

Trợ lý AI đọc email thông báo giao dịch của ngân hàng, ghi vào sổ chi tiêu **trong tài khoản của chính bạn**, và tự cập nhật mỗi ngày. Bạn chỉ cần đăng nhập và trả lời vài câu hỏi lúc cài đặt.

### Chọn file

| Bạn dùng | File | Sổ chi tiêu nằm ở |
| --- | --- | --- |
| ChatGPT | `expense-tracker-chatgpt.zip` | Notion, có thể xuất Excel |
| Gemini | `expense-tracker-gemini.zip` | Google Sheets, có thể tải về dạng Excel |

### Cài đặt

**Cần có trước:** Gmail có nhận email thông báo giao dịch từ ngân hàng. Nếu ngân hàng chỉ báo qua SMS hoặc ứng dụng, hãy bật thông báo qua email trong ứng dụng ngân hàng nếu có. Nếu không có, bạn vẫn dùng được bằng cách nhập tay hoặc gửi sao kê cho AI.

#### ChatGPT

1. Vào **Settings → Plugins** (có thể tên là Apps hoặc Connectors), kết nối **Gmail** và **Notion**.
2. Mở một chat mới, không nằm trong Project. Đính kèm `expense-tracker-chatgpt.zip` rồi gửi:

   > Giải nén file này, đọc SKILL.md và làm theo. Bắt đầu cài đặt.

3. Trả lời các câu hỏi và xác nhận danh sách ngân hàng.
4. Để lịch tự chạy ghi được vào Notion khi bạn không có mặt: **Settings → Plugins → Notion → Permission**, chọn **Allow low-risk tools** (có thể ghi là *actions*). Gmail để ở **Allow read-only tools** (hoặc *Allow read actions*).
5. Giữ lại đoạn chat này. Xoá hoặc lưu trữ nó sẽ làm lịch dừng.

Nếu tài khoản của bạn có **Plugins → Skills**, bạn có thể tải file zip lên ở đó để dùng trong mọi chat.

#### Gemini

1. Trên gemini.google.com, vào **Customize → Skills → Create → Upload**, chọn `expense-tracker-gemini.zip` và bật skill lên.
2. Vào **Customize → Connectors** (bản cũ: Settings → Connected Apps), kết nối **Google Workspace**. Giữ **History** (tên cũ: Keep Activity, trong Settings → Gemini History) ở trạng thái bật, nếu không lịch và kết nối sẽ không chạy.
3. Tạo một Task mới, gõ `/`, chọn `expense-tracker` rồi gửi:

   > Bắt đầu cài đặt.

4. Trả lời các câu hỏi và xác nhận danh sách ngân hàng.

### Dùng hằng ngày

Sổ tự cập nhật mỗi ngày. Khi muốn hỏi, cứ nhắn ngay trong đoạn chat đã cài đặt. Nếu mở chat ChatGPT mới, hãy đính kèm lại file zip và nhắn: "Đọc SKILL.md, sổ của tôi đã có sẵn." Trên Gemini, gõ `/` và chọn `expense-tracker`.

- "Chi tiêu tháng này thế nào?"
- "Thêm khoản chi 50k tiền gửi xe"
- "Chuyển Highlands sang Ăn uống"
- "Xuất Excel tháng này"
- "Cập nhật chi tiêu ngay"
- "Đổi giờ cập nhật sang 7 giờ sáng" hoặc "Tắt lịch cập nhật"

**Muốn bỏ một khoản, hãy sửa số tiền thành 0, đừng xoá dòng.** Nếu xoá, lần cập nhật sau có thể ghi lại khoản đó.

**Hãy xem báo cáo của ngày đầu tiên.** Nếu lịch dừng để chờ bạn duyệt, hãy duyệt. Với ChatGPT, kiểm tra lại bước 4 ở trên. Với Gemini, Google chưa nói rõ mọi lần ghi tự động có cần xác nhận hay không, nên bạn cần xem lần chạy đầu có ghi được không.

### Giới hạn cần biết

- **Quyền ghi vào Notion tuỳ gói và quốc gia.** OpenAI không công bố danh sách cụ thể. AI sẽ kiểm tra ngay ở bước đầu và báo nếu tài khoản của bạn chưa ghi được.
- **Lịch chạy tuỳ gói.** ChatGPT Free chạy tối đa mỗi ngày một lần. Gemini không có gói Pro hoặc Ultra chỉ chọn được khung giờ. Gemini Tasks chưa có ở EEA, Anh, Thuỵ Sĩ và Nigeria, và cần đủ 18 tuổi.
- **Gemini chưa có kết nối Notion chính thức** (tháng 12/2026), nên bản Gemini dùng Google Sheets.
- **Excel được tạo khi bạn yêu cầu**, không phải mỗi đêm. Sổ gốc thì luôn được cập nhật.
- AI có thể đọc sai. Thỉnh thoảng hãy đối chiếu với sao kê.

### Riêng tư và an toàn

- File zip không chứa thông tin cá nhân của ai. Cấu hình và dữ liệu của bạn chỉ nằm trong Notion hoặc Google Sheets của bạn, nên bạn có thể chuyển file zip cho người khác. **Đừng gửi kèm sổ chi tiêu**, và đừng để sổ trong khu vực chung của nhóm trên Notion.
- Nội dung email giao dịch sẽ được ChatGPT hoặc Gemini xử lý theo chính sách riêng tư của họ.
- Trên Gemini, **History** lưu các đoạn chat vào tài khoản Google của bạn, kể cả nội dung giao dịch. Bạn có thể đặt tự xoá sau 3 tháng trong **Settings → Gemini History**.
- Skill chỉ yêu cầu AI đọc Gmail, không gửi hay xoá. Để chắc chắn hơn, hãy đặt quyền Gmail là chỉ đọc nếu có lựa chọn này.
- Không bao giờ đưa mật khẩu, mã OTP hay số thẻ đầy đủ cho AI. Skill này không cần những thứ đó.
- Muốn ngừng dùng: tắt lịch, rồi ngắt kết nối Gmail và Notion (hoặc Google Workspace) trong phần cài đặt. Sổ chi tiêu vẫn là của bạn.

---

## English

The assistant reads your bank's transaction emails, records them in a ledger **in your own account**, and updates it every day. You only sign in and answer a few questions during setup.

### Choose your file

| You use | File | Your ledger lives in |
| --- | --- | --- |
| ChatGPT | `expense-tracker-chatgpt.zip` | Notion, with Excel export |
| Gemini | `expense-tracker-gemini.zip` | Google Sheets, downloadable as Excel |

### Setup

**Before you start:** your Gmail needs to receive transaction emails from your bank. If the bank only uses SMS or its app, turn on email notifications in the banking app if it has them. Otherwise you can still enter transactions by hand or give the assistant a bank statement.

#### ChatGPT

1. Go to **Settings → Plugins** (it may be called Apps or Connectors) and connect **Gmail** and **Notion**.
2. Open a new chat, not inside a Project. Attach `expense-tracker-chatgpt.zip` and send:

   > Unzip this file, read SKILL.md and follow it. Start the setup. Reply in English.

3. Answer the questions and confirm the list of banks. The defaults are Vietnam time and VND, so give your own time zone and currency.
4. To let the schedule write to Notion while you are away: **Settings → Plugins → Notion → Permission**, choose **Allow low-risk tools** (it may say *actions*). Keep Gmail on **Allow read-only tools** (or *Allow read actions*).
5. Keep this chat. Deleting or archiving it stops the schedule.

If your account has **Plugins → Skills**, you can upload the zip there to use it in any chat.

#### Gemini

1. On gemini.google.com, go to **Customize → Skills → Create → Upload**, choose `expense-tracker-gemini.zip` and turn the skill on.
2. Go to **Customize → Connectors** (older versions: Settings → Connected Apps) and connect **Google Workspace**. Leave **History** on (formerly Keep Activity, under Settings → Gemini History), or schedules and connections will not work.
3. Create a new Task, type `/`, choose `expense-tracker` and send:

   > Start the setup. Reply in English.

4. Answer the questions and confirm the list of banks. The defaults are Vietnam time and VND, so give your own time zone and currency.

### Everyday use

The ledger updates itself every day. To ask something, write in the chat where you did the setup. In a new ChatGPT chat, attach the zip again and send: "Read SKILL.md, I already have a ledger." In Gemini, type `/` and choose `expense-tracker`.

- "How is my spending this month?"
- "Add 5 dollars for parking"
- "Move Starbucks to food and drink"
- "Export this month to Excel"
- "Update my expenses now"
- "Change the daily update to 7 am" or "Turn off the daily update"

**To remove a transaction, set its amount to 0 instead of deleting the row.** If you delete it, the next update may add it again.

**Check the report on the first day.** If the schedule stopped to wait for your approval, approve it. On ChatGPT, check step 4 above again. On Gemini, Google does not say clearly whether every unattended edit needs confirmation, so make sure the first run was able to write.

### Vietnamese labels in the ledger

Column and category names stay in Vietnamese because the formulas depend on them. Please don't rename them.

| Vietnamese | English | Vietnamese | English |
| --- | --- | --- | --- |
| Ngày | Date | Nhà ở | Housing |
| Mô tả | Description | Ăn uống | Food and drink |
| Danh mục | Category | Đi chợ | Groceries |
| Loại | Type | Mua sắm | Shopping |
| Chi / Thu | Money out / in | Hóa đơn & điện thoại | Bills and phone |
| Số tiền | Amount | Phần mềm & đăng ký | Software and subscriptions |
| Tiền tệ | Currency | Di chuyển | Transport |
| Tài khoản | Account | Sức khỏe & làm đẹp | Health and beauty |
| Nguồn | Source | Giải trí | Entertainment |
| Nhập tay / Sao kê | Entered by hand / Bank statement | Học tập | Education |
| Ghi chú | Note | Chuyển tiền | Transfers |
| Mã | ID | Thu nhập / Hoàn tiền | Income / Refunds |
| Ngân sách | Budget | Khác | Other |

### Limits

- **Writing to Notion depends on your plan and country.** OpenAI does not publish an exact list. The assistant checks this at the start and tells you if your account cannot write yet.
- **Schedules depend on your plan.** ChatGPT Free runs at most once a day. Gemini without Pro or Ultra only lets you choose a time window. Gemini Tasks are not available in the EEA, the UK, Switzerland or Nigeria, and you must be 18 or over.
- **Gemini has no official Notion connection** (December 2026), so the Gemini version uses Google Sheets.
- **Excel files are made when you ask**, not every night. The ledger itself is always updated first.
- The assistant can misread an email. Compare the ledger with your bank statement from time to time.

### Privacy and safety

- The zip files contain nobody's personal information. Your settings and data stay in your own Notion or Google Sheets, so you can pass the zip on. **Don't send your ledger with it**, and don't keep the ledger in a shared team space in Notion.
- ChatGPT or Gemini processes the content of your transaction emails under its own privacy policy.
- On Gemini, **History** saves your chats, including transaction details, in your Google Account. You can set auto-delete to 3 months under **Settings → Gemini History**.
- The skill tells the assistant to only read Gmail, never to send or delete. For extra safety, set Gmail to read-only access if you have that option.
- Never give the assistant a password, one-time code or full card number. This skill does not need them.
- To stop: turn off the schedule, then disconnect Gmail and Notion (or Google Workspace) in the settings. The ledger remains yours.
