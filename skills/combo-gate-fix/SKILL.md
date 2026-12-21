---
name: combo-gate-fix
description: "Orchestrate a fast, disciplined gate-fix pipeline for a repository: local-gate-audit -> code-implementer (with rust-skills when Rust is touched) -> con-do -> cmp. Use when the user asks to run combo-gate-fix, diagnose failing or slow local gates and fix them straight through to PR merge, or run a single-pass maintenance fix."
---

# combo-gate-fix

## Summary

Type: Pipeline. Chains `local-gate-audit`, `code-implementer`, `rust-skills` (conditional), `con-do`, and `cmp` into one streamlined workflow to detect failing or slow local gates, fix them cleanly, verify with independent QC, and ship the PR.

## When to Use

- The user invokes `combo-gate-fix` or asks to check local gates, fix any red checks or regressions, and merge in one pass.
- CI or local build/lint/test gates are failing or drifting and the scope is bounded to restoring green gates.

## When NOT to Use

- Broad architectural audits across an entire codebase (use `combo-repo-debt`).
- Multi-feature development or risky refactors requiring upfront Q&A and contract locking (use `combo-repo-refactor`).
- Benchmark-only gate timing with no edits desired (use `local-gate-audit` directly).

## Agent Contract

- **Input**: Target repository path or name, optional specific gate subset (e.g. rust, js, python, ci), and whether to auto-merge once CI is green.
- **Output**: Local gate audit log with timings, minimal fix diff + tests, `con-do` PASS report, merged PR with green CI, and cleaned local branch.
- **Required Tools**: `lookup_skills`, local repo tools (FxckMcp or workspace shell), Git/GitHub CLI (`gh`), and child skills listed in Call Graph.
- **Cost**: Low to Medium.
- **Execution Time**: 5 to 20 minutes depending on gate and CI runtime.

## Call Graph

Load child skills on demand via `lookup_skills`:

1. Stage 1: `local-gate-audit`
2. Stage 2: `code-implementer` (plus `rust-skills` whenever `.rs` or `Cargo.toml` files are modified)
3. Stage 3: `con-do`
4. Stage 4: `cmp`

## Steps

1. **Audit Local Gates**: Load `local-gate-audit` via `lookup_skills` and run the repository's local gate suite with timing logs.
2. **Triage Result**:
   - If all gates already pass and no slow-gate target was requested, report the green summary with timings and stop cleanly without creating an empty PR.
   - If failures require breaking API changes, schema migrations, or out-of-scope refactors, pause and ask the user before editing.
   - Otherwise, proceed directly to Stage 2 on a dedicated `fix/...` branch.
3. **Implement Minimal Fix**: Load `code-implementer` (and `rust-skills` if Rust code is affected). Fix only the root causes surfaced in Stage 1 with minimal diff and regression tests.
4. **Re-run Local Gates**: Re-run the affected gates and confirm exit code 0 with no new warnings or regressions.
5. **Independent QC**: Load `con-do` via `lookup_skills`, inspect the diff and test output, auto-fix any Blocker/Warning, and confirm `PASS`.
6. **Ship and Clean**: Load `cmp` via `lookup_skills` to commit, push, watch CI until green, merge PR, clean temporary artifacts/merged branches, and update the ledger.

## Gate Rules Between Stages

- Keep fixes strictly scoped to the failing or targeted gates; do not bundle unrelated cleanups.
- Never skip Stage 4 re-verification or Stage 5 (`con-do`) before calling `cmp`.
- Pause for user approval before `cmp` merge only if the user asked to review before merging or if the fix unexpectedly grew beyond a localized patch.

## Dependency Risk

- **Risk Level**: Low to Medium. Depends on child skills (`local-gate-audit`, `code-implementer`, `rust-skills`, `con-do`, `cmp`), local toolchains (Rust/Bun/Python), and GitHub CI.
- **Fallback**: If a gate depends on offline external services or GPU resources unavailable in the current session, isolate the runnable gates, document the skipped gate explicitly, and ask before merging.

## Example Input and Output

- **Input**: "Chay combo-gate-fix tren izumi-studio-rust."
- **Output**: Local gate timings identify a failing TS check -> minimal fix + test on `fix/...` branch -> all local gates green -> `con-do` PASS -> PR merged with green CI.

## Gotchas

- Always verify the checked-out branch before committing so gate fixes never land accidentally on an unrelated feature branch.
- On Windows, avoid piping `git commit` through `head` or `tail`, and never run `git clean -fdx`.

## Sources

- Internal SSOT skill specifications in `miyagitaisuki/izumi-skills` (`local-gate-audit`, `code-implementer`, `rust-skills`, `con-do`, `cmp`).
- Standard red-green-refactor and CI gate-restoration workflow.
