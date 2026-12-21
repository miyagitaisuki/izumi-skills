---
name: combo-repo-refactor
description: "Orchestrate a high-discipline refactor or major feature upgrade pipeline: plan-care -> dau-gau -> can-than + code-implementer (with rust-skills when Rust is touched) -> con-do -> cmp. Use when the user asks to run combo-repo-refactor, plan and execute a large refactor or upgrade with strict contract lock, or chain discovery, plan lock, strict execution, QC, and PR merge."
---

# combo-repo-refactor

## Summary

Type: Pipeline. Chains `plan-care`, `dau-gau`, `can-than`, `code-implementer`, `rust-skills` (conditional), `con-do`, and `cmp` to take a major repository refactor or upgrade from structured Q&A and Plan Lock through strict execution, independent QC, and verified release.

## When to Use

- The user invokes `combo-repo-refactor` or asks to plan, lock, build, QC, and ship a major refactor, migration, or multi-module upgrade.
- Edge cases, backward compatibility, or architectural trade-offs must be settled explicitly before writing code.

## When NOT to Use

- Small gate or bug fixes where requirements are already obvious (use `combo-gate-fix`).
- Discovering unknown tech debt from scratch without a planned upgrade goal (use `combo-repo-debt`).
- Early open-ended software ideation with no repo implementation yet (use `brainstorm-phan-mem` or `lung-suc`).

## Agent Contract

- **Input**: Target repository path or name, refactor/upgrade goal (or path to a `HANDOFF` / roadmap doc), and constraints.
- **Output**: Approved plan from `plan-care`, locked `dau-gau` contract (REQ IDs), strictly scoped implementation + tests, `con-do` PASS verdict, merged PR with green CI, and updated repo ledger.
- **Required Tools**: `lookup_skills`, `ask_question` (for `plan-care` choices), local repo tools (FxckMcp or workspace shell), Git/GitHub CLI (`gh`), and child skills listed in Call Graph.
- **Cost**: High (interactive discovery, multi-file edits, full test suite, QC, and CI).
- **Execution Time**: 20 to 60 minutes (recommended as 2 clean beats for large refactors).

## Call Graph

Load child skills on demand via `lookup_skills`:

1. Stage 1: `plan-care`
2. Stage 2: `dau-gau`
3. Stage 3: `can-than` + `code-implementer` (plus `rust-skills` whenever `.rs` or `Cargo.toml` files are modified)
4. Stage 4: `con-do`
5. Stage 5: `cmp`

## Steps

### Beat 1: Discovery and Contract Lock

1. Load `plan-care` via `lookup_skills`. Read any referenced `HANDOFF` or architecture docs and ask structured multiple-choice questions (with recommended defaults) to close all edge cases and backward-compatibility decisions.
2. Once the user answers, load `dau-gau` via `lookup_skills` to freeze the execution contract (max 22 lines, measurable REQ PASS/FAIL criteria, anti-shortcut rules, and hard stop conditions).
3. **Mandatory Human Gate (Pause 1)**: Confirm the locked `dau-gau` contract with the user before modifying repository files.

### Beat 2: Strict Execution, QC, and Release

4. Load `can-than` and `code-implementer` via `lookup_skills` (plus `rust-skills` if Rust files are in scope).
5. Create a dedicated feature/refactor branch and execute strictly according to the locked REQ list (R1, R2, ...) without adding out-of-scope work or skipping verification steps.
6. Run full relevant unit, integration, lint, and type-check suites and confirm exit code 0.
7. Load `con-do` via `lookup_skills` to audit every REQ in the `dau-gau` contract against the actual diff and test evidence. Auto-fix any Blocker/Warning and re-verify until `PASS`.
8. Load `cmp` via `lookup_skills` to commit, push, watch CI until green, merge PR, clean temporary/build artifacts and merged branches, and record the release in the repo ledger.

## Gate Rules Between Stages

- Never write production code before Beat 1 finishes with an approved `dau-gau` contract.
- During Beat 2, if a hidden dependency or scope expansion appears that violates the Plan Lock, stop and surface the option to the user instead of silently expanding scope.
- Never call `cmp` until every REQ in the `dau-gau` contract is verified PASS by `con-do`.

## Dependency Risk

- **Risk Level**: Medium. Depends on child skills (`plan-care`, `dau-gau`, `can-than`, `code-implementer`, `rust-skills`, `con-do`, `cmp`), local build environment, and GitHub CI.
- **Fallback**: For very large refactors (more than 20 files or multi-PR migrations), split Beat 2 into numbered PR milestones, running `con-do` and `cmp` at the end of each milestone while preserving the same `dau-gau` master contract.

## Example Input and Output

- **Input**: "Chay combo-repo-refactor tren izumi-studio-rust de tach module renderer theo HANDOFF."
- **Output**: Structured `plan-care` Q&A -> locked `dau-gau` contract -> strict `can-than` + `code-implementer` execution -> `con-do` PASS on all REQs -> PR merged with green CI and cleaned repo.

## Gotchas

- Do not skip `can-than` in Beat 2; it enforces zero scope creep against the `dau-gau` lock while `code-implementer` handles clean diffs and tests.
- Keep `README.md` changelog and repo-specific doc sync rules updated before running `cmp` so PR doc-check gates pass on the first run.

## Sources

- Internal SSOT skill specifications in `miyagitaisuki/izumi-skills` (`plan-care`, `dau-gau`, `can-than`, `code-implementer`, `rust-skills`, `con-do`, `cmp`).
- Standard design-lock and milestone-gated refactoring methodology.
