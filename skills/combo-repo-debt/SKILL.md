---
name: combo-repo-debt
description: "Orchestrate the full technical-debt cleanup pipeline for a software repository: repo-auditor -> user P0/P1 sign-off -> dau-gau -> code-implementer (with rust-skills when Rust is touched) -> con-do -> cmp. Use when the user asks to run combo-repo-debt, audit and clean tech debt end-to-end, or chain repo audit, contract lock, implementation, QC, and PR merge."
---

# combo-repo-debt

## Summary

Type: Pipeline. Orchestrates an end-to-end technical-debt cleanup workflow across a repository by chaining `repo-auditor`, `dau-gau`, `code-implementer`, `rust-skills` (conditional), `con-do`, and `cmp` with one mandatory human sign-off gate before code changes.

## When to Use

- The user invokes `combo-repo-debt` or asks to audit a repo and immediately fix prioritized tech debt through PR merge.
- A repository needs structured P0/P1 triage before touching code, followed by disciplined implementation, independent QC, and clean release.

## When NOT to Use

- Quick local gate failure fixes with no full codebase audit needed (use `combo-gate-fix`).
- Large feature builds or architectural redesigns requiring deep upfront requirement discovery (use `combo-repo-refactor`).
- Read-only audits where no code edits or PR merges are wanted (use `repo-auditor` directly).

## Agent Contract

- **Input**: Target repository path or name, optional scope filter (sub-directory, crate, or priority tier such as P0-only), and optional auto-proceed rule.
- **Output**: Audit report (`.md`), locked `dau-gau` contract, tested code diff, `con-do` PASS verdict, merged PR link, clean working tree, and updated ledger entry.
- **Required Tools**: `lookup_skills`, local repo tools (FxckMcp or workspace shell), Git/GitHub CLI (`gh`), and child skills listed in Call Graph.
- **Cost**: Medium to High (multiple read/test passes plus CI wait).
- **Execution Time**: 10 to 30 minutes depending on repo size and CI runtime.

## Call Graph

Load child skills on demand via `lookup_skills` at each stage rather than improvising their rules:

1. Stage 1: `repo-auditor`
2. Stage 2 (after sign-off): `dau-gau`
3. Stage 3: `code-implementer` (plus `rust-skills` whenever `.rs` or `Cargo.toml` files are modified)
4. Stage 4: `con-do`
5. Stage 5: `cmp`

## Steps

### Phase 1: Audit and Scope Sign-Off

1. Load `repo-auditor` via `lookup_skills` and run a scoped codebase audit on the target repository.
2. Produce the prioritized P0/P1/P2 findings list with concrete file paths, risks, and effort estimates.
3. **Mandatory Human Gate (Pause 1)**: Present the top P0/P1 candidates and ask the user to confirm which items to fix in this batch (skip pause only if the user explicitly pre-authorized a bounded scope such as "fix all P0 items and ship").

### Phase 2: Contract, Implementation, QC, and Ship

4. Load `dau-gau` via `lookup_skills` and lock a concise contract (max 22 lines) with measurable PASS/FAIL criteria for the approved items.
5. Load `code-implementer` via `lookup_skills` (and `rust-skills` if Rust files are in scope). Implement only the locked items on a dedicated feature/fix branch with clean diffs and unit/smoke tests.
6. Verify local build, lint, and tests pass with exit code 0 before moving on.
7. Load `con-do` via `lookup_skills` and run an independent QC pass against the locked contract and diff. Auto-fix any Blocker or Warning and re-verify until `PASS`.
8. Load `cmp` via `lookup_skills` to commit, push, watch CI until all checks are green, merge the PR, clean up temporary/merged artifacts, and update the repo ledger.

## Gate Rules Between Stages

- Never enter Stage 3 without a locked scope (either user-confirmed at Pause 1 or explicitly pre-authorized in the initial prompt).
- Never enter Stage 5 (`cmp`) while `con-do` has unresolved Blockers or failing local tests.
- If the approved batch touches more than 15 files or spans multiple independent subsystems, recommend splitting into two sessions (Session 1: Audit + Contract; Session 2: Implement + QC + Ship) to keep context sharp.

## Dependency Risk

- **Risk Level**: Medium. Depends on child skills (`repo-auditor`, `dau-gau`, `code-implementer`, `rust-skills`, `con-do`, `cmp`), local shell/FxckMcp availability, and GitHub CI runners.
- **Fallback**: If CI runners are unavailable or `cmp` is blocked, stop after Stage 4 (`con-do` PASS) on the local branch and hand off the verified diff and commit-ready state.

## Example Input and Output

- **Input**: "Chay combo-repo-debt cho izumi-studio-rust, tap trung P0/P1 cua crates/izumi-gate."
- **Output**: Audit report for `crates/izumi-gate` -> user selects P0 items -> locked `dau-gau` contract -> clean diff + passing `cargo test` -> `con-do` PASS -> PR merged with green CI and cleaned branch.

## Gotchas

- Do not load all 6 child skills at once on Turn 1. Load Phase 1 first, then load Phase 2 skills after scope sign-off to preserve context budget.
- Never run `git clean -fdx` during Stage 5 cleanup; preserve untracked planning docs, contracts, and local build binaries.

## Sources

- Internal SSOT skill specifications in `miyagitaisuki/izumi-skills` (`repo-auditor`, `dau-gau`, `code-implementer`, `rust-skills`, `con-do`, `cmp`).
- Standard stage-gate CI/CD pipeline design (audit -> contract -> implement -> verify -> release).
