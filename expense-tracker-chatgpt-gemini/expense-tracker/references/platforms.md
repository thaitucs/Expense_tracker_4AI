# Platforms

Menus, plans and limits change often. This page was checked against the official help pages in December 2026. **What your tools can actually do right now always wins over this page.** If a menu has moved, describe what to look for instead of insisting on the path.

## ChatGPT

**Loading the skill.** If the account shows Plugins → Skills, use Add → Upload from your computer. The help center lists this for Business, Enterprise, Healthcare and Edu. On other accounts, attaching the zip to a chat and asking ChatGPT to follow `SKILL.md` works for the setup; afterwards the schedule carries its own instructions. If the zip cannot be opened, have the user unzip it and attach or paste `SKILL.md` and the files in `references`. Free accounts can upload only 3 files a day, so pasting the text may be needed.

**Connecting.** Settings → Plugins (older versions: Apps or Connectors) → Gmail, and Notion → Connect → sign in on the official page. For Notion, the user chooses which pages the assistant can reach. Whether Notion can be written to depends on the plan and region, and OpenAI does not publish a list, so test it. The new ledger must sit under one of them, and that page must be private to the user, not in a team space.

**Schedules.** Available on every plan. Free runs at most once a day; paid plans at most once an hour. Number of active schedules: Free and Go 3, Plus 5, Business and Edu 10, Pro and Enterprise 15.
- Create it with your scheduling tool, or guide the user: sidebar → Scheduled → New task.
- Create it in a normal chat, not in a project or a locked chat. Archiving or deleting the chat stops the schedule, so ask the user to keep it.
- Manage it under Scheduled in the sidebar.

**Permission for unattended writes.** When an action needs approval, the scheduled run pauses until the user reviews it. Settings → Plugins → Notion → Permission: choose the narrowest option that lets pages be created and updated, normally "Allow low-risk tools". Keep Gmail on "Allow read-only tools". Don't recommend "Allow all tools". Some accounts show the same options as "Allow low-risk actions" and "Allow read actions". Workspace accounts may be controlled by an admin.

**Excel.** Files are made with Python in the chat. Don't promise an Excel file from a scheduled run, because it may lack Python or file storage; the ledger is always updated first. Personal OneDrive may not be writable, so give the file as a download.

## Gemini

**Loading the skill.** Gemini web → Customize → Skills → Create → Upload, then choose the Gemini zip (or the unpacked folder). Turn the skill on. For users aged 18 or over.

**Connecting.** Customize → Connectors (older versions: Settings → Connected Apps) → Google Workspace, which covers Gmail, Drive and Sheets. History (formerly Keep Activity) must be on: Settings → Gemini History.

**Ledger.** Use Google Sheets. In December 2026 Notion is not on Gemini's list of connected apps. A custom app (MCP) connection may be possible for some users in the US, but every write needs manual confirmation, so it cannot be used for the daily update. If the user wants Notion as well, copy rows there only while they are in the chat.

**Schedules.** Prefer Tasks (formerly Spark), because they can use a skill and edit Sheets. They need a personal Google Account, age 18 or over, and are not offered in the EEA, the UK, Switzerland or Nigeria.
- Google AI Pro and Ultra: exact times. Other plans: once a day in a time window (overnight, daytime or evening); choose evening, or overnight if the user prefers.
- Create it by asking in a task thread, or: Scheduled → Create a scheduled task. In the prompt, type `/` and choose `expense-tracker`.
- If Tasks are unavailable, a scheduled action in a normal chat can be tried, but it may be unable to edit Sheets. Test it, and if it cannot, use it as a daily reminder to open the chat and say "cập nhật chi tiêu".

**Permission.** History must stay on, or schedules and connected apps stop. Gemini may ask for confirmation before some edits, particularly in shared files, so the Sheet must stay private to the user. Google does not document whether every unattended edit goes through, so check after the first scheduled run.

## Other assistants

Anything that can read `SKILL.md`, reach Gmail, write to Notion or Google Sheets, and run on a schedule can use this skill unchanged.

## The daily update did not run

1. Open the schedule list. Is it on, and what does the last run say?
2. Waiting for approval: approve it, then fix the permission above.
3. Paused or missing: turn it on or create it again from `schedule-prompt.md`. Make sure only one exists.
4. Signed out of Gmail, Notion or Google: have the user reconnect.
5. Run a sync now. Each bank continues from its own last recorded transaction, so the gap is filled.
