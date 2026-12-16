# Gate triage: classifying a red gate

Use this when a gate exits nonzero and you must decide what kind of failure it is before editing code or declaring a repo finding.

| Signal in the log | Likely class | Check | Next step |
|---|---|---|---|
| `command not found` / exit 127 for the gate itself | Harness/runner error | Run the command directly with `set -x`; check `command -v`, `type`, `$PATH` | Fix the runner/env; do not blame the repo. |
| Gate command points to a missing file/script | Obsolete gate list (possibly intentional removal) | `Test-Path`/`ls`, `git ls-files`, `git log --oneline -- <path>` | Record obsolete; check whether removal was intentional; find the current replacement; keep the official command labeled obsolete; do not restore silently. |
| `failed to spawn git`, `program not found`, access denied on git | Environment/PATH spawn | `echo $PATH`; test the tool directly; check whether cargo is MSYS or Windows | Inherit the login-shell PATH and strip only `PYTHONPATH`/`PYTHONHOME` — never replace PATH with a hand-built minimal one, which silently breaks native child-process lookup; log exact PATH; rerun. |
| Compiler says a missing item/type/field, but source defines it | Stale Cargo artifact/fingerprint | `cargo clean -p <crate>`; rerun; if still failing, `cargo tree -i <crate>`, check features/cfg/re-exports/lock | If the clean rerun passes, the first run was invalid; if not, treat as a source/API finding. |
| `failed to remove target/debug/<bin>: Access is denied` | Resource lock | `tasklist`/`Get-Process` for the binary; check target dir | Use an isolated `CARGO_TARGET_DIR` or ask the user to stop the process; never kill unilaterally. |
| Build succeeds, 0 tests ran, or failure at link | Not a test result | Read stage lines (`Compiling`, `Finished`, `test result:`); check `--no-run`/target/locks | Report the stage, not "tests failed"; rerun with isolation if the run was invalid. |
| `unresolved link` / rustdoc warning with `-D warnings` | Doc comment syntax | Read the file:line; check brackets/backticks/intra-doc links | Escape/backtick the link; this is a real doc issue, not a compiler code issue. |
| deny/audit fails on git/network | Environment or network | Rerun with correct PATH/offline snapshot; inspect advisory output | If an advisory/license is real, fix manifest/deny config with justification; if spawn/network, fix environment. |
| Tool missing/version mismatch (ruff, python, etc.) | Environment | `command -v`, `--version`, module form; check repo `.venv` | Use the repo/module form if valid; record version; do not change code to accommodate a missing tool. |
| Test assertion failure | Real source/test failure | Read first `failures:` block; minimize; run targeted test; check env/services | Fix root cause, run targeted then full suite; do not broaden/rename tests to pass. |
| Test run stops at the first failing target | Partial result | Check for `--no-fail-fast`; rerun on the same target dir | Treat as partial; rerun `--no-fail-fast` before counting pass/fail. |
| Failure names real IDs/overrides/state from the user's workspace | Default-state leakage in test/code | Compare test inputs with what the code resolves by default (db/path/cache); rerun isolated | Classify as test isolation/default-state, not a product bug, unless it reproduces isolated. |
| Spawn/timeout test fails in ~0.00s (faster than any real spawn) | Child never spawned — environment, not product | Reproduce the spawn with a minimal probe (scratch `std::process::Command` binary or one-line python `subprocess.run`) under the current PATH vs the login-shell PATH | If the probe fails under the runner PATH and passes under the login PATH, the test is innocent: fix the runner env and rerun; do not touch source. |
| Gate passes implausibly fast or skips targets | Suspicious result | Check flags (`--workspace`, `--all-targets`), clean rerun, target dir | Treat as unverified; rerun clean before reporting green. |

Rule: the exit code names the gate, not the stage. Parse the log for `Compiling`/`Checking`/`Finished`/`test result:`/`error` to identify where it stopped.