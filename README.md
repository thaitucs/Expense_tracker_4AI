# Expense Tracker: skill quản lý chi tiêu cho ChatGPT và Gemini

[Tiếng Việt](#tiếng-việt) · [English](#english)

---

## Tiếng Việt

### Skill này dùng để làm gì?

Skill này biến ChatGPT hoặc Gemini thành trợ lý ghi chép chi tiêu cá nhân. Mỗi khi bạn quẹt thẻ hay chuyển khoản, nhiều ngân hàng gửi một email thông báo. AI đọc những email đó, ghi từng giao dịch vào sổ chi tiêu của bạn, và tự làm lại việc này mỗi ngày.

Bạn không cần biết lập trình. Bạn đăng nhập tài khoản, trả lời vài câu hỏi lúc cài đặt, và phần còn lại AI làm.

### AI sẽ làm gì cho bạn?

- **Tự tìm ngân hàng** trong Gmail và hỏi bạn xác nhận
- **Tạo sổ chi tiêu** trong Notion (ChatGPT) hoặc Google Sheets (Gemini)
- **Ghi giao dịch** kèm ngày, cửa hàng, danh mục, số tiền và loại tiền
- **Tránh ghi trùng**, xử lý giao dịch bị huỷ, bị từ chối hoặc tạm giữ
- **Bật lịch cập nhật hằng ngày** và gửi báo cáo ngắn
- **Trả lời câu hỏi** như "Tháng này mình tiêu bao nhiêu cho ăn uống?"
- **Xuất Excel** theo tháng và theo năm, có bảng tổng hợp và biểu đồ

### Cần có gì?

- Tài khoản ChatGPT hoặc Gemini
- Gmail có nhận email thông báo giao dịch từ ngân hàng
- Tài khoản Notion nếu dùng ChatGPT; với Gemini thì chỉ cần tài khoản Google

### Bắt đầu

1. Tải file dành cho AI của bạn: `expense-tracker-chatgpt.zip` hoặc `expense-tracker-gemini.zip`.
2. Làm theo [HUONG-DAN.md](HUONG-DAN.md).

### Riêng tư

File zip không chứa thông tin cá nhân của ai. Dữ liệu của bạn nằm trong Notion hoặc Google Sheets của bạn. Skill yêu cầu AI chỉ đọc Gmail, và không bao giờ cần mật khẩu, mã OTP hay số thẻ đầy đủ. Nội dung email giao dịch được ChatGPT hoặc Gemini xử lý theo chính sách riêng tư của họ.

### Lưu ý

- Lịch tự chạy và quyền ghi tự động tuỳ vào gói dịch vụ, quốc gia và cài đặt của bạn. Hãy xem báo cáo của lần chạy đầu tiên.
- AI có thể đọc sai. Hãy thỉnh thoảng đối chiếu với sao kê.
- Skill này chỉ ghi chép. Nó không chuyển tiền, không thanh toán và không đăng nhập vào ngân hàng.

---

## English

### What is this skill for?

This skill turns ChatGPT or Gemini into a personal bookkeeper. Many banks send an email whenever you pay by card or transfer money. The assistant reads those emails, records each transaction in your own ledger, and repeats this every day.

No coding is needed. You sign in to your accounts and answer a few questions during setup, and the assistant does the rest.

### What does the assistant do?

- **Finds your banks** in Gmail and asks you to confirm them
- **Creates a ledger** in Notion (ChatGPT) or Google Sheets (Gemini)
- **Records transactions** with date, merchant, category, amount and currency
- **Avoids duplicates**, and handles cancelled, declined and pending charges
- **Turns on a daily update** and sends a short report
- **Answers questions** such as "How much did I spend on food this month?"
- **Exports Excel files** by month and by year, with summaries and charts

### What do you need?

- A ChatGPT or Gemini account
- A Gmail inbox that receives transaction emails from your bank
- A Notion account if you use ChatGPT; for Gemini, your Google account is enough

### Getting started

1. Download the file for your assistant: `expense-tracker-chatgpt.zip` or `expense-tracker-gemini.zip`.
2. Follow the [English guide](HUONG-DAN.md#english).

The assistant replies in your language, but column and category names in the ledger and Excel files are in Vietnamese. The guide includes a translation.

### Privacy

The zip files contain nobody's personal information. Your data stays in your own Notion or Google Sheets. The skill tells the assistant to only read Gmail, and it never needs a password, one-time code or full card number. ChatGPT or Gemini processes your transaction emails under its own privacy policy.

### Good to know

- Scheduled runs and unattended writing depend on your plan, country and settings. Check the report from the first scheduled run.
- The assistant can misread an email. Compare the ledger with your bank statement from time to time.
- This skill only keeps records. It does not move money, make payments or sign in to your bank.

---

## Files

| File | Nội dung | Contents |
| --- | --- | --- |
| `HUONG-DAN.md` | Hướng dẫn cài đặt và sử dụng | Setup and user guide |
| `expense-tracker-chatgpt.zip` | Bản dành cho ChatGPT | Version for ChatGPT |
| `expense-tracker-gemini.zip` | Bản dành cho Gemini | Version for Gemini |
| `expense-tracker/` | Mã nguồn của skill, giống nội dung hai file zip | Source of the skill, same contents as the zips |
| [`LICENSE`](LICENSE) | Giấy phép MIT: được tự do dùng, sửa và chia sẻ, miễn là giữ lại thông báo giấy phép | MIT License: free to use, change and share, as long as the license notice is kept |
