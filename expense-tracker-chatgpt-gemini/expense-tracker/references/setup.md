# First-time setup

Do these steps in order and keep going without waiting, except where the user must sign in or choose. Tell them where you are in one short line per step. Setup is finished only when step 7 is confirmed.

## 1. Introduce it and check the tools

Say in two sentences what will happen: you will read bank notification emails, write a ledger in their own account, and update it every day. Mention that their email content is processed by this assistant (ChatGPT or Gemini) under its own privacy settings.

Then find out which platform this is and which tools you have, using `platforms.md`. Test them with harmless reads; don't rely on memory. Also check now that the ledger app offers tools to create and update, not only to read: this depends on the plan and region. If it does not, say so before asking anything else, and go to the alternatives in step 2.

| Needed | If missing |
| --- | --- |
| Gmail (read) | Give the click path from `platforms.md`, wait for the user to sign in, test again |
| Notion with create and update, **or** Google Sheets with create and edit | Same |
| Python (optional, for Excel files) | Continue, and say what that means for Excel |
| Schedules | Continue, and return to this in step 7 |

The user signs in only on the official consent screen. Never ask for a password, token or code in the chat.

## 2. Choose the ledger

Use the platform's default without asking: **Notion on ChatGPT, Google Sheets on Gemini**. Switch if the user asks, or if the default cannot be written to. If neither can be written to, say so plainly and offer Excel-only mode: they upload bank emails or statements and you produce the file, with no daily update.

Search for an existing ledger before creating one, so that running setup twice does not create two. Apply the ownership check in `SKILL.md`.

## 3. Ask everything at once

Send a single message with these questions and the defaults you will use, so that "ok" is a complete answer:

1. Time zone and main currency (default: Asia/Ho_Chi_Minh and VND, or what their emails suggest)
2. How far back to start (default: the 1st of this month)
3. Monthly budget, total or per category (default: none)
4. Time of the daily update (default: 22:00)

If they don't answer an item, use the default. Everything can be changed later.

## 4. Find the banks

Search Gmail over the last 60 days with the discovery query in `email-rules.md`. Group the results by sender address. For each sender that reports real transactions, open 2 or 3 messages and work out how to read the merchant, amount, currency, date, account and status.

Show the user a short table: bank, full sender address, last 4 digits, one example as you understood it. **Ask them to confirm the senders and the examples.** This is the one confirmation you must not skip, because it decides which emails are trusted.

If there are no transaction emails, explain that their bank probably notifies by SMS or app only, and that many banks let customers turn on email notifications in the app's settings. Continue the setup: manual entries and uploaded statements work in the meantime.

## 5. Create the ledger

Create it as described in `ledger.md`, then save the configuration without `schedule`; that field is added in step 7 and marks the setup as finished. In Google Sheets, also write the budgets into the Danh mục tab. Read everything back to check that they exist and are complete. Give the user the link.

## 6. First sync

Run the full sync from `SKILL.md`, starting at `start_date`. With more than about 50 transactions, work in batches and check each batch. Build the Excel files if Python is available. Then show the report and ask the user to glance at the ledger.

## 7. Turn on the daily schedule

Do this without asking again; the user approved the time in step 3.

1. Fill in the template in `schedule-prompt.md`.
2. Create the schedule with the platform's own tool, following `platforms.md`.
3. Confirm that it exists: read back its name, time, time zone and next run.
4. Have the user check the permission described in `platforms.md`. Without it, the schedule runs but waits for approval before it writes.
5. Save `schedule` in the configuration. If there will be no schedule, save `"schedule": {"platform": "none"}` so that the setup counts as finished.

If you have no tool that creates schedules, give the user the filled-in prompt in a copy box with the exact clicks from `platforms.md`, and say clearly that the schedule is **not on yet** until they have done it.

## 8. Finish

Send: the ledger link, the time of the next run, how to stop it, and three things to try: "Chi tiêu tháng này thế nào?", "Thêm khoản chi 50k tiền gửi xe", "Xuất Excel tháng này".

Ask the user to look at tomorrow's report. The first scheduled run is the real proof that the permissions are right.
