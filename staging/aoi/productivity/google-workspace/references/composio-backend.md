# Composio Backend (Gmail / Calendar / Sheets)

Use Composio CLI as an alternative backend when the `gws` OAuth path is unavailable, when the user already authorized via Composio dashboard, or when multi-account (personal + work) access is needed. The main SKILL.md owns the `gws` commands; this reference owns the Composio connect-and-execute procedure.

Toolkit slugs: `gmail`, `googlecalendar`, `googlesheets` (not `google_sheets`/`sheets`), `github`, `googledrive`.

## 1. Install (Windows without WSL)

The shell installer blocks MSYS/git-bash. Install the Windows archive manually:

```bash
export PATH="$HOME/.composio:$PATH"
# Resolve latest tag from cli-release-metadata, download
# https://github.com/ComposioHQ/composio/releases/download/<tag>/composio-windows-x64.zip
# plus checksums.txt from the same tag directory.
sha256sum -c <(grep "composio-windows-x64.zip" checksums.txt)  # must print OK
unzip -o composio-windows-x64.zip -d unpacked
mkdir -p ~/.composio && cp -r unpacked/composio-windows-x64/* ~/.composio/
~/.composio/composio.exe --version
```

Use `C:/...` forward-slash native paths for `curl -o` output — native Windows curl cannot write to MSYS `/tmp` paths. Persist PATH with `setx.exe` after verifying the current User PATH via `reg.exe query HKCU\Environment /v Path`, prepending `C:\Users\<user>\.composio` once.

## 2. Login

```bash
composio login --no-wait        # prints dashboard URL + confirmation code
composio login --poll --timeout 600  # run in background; completes when user approves
composio whoami                 # verify: must show the login email/org
```

Show the URL and code to the user and start the poll without asking whether to poll — the login request itself is the authorization.

## 3. Connect toolkits (multi-account)

```bash
composio connections list                                   # INITIALIZING = waiting, ACTIVE = ready
composio link gmail --no-wait --no-browser                 # first account (default)
composio link gmail --alias work --no-wait --no-browser    # second account; --alias is REQUIRED for an additional account on the same toolkit
composio link googlecalendar --no-wait --no-browser
composio link googlesheets --no-wait --no-browser
composio link github --no-wait --no-browser
```

Present each `redirect_url` and tell the user which account to pick (personal vs work) before they open it. Re-run `connections list` after approval — proceed only when every needed row reads ACTIVE with the expected `display_name`.

## 4. Execute with account selection

```bash
composio execute GMAIL_FETCH_EMAILS --account work -d '{"query":"newer_than:2d", "verbose": true}'
composio execute GOOGLECALENDAR_EVENTS_LIST -d '{"timeMin":"<ISO+07:00>", "timeMax":"<+14d>", "singleEvents": true, "orderBy": "startTime"}'
composio execute GOOGLECALENDAR_CREATE_EVENT -d '{"summary":"...", "location":"...", "attendees":["a@x.com"], "start_datetime":"YYYY-MM-DDTHH:MM:SS+07:00", "end_datetime":"...", "timezone":"Asia/Ho_Chi_Minh", "reminders":{"useDefault":false,"overrides":[{"method":"popup","minutes":1440},{"method":"popup","minutes":60}]}}'
```

Pass `--account <alias|word_id|connected_account_id>` whenever more than one connection exists for a toolkit — omitting it against two Gmail accounts silently hits the wrong mailbox. Validate slugs first with `composio tools list <toolkit>`.

## 5. Gmail-to-Calendar pattern (recurring)

1. Fetch recent work mail (`newer_than:1d/2d`, `verbose: true`) via `--account work`.
2. Fetch upcoming events (`GOOGLECALENDAR_EVENTS_LIST`, half-open `[today 00:00, +14d)`) to dedupe.
3. Create only missing events (same title + start = duplicate, skip). Require at minimum title + date — file the rest under "insufficient info" instead of guessing a time.
4. Set reminders explicitly: `useDefault:false` with popup overrides 1440 + 60 for 1-day / 1-hour notice; pass IANA `timezone` on every create.
5. Answer in the user's language with one line per item: deadline, date-time, location, participants, created/skipped/insufficient.

Schedule with two daily cron jobs (`every day at 8am` / `every day at 5pm`, timezone `Asia/Ho_Chi_Minh`), each prompt self-contained (backend, `--account work`, timezone, dedupe rule). Keep the default calendar connection on the work account so unattended runs do not need an account flag.

## Pitfalls

- Authorize the calendar with the work account, not the personal one — OAuth defaults to the last-used browser profile and misroutes every unattended run.
- Verify each service with a real read after auth — a valid login with a pending toolkit still fails at execute time.
- Match attendee entries to email addresses only — plain names are rejected by the create-event schema.
