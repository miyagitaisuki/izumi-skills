# Daily digest — mail scan → calendar → log sheet

Reusable pattern for a mailbox-driven daily automation (morning sweep, evening sweep, pre-event briefs). All commands assume the Install/Login/Link sections of SKILL.md are done.

## 1. Log spreadsheet setup

- Create: `GOOGLESHEETS_CREATE_GOOGLE_SHEET1 -d '{"title":"<name>"}'` → keep the `spreadsheet_id`.
- Tabs: one `GOOGLESHEETS_ADD_SHEET -d '{"spreadsheet_id":"...", "title":"<tab>"}'` per tab, run SEQUENTIALLY and omit `index` — parallel creation collides.
- Headers/values: `GOOGLESHEETS_BATCH_UPDATE` (required: `spreadsheet_id`, `sheet_name`, `values` as 2D array) with `first_cell_location: A1` and `value_input_option: USER_ENTERED`. This is the write path; the row-insert tool carries no cell values.

## 2. Sweep prompt skeleton (morning + evening cron jobs)

Self-contained: every run starts with `export PATH="$HOME/.composio:$PATH"`, names the Gmail selector (`--account <alias>` for the non-default account), the IANA timezone, and the `spreadsheet_id`.

1. Scan: `GMAIL_FETCH_EMAILS --account <alias> -d '{"query":"newer_than:<N>d", "verbose": false, "include_payload": false, "max_results": 20}'`, then body-fetch only shortlisted IDs.
2. Overlap check: `GOOGLECALENDAR_EVENTS_LIST` for the target day (`singleEvents: true`) BEFORE creating anything; skip on time overlap, skip past dates, escalate ambiguous dates to the user.
3. Create missing events (`create_meeting_room: false`, popup reminders 1440+60, source mail in `description`), log deadlines and repo activity as sheet rows.
4. Read-only boundaries: never merge PRs, never comment, never touch CI/security files — log only.
5. Reply in the user's language, short: deadlines with days-left, events created vs skipped, thread summaries, anything notable.

## 3. Pre-event brief pattern (30-minute cadence)

- Schedule `30m` with active-hours guard inside the prompt (e.g. 06:00–22:00 → exit immediately outside it).
- Each run computes a 25–40-minute lookahead window and lists today's events once.
- `continuity: true` on the job carries briefed event IDs forward — never brief the same event twice.
- Empty window → reply exactly one line (`OK, nothing near`) so the run stays cheap; briefs are 5 lines (time, place, host, attendees, content + what to prepare), enriched with a keyword mail search.
