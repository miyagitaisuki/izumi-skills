# Windows-Specific Quirks

Hermes runs natively on Windows (PowerShell, cmd, Windows Terminal, git-bash
mintty, VS Code integrated terminal). Most of it just works, but a handful
of differences between Win32 and POSIX have bitten us — document new ones
here as you hit them so the next person (or the next session) doesn't
rediscover them from scratch.

### Input / Keybindings

**Alt+Enter doesn't insert a newline** — Windows Terminal (and mintty) grab it
for fullscreen before prompt_toolkit sees it. Use **Ctrl+Enter** instead (the
CLI binds it to newline on Windows; raw Ctrl+J does the same, harmlessly).
To inspect how your terminal reports a keystroke, run
`python scripts/keystroke_diagnostic.py` from the repo root.

### Config / Files

**HTTP 400 "No models provided" on first run** — `config.yaml` was saved with
a UTF-8 BOM (Notepad does this). Re-save as UTF-8 without BOM;
`hermes config edit` writes correctly.

### `execute_code` / Sandbox

**WinError 10106** from the sandbox child process — it can't create an
`AF_INET` socket. Root cause is usually Hermes's env scrubber dropping
`SYSTEMROOT`/`WINDIR`/`COMSPEC` (Python's `socket` needs `SYSTEMROOT` to find
`mswsock.dll`), not a broken Winsock LSP. The `_WINDOWS_ESSENTIAL_ENV_VARS`
allowlist in `tools/code_execution_env.py` covers it; if you still hit it,
echo `os.environ` inside an `execute_code` block to confirm `SYSTEMROOT` is set.

### Testing on Windows

Prepare the checkout through PM first. With its Python 3.14, build an independent
test environment at a fresh path:

```powershell
python -m pm.build_env --source . --out .venv --group dev --group test
```

The output must not exist. Before regeneration, stop its processes and explicitly
remove only that disposable environment. Do not install into the application
payload or modify a selected dependency generation.

Run the canonical runner through Git Bash:

```bash
scripts/run_tests.sh tests/foo/test_bar.py -v --tb=short
```

The runner discovers `.venv/Scripts/python.exe`, clears credentials and
`PYTHONPATH`, and isolates each test file. For an external test environment,
set `HERMES_PYTHON` to its Python executable. PM shell activation alone does
not supply pytest after the runner clears `PYTHONPATH`.

### Path / Filesystem

**Line endings.** Git may warn `LF will be replaced by CRLF`. Cosmetic — the
repo's `.gitattributes` normalizes. Don't let editors auto-convert committed
POSIX-newline files to CRLF.

**Forward slashes work almost everywhere.** `C:/Users/...` is accepted by
every Hermes tool and most Windows APIs. Prefer forward slashes in code
and logs — avoids shell-escaping backslashes in bash.

**Native `.exe` args need native paths.** MSYS path translation is off for
native Windows programs, so pass `C:/...` forward-slash absolutes to
native download/unpack outputs and file writes.
Bare `/tmp/...` and MSYS-style paths fail for native binaries (write error 23);
use `C:/Users/<user>/AppData/Local/hermes/cache/scratch/...` for scratch a
native tool must read.

### Installers that refuse git-bash

**Piped shell installers may abort on MINGW/MSYS/CYGWIN** with a "run inside
WSL" error while this machine has no WSL distro and PowerShell is
unavailable. Replicate the vendor native Windows installer by hand in bash:
fetch the release-metadata tag, download the Windows zip plus `checksums.txt`
over HTTPS using native `C:/` output paths, verify with `sha256sum -c`,
unpack, and copy the bundle (keeping existing config and credentials in
place). Confirm with the installed binary `--version` before touching PATH.

### Persisting PATH without PowerShell

Prepend the install dir for the live shell and persist via the `setx`
helper: read the current user value with a registry query under
`HKCU\Environment`, prepend the new `C:\Users\<user>\.<tool>;` entry,
and save with `setx`. Check the new length first — `setx` truncates
an over-long value without warning.

### Browser login from a non-interactive terminal

Prefer the CLI no-wait login flag to print the URL plus confirmation code,
show both to the user and have them verify the code matches in the browser,
then run the poll/wait variant as a background process with
completion notify (pending logins typically live about 10 minutes). Re-issue
the no-wait login for a fresh key when it expires; never paste or request tokens
in chat.
