---
name: local-gate-audit
description: "Audit and time a repo's local gate suite with logs."
version: 1.1.0
author: Aoi (Hermes Agent)
license: MIT
metadata:
  hermes:
    tags: [gate-audit, quality-gates, rust, timing, logging, dead-code, mcp-eval]
    related_skills: [ci-red-triage, rust-skills, repo-auditor]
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

## Hybrid 3-Tier Repo Health & MCP Audit (Rust + TS/Remotion + MCP)

When asked for a full repository health audit (dead code, unused dependencies, deprecated APIs, Remotion rendering, or whether AI agents can correctly call MCP tools), organize checks into 3 cadence tiers and keep Tier 1 strictly read-only:

1. **Tier 1 — Fast / 0-token (every PR or post-refactor baseline):**
   - **Rust lint & deprecation:** `CARGO_BUILD_WARNINGS=deny cargo clippy` (catches `dead_code` and `deprecated`; on older Cargo, use `-D warnings`).
   - **Rust unused deps & unlinked `.rs`:** `cargo shear --deny-warnings --format=json` (read-only; never run `--fix` blindly — verify transitive feature crates, macros, and `build.rs`, then list intentional exceptions under `[workspace.metadata.cargo-shear]`).
   - **TypeScript / Remotion dead code:** `knip` with the official Remotion plugin (read-only; review dynamic entries invoked from Rust/CLI before deleting).
   - **MCP protocol & schema drift:** `@modelcontextprotocol/inspector --cli --method tools/list --format json` diffed against a committed snapshot (catches schema drift, `isError`, and stdout log pollution).
   - **Remotion smoke render:** `renderStill()` on frame `0` and `-1` with `onBrowserLog` + `logLevel: "verbose"` (catches JS/CSS/font/asset failures without encoding a full MP4).
2. **Tier 2 — MCP agent eval (after MCP, catalog, skill, or model changes):**
   - Run Promptfoo MCP provider with 5–10 golden scenarios asserting `context.metadata?.toolCalls` order and `is_error == false` (use `pingOnConnect` and `resetTimeoutOnProgress` for slow render tools). If repeated runs flake, improve tool **descriptions** before modifying handlers.
3. **Tier 3 — Deep logic verification (periodic or major refactors):**
   - `cargo mutants --in-diff` (or `-f <core_file.rs>`) on core crates (`izumi-gate`, `izumi-mcp`, parsers). Review `missed` mutants manually rather than enforcing a hard % score gate early.

## Pitfalls

- `rubric-guard` (`check_rubric_guard.sh`) reads static `GITHUB_EVENT_PATH`: adding a `rubric-approved` label and calling `gh run rerun` still uses the stale payload; trigger a fresh `pull_request` event (close/reopen PR or push a commit).
- Sparse checkouts missing gitignored media junctions will report `DRIFT: catalog/assets.manifest.json` on `catalog sync --check`; classify as environmental (do not overwrite the tracked manifest).
- Treat intentionally retired legacy gates/commands (e.g., `izumi pipeline blender-shots`, `izumi-stage-assets`, `check_rust_arch.py`, `workspace/gemini-drive-pack/`) as `OBSOLETE`, never as regressions.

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
