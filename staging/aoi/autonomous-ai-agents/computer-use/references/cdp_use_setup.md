# cdp_use setup for Hermes browser_exec

The `browser_exec` tool drives a headless Chromium via CDP and requires the
`cdp_use` Python package. On this Hermes installation it must be importable
from the browser-harness venv, not just the system Python.

## Install

Locate the Hermes browser-harness venv (default profile):

```
C:\Users\<user>\AppData\Local\hermes\installs\*\environments\*\venv
```

The venv ships without pip. Bootstrap it first, then install:

```powershell
& "C:\Users\<user>\AppData\Local\hermes\installs\*\environments\*\venv\Scripts\python.exe" -m ensurepip --default-pip
& "C:\Users\<user>\AppData\Local\hermes\installs\*\environments\*\venv\Scripts\python.exe" -m pip install cdp_use
```

## Restart the daemon

The browser-harness daemon (`browser-use.exe`) loads site-packages at
startup. After installing `cdp_use`, terminate it so Hermes starts a fresh
daemon on the next `browser_exec` call:

```powershell
taskkill /PID <browser-use.exe PID> /F
```

## Verify

```powershell
& "<venv>\Scripts\python.exe" -c "import cdp_use; print(cdp_use.__version__)"
```

If the import succeeds, `browser_exec` should work on the next call.

## Why this is needed

`browser_exec` runs through `browser-harness`, which executes in its own
isolated venv. Installing `cdp_use` only into the system Python (or a user
site-packages) does not make it visible to the daemon. The venv path varies
by Hermes install, so locate it under `$LOCALAPPDATA\hermes\installs\*`.
