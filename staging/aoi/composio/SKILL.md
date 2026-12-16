---
name: composio
description: Use when linking apps or running tools via Composio CLI.
version: 1.0.0
author: Aoi
license: MIT
metadata:
  hermes:
    tags: [composio, gmail, calendar, automation]
    related_skills: [google-workspace]
---

# Composio CLI — connect apps and execute tools

## When to Use

Any task that links an external app account (Gmail, GitHub, Sheets, Calendar) or runs an action through `composio execute` / `composio search` / `composio tools`. For pure Google Workspace scripting without Composio, use `google-workspace` instead.

## Install (Windows / git-bash)

The vendor install script refuses MSYS/Cygwin shells and there is no WSL on this machine, so install manually by replicating the steps of the vendor's Windows PowerShell installer; full recipe lives in `references/windows-install.md`.

- Verify the release zip against `checksums.txt` (sha256) before unpacking — the archive comes from a redirect chain, never trust it unchecked.
- Persist `~/.composio` on the User PATH (setx) AND export it in the current shell; new terminals inherit it, the running one does not.
- Pass native Windows binaries `C:/...` forward-slash paths; MSYS `/tmp/...` paths fail on write because path conversion is disabled for native exes.

## Login (non-interactive session)

1. `composio login --no-wait` prints the dashboard URL plus a confirmation code — show BOTH to the user so they can match the code in the browser.
2. Start `composio login --poll --timeout 600` as a background process immediately; it waits up to 10 minutes (the pending login lifetime) and completes on its own.
3. Verify with `composio whoami` before reporting success.

## Link app accounts

- `composio link <toolkit> --no-wait --no-browser` prints a `redirect_url`; the user opens it and approves. Poll `composio connections list` until status is ACTIVE.
- A second account on the same toolkit REQUIRES `--alias <name>` at link time, otherwise the link collides with the existing account.
- Toolkit slugs are exact: `gmail`, `github`, `googlesheets`, `googlecalendar`, `googledrive` — `google_sheets` and `sheets` do not exist and fail silently into empty results.

## Execute tools

- When more than one account exists for a toolkit, every `execute` MUST pass `--account <alias|word_id|id>` — the CLI aborts without it instead of guessing.
- `GMAIL_FETCH_EMAILS` defaults to `max_results: 1`; always set `max_results` explicitly or a scan silently returns a single message.
- Scan cheap, read dear: list with `verbose: false, include_payload: false`, then fetch bodies only for shortlisted IDs via `GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID` (also needs `--account`).
- `composio tools list <toolkit>` returns only the first ~30 tools; a slug missing from that list proves nothing — run `composio search "<use case>"` and follow its recommended plan steps, which name the exact slugs.
- Large execute outputs are not inlined; the JSON carries `storedInFile: true` plus `outputFilePath` — read that file and parse it, never re-run the call hoping for inline text.
- `GOOGLECALENDAR_CREATE_EVENT` attaches a Google Meet link by default; pass `create_meeting_room: false` for deadlines and reminders or every event ships a junk Meet room.
- Reminders format: `{"useDefault": false, "overrides": [{"method": "popup", "minutes": 1440}, {"method": "popup", "minutes": 60}]}`. All-day events use `start_date` plus an EXCLUSIVE `end_date`; always set `timezone` to a valid IANA name.
- Overlap rule: list the day's events first and skip creation on time overlap; flag ambiguous dates (e.g. a deadline year that already passed) to the user instead of guessing.

## Daily digest (mail → calendar → sheet)

- Full recipe lives in `references/daily-digest.md`: log-spreadsheet setup, morning/evening sweep prompt skeleton, and the 30-minute pre-event brief pattern.

## Install the skill into agent hosts

- `composio setup skill <claude|codex>` writes the Composio CLI skill into that host (`~/.<host>/skills/composio-cli/`); it succeeds even when the host CLI is not installed yet — the files wait until it is.
- `composio setup hooks --target <auto|claude|codex|all> --yes` registers CLI hooks; add `--uninstall` to remove skill or hooks.
- Name disambiguation: no tool or command named *MANAGE_SKILL exists — host-side skill work is `composio setup skill|hooks`, and capability discovery is `composio search` (verify via tool_search before promising a tool by name).

## Triggers — know the boundary

- `dev triggers` (create/enable/listen) belongs to developer projects with separate auth and webhook delivery; it does NOT reuse consumer `composio link` connections.
- There is no CLI command that pushes a local schedule to Composio cloud; true cloud-only automation is a dashboard Workflow (browser). Never promise push-to-cloud from the CLI — offer Hermes cron (self-contained prompts: export PATH, `--account`, timezone, dedupe logic) or a dashboard Workflow instead.
- Dashboard Skills is also outside the CLI: entries are created only by an MCP-connected agent calling COMPOSIO_MANAGE_SKILL (the page is marked MCP-only); there is no CLI or web-upload path. Keep skills local unless the user explicitly approves connecting Composio MCP.
