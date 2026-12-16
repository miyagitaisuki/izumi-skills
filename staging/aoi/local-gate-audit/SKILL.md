---
name: local-gate-audit
description: "Audit and time a repo's local gate suite with logs."
version: 1.0.0
author: Aoi (Hermes Agent)
license: MIT
metadata:
  hermes:
    tags: [gate-audit, quality-gates, rust, timing, logging]
    related_skills: [ci-red-triage, rust-skills]
---

# Local Gate Audit

## When to Use

Use when the user asks to run/measure all local quality gates for a repo, compare gate speed/reliability, triage a red gate, or produce an audit report for another agent/CI. For a single build/test or a CI red run, use `rust-skills` or `ci-red-triage` instead.

## Standing Rules

- Measurement-only by default: do not edit source, commit, push, merge, or install/uninstall tools unless the user asks.
- Do not kill or stop the user's running processes to unblock a build; ask, or use an isolated target directory.
- Record exact command, exit code, wall time, and raw log for every gate; never infer status from a partial tail or memory.
- Keep official runs separate from diagnostic reruns; never overwrite an official log/summary.
- Confirm every gate command/script exists and matches the repo's current convention before running; a stale gate list produces false reds.
- Classify each red gate before editing: obsolete command, environment/PATH, stale build artifact, resource lock, real source failure, or dependency/license finding.
- Run Cargo gates sequentially when they share a target dir; parallelize only independent/read-only gates or isolated targets, under the user's RAM/CPU limits.
- Honor user-set caps (e.g., 25 min per test); on timeout, stop, record how far it ran, and do not leave it hanging.

## Procedure

1. **Read the contract.** Read README/AGENTS/CI config for the authoritative gate list. For each gate, check the command and its file/script exist (`command -v`, `Test-Path`, `git ls-files`). If a command points to a removed/renamed file, record "obsolete" and locate the current replacement; do not substitute it silently as the official gate.
2. **Baseline.** Capture `git rev-parse HEAD`, `git log -1 --oneline`, `git status --short`, tool versions, `PYTHONPATH`/`PYTHONHOME`, target dir, and processes that may lock build outputs. Save to `00-baseline.txt`.
3. **Run sequentially.** One gate at a time; write `NN-name.log` with CMD, start/end UTC, exit, elapsed ms, status. Use `env -u PYTHONPATH -u PYTHONHOME` with options before assignments; use absolute tool paths when PATH is fragile. Add a watchdog per long gate; on timeout, keep the partial log and record the stage reached.
4. **Summarize.** Write `summary.tsv` (gate, command, exit, elapsed_ms, status) and a progress log; preserve invalid attempt logs and label them.
5. **Triage reds.** Use `references/gate-triage.md`. Rule out harness/environment/stale-artifact/lock causes before calling it a source failure. If a test gate is red, rerun with `--no-fail-fast` on the same target before concluding the suite; the default stops at the first failing target. A clean rerun that still fails is the finding; a rerun that passes proves the first run was invalid.
6. **Rerun diagnostics** in a separate target/log when the official run was invalidated (harness, PATH, lock, stale artifact). Label "diagnostic"; keep official logs intact.
7. **Report.** Use `templates/gate-report.md`: metadata/baseline, one row per gate (command, time, exit, status, main issue), findings with file:line, reruns, bottlenecks, preliminary optimizations, and explicit "not run / why".

## CI-parity baseline (non-Rust repos)

The CI workflow file is the contract, not the repo README:

- Copy the install line and the test command verbatim, and run from the same
  working directory the workflow uses (`working-directory: qbank` →
  `python -m pytest tests -q` from inside `qbank/`, not the repo root).
- Pin the venv to CI's interpreter (`uv venv .venv --python 3.12`) and install
  exactly the CI package list. A host Python that differs from CI yields a
  false baseline in both directions.
- Strip inherited env before running:
  `env -u PYTHONPATH -u PYTHONHOME .venv/Scripts/python.exe -m pytest tests -q`.
- Report pass/fail counts, warnings, elapsed time, and exit code — not just
  "green". A warning-only `SyntaxWarning: invalid escape sequence` is a
  cleanup item: name `file:line`, do not call it a failure.
- Clone shallow into the scratch dir (`--depth 1`) for a read-only baseline;
  never run the suite inside the user's working tree.

## Pitfalls

- Put `env` options before assignments (`env -u PYTHONPATH -u PYTHONHOME PATH="$PATH" cmd`); after an assignment, `env` treats the next flag as the command and exits 127.
- A gate that dies during compile/link before running tests is not a test result; report the stage (compile/link/test) and exact error.
- If the source defines an item/type/field but the compiler says it is missing, suspect stale Cargo artifacts/fingerprints: `cargo clean -p <crate>` and rerun before editing code.
- A running debug binary can lock `target/debug/<bin>`, so build/test fails to remove/replace it; use an isolated `CARGO_TARGET_DIR` or ask the user to stop the process. Never kill their process unilaterally.
- Tools that spawn `git` need a PATH the cargo/build can execute; on MSYS/Windows mixes, a Windows-style PATH can produce "program not found" or access denied. Inherit the login-shell PATH and strip only `PYTHONPATH`/`PYTHONHOME` (`env -u PYTHONPATH -u PYTHONHOME <cmd>`) — never replace PATH with a hand-built minimal one, which silently breaks native child-process lookup. Prepend the Git-for-Windows dir first (`PATH="/c/Program Files/Git/cmd:$PATH"`): an MSYS `git` earlier in PATH resolves for native children as Access denied while real Git for Windows spawns fine. Log the exact PATH in the baseline.
- Timings include compile/link; a fast red gate may be cheap but non-representative. Report stage and elapsed separately when the log shows them.
- Do not let a diagnostic rerun overwrite the official log/summary; keep `reruns/` and cite it.
- A test failure that names a real run/override/ID from the user's workspace is usually default-state leakage (DB/path/cache), not a product bug: compare what the test passes with what the code resolves by default, then rerun with isolated temp state before classifying.
- A gate command missing from the tree may have been removed intentionally by a prior refactor; check `git log`/`git ls-files` and label it OBSOLETE instead of restoring it or calling it a regression.

## Report

Use `templates/gate-report.md`. Minimum: metadata/baseline, per-gate table, findings with file:line, reruns/diagnostics, bottlenecks, optimization suggestions, and "not run / why".

## Support

- `references/gate-triage.md` — red-gate decision table.
- `templates/gate-report.md` — report skeleton.
