---
name: izumi-studio-rust-pr
description: "Use when landing a Rust feature PR in IZUMI_STUDIO_RUST."
version: 1.3.0
author: Aoi (Hermes Agent)
license: MIT
metadata:
  hermes:
    tags: [izumi-studio-rust, rust, pr, pipeline, qc, cargo, github]
    related_skills: [rust-skills, izumi-talk-rules, ci-red-triage, github]
---

# IZUMI_STUDIO_RUST Rust Feature-PR Pipeline

Use when asked to apply a feature patch to `IZUMI_STUDIO_RUST` (`D:\AI\izumi-studio-rust`, GitHub `miyagitaisuki/IZUMI_STUDIO_RUST`) and open a Draft PR — the recurring "Chặng 6.x" work: a new Rust module in a crate (often `izumi-hub`), ported from a Python equivalent under `hub/`.

Rules, guardrails, and the full CI gate list live in the repo `AGENTS.md`/`CLAUDE.md` — follow those. This skill is the end-to-end workflow and its pitfalls, not a restatement of the rules.

## When to Use
- The user asks to apply a patch to `IZUMI_STUDIO_RUST`, run the QC gates, and open a PR (e.g. "PR 6.2b: `izumi-hub::logpump`").
- Landing a new Rust module in any crate of this repo, especially one ported from `hub/`.
- **Preflight:** confirm the PR the task depends on is merged on `origin/main` (`git pull --ff-only`, then inspect the log for the merge commit); if it is still open or draft, stop and report before editing — never work from a base the task assumes is merged.
- **Do not use** for `IZUMI_TALK_RUST` (a different repo — use `izumi-talk-rules`).

## Workflow (in order)

### 1. Locate the patch
- The user names a patch under `D:\AI\`. It may be versioned (e.g. `pr-6.2b-hub-logpump-v2.patch`). If the exact name isn't found, list `D:\AI\` for the matching variant and use it — do not guess the contents.

### 2. Isolated worktree (native Windows paths)
```bash
cd D:\AI\izumi-studio-rust
git fetch origin
git worktree add -b feat/<branch> D:\AI\izumi-wt-<name> origin/main
cd D:\AI\izumi-wt-<name>
git apply --check D:\AI\<patch> && git apply D:\AI\<patch>
```
- **Pitfall:** native `git` does not translate MSYS paths. Pass `D:\AI\...` (or `D:/AI/...`), never `/d/AI/...` — otherwise the worktree lands in the wrong place (e.g. `D:\d\AI\...`). If that happens: `git worktree remove --force <path>` then delete the stray dir.
- **Pitfall:** `git apply --3way` often leaves conflict markers in `crates/<crate>/src/lib.rs` (the module list already has a sibling module from an earlier PR). Resolve by keeping both `pub mod` lines in alphabetical order, then `git add` that file.
- **Pitfall:** run `--check` first. If `--3way` fails on missing/blob-less index entries (placeholder `index` hashes), fall back to plain `git apply` — the hunk content is what matters. Patches are often not rustfmt-clean: apply, then `cargo fmt --all`, and keep the formatting in the same code commit. A patch can also introduce a syntax error (adjacent string literals, a brace left open while refactoring a helper): run `cargo check` immediately after applying so the error is attributed before fmt/clippy noise.
- **Pitfall:** `git apply --3way` can leave conflict markers in `README.md` when another PR merged a changelog line into `main` between branch creation and push. Resolve by keeping BOTH changelog lines in chronological order (older entry first), delete the `<<<<<<<`/`=======`/`>>>>>>>` markers, then `git add` the file before commit or `git rebase --continue`. If main has also EDITED the older line to append its hash, the conflict is modify/modify, not append/append: keep the main version of that older line (with its hash) and add the newer branch line after it — do not drop the hash.
- **Pitfall:** `format!(concat!("...{var}...", ...))` does not compile — `concat!` only accepts string literals and cannot interpolate variables. A `git apply`d patch can carry this error; run `cargo check`/`cargo clippy` right after applying and fix it to positional `format!("{:.2}", var, expected, drift, tolerance)`.

### 3. Review the new module (load `rust-skills`)
For a ported module, verify:
- Zero `unwrap()`/`expect()`/`panic!()`/`todo!()`/`unimplemented!()` in `src/`.
- Every `.clone()` has `// CLONE_REASON:` on the line immediately above.
- Every `unsafe` has `// SAFETY:`.
- Windows-safe file handling (close handles before rename; replace-then-rename for rotation).
- Port parity: check each Rust std API name against the Python source (see Pitfalls below).

### 4. QC gates (per-crate)
From the worktree root, reusing the dependency cache for speed:
```bash
export CARGO_TARGET_DIR="D:/AI/izumi-studio-rust/target"   # optional: reuse cache
cargo fmt --all -- --check
cargo clippy -p <crate> --all-targets -- -D warnings
cargo test -p <crate>
RUSTDOCFLAGS="-D warnings" cargo doc -p <crate> --no-deps
powershell.exe -File .github/scripts/check_rust_guardrails.ps1
```
- **Arch script đã đổi:** `python .github/scripts/check_rust_arch.py` và `tools/test_architecture.py` đã bị xoá ở `0f421cf` (chặng 8 dọn 133 file `.py`); đừng gọi lệnh cũ rồi báo đỏ oan — guard hiện hành là `check_rust_guardrails.ps1`.
- **Rule:** fix only mechanical issues (formatting, comment placement). On any compile/logic failure, STOP and report the exact error log — do not paper over it.
- **Rubric guard ordering:** `check_rubric_guard.sh` diffs `origin/main...HEAD`, so before the first commit it reports “no protected files” and proves nothing. Commit the code, run it, then re-run after the docs commit.
- **Clippy argument count:** on `too_many_arguments` in a new helper, group the shared client/base/key into a small context struct instead of `#[allow(...)]`; the repo bans blanket allows and CI denies warnings.
- **Fresh-worktree false alarm:** if a test fails in a new worktree but passes in the main checkout, compare environments before blaming the patch — gitignored deps (e.g. `apps/opencut/apps/intro/node_modules`, root `node_modules`) are absent. Link/copy them, re-run the same test in the main checkout, and treat CI as the authority; a junction alone is not proof.
- The guardrails script is non-strict (passes with warnings), but confirm **0 warnings in the new file** — grep its output for the module name.
- **`bunx tsc --noEmit` TS2307 on bare imports:** if intro-app files import a bare specifier (e.g. `custom-kit`), the fix is a tsconfig `paths` entry **inside `compilerOptions`** — `exclude` cannot help, because tsc still compiles files pulled in via `import` from an included file (e.g. an auto-generated registry). Confirm with `bunx tsc --showConfig` that the mapping is picked up, then rerun tsc to green before blaming the patch.

### 4b. Logic-error pass (/con-do)
- Before committing, run `/con-do` on the full diff (default budget-saving mode) to catch logic errors and wrong-target bugs, not just compile/format issues.
- Fix every Blocker/Warning before commit; anything needing a product/author intent decision goes to "Cần người dùng quyết" — do not silently change behavior.
- If /con-do returns REJECT, stop: report the exact findings and do not commit/push.

### 5. Commit (two commits, matching the repo pattern)
1. `git add` only the code files; `git commit -m "feat(<crate>): thêm <module> (<ver>)"`.
2. Note the feature commit hash.
3. Append one line under `## 6. Lịch sử thay đổi` in `README.md` referencing the feature hash (`* **YYYY-MM-DD (`hash`):** Chặng 6 · <ver>: ...`). Commit as `docs: ghi <ver> vào Lịch sử thay đổi`.
- **Why two commits:** the README entry must reference the feature commit's hash, which only exists after that commit. Never write "Chưa commit" or a placeholder.
- **Every README lịch sử entry carries its commit hash:** any entry under `## 6. Lịch sử thay đổi` (including patch-supplied entries) must end with the commit hash, in the same format as the other entries (e.g. the merge commit hash `0f786fa`); a missing hash is a rule violation — if a merged PR's entry lacks it, append the merge commit hash via a follow-up docs commit on `main` (fast-forward push from a temp worktree).
- **CI enforcement:** every PR CI run checks `git diff --name-only "origin/$BASE...HEAD"` and fails the job "README lịch sử..." if `README.md` is not in the diff. A PR with only code changes will turn red until the README commit lands. Treat this as a hard gate, not optional documentation.
- Do **not** add an AI model name to `Co-Authored-By`. Author is the repo owner (`miyagitaisuki`).
- **Follow the user's commit plan:** if they specify exact messages/files (e.g. two commits, docs in the second), do that verbatim; don't add a third commit for a progress table or other docs unless asked. The repo's two-commit README-hash rule yields to an explicit single-commit instruction from the user.

### 5b. Docs/pack-only changes (rule docs, presets, templates, video pipeline)

No Rust code changes, but the repo ships a Drive pack for the Gemini App and CI still checks the README changelog:
- **Commit split (two commits):** commit 1 = doc/script/pack fixes **including the rebuilt pack folder**; commit 2 = a `README.md` `Lịch sử thay đổi` line with commit 1's hash. Never write "Chưa commit".
- **Pack sync:** rebuild the pack from repo sources, upload it, and remove retired files on Drive by ID — the upload never deletes and does not merge duplicate names. Recipe and pitfalls: `references/drive-pack-sync.md`.
- **Verify the synced pack, not the repo:** the repo may keep historical notes that mention a retired tool; the pack is what agents read, so that is where retired identifiers must be gone.

### 6. Push + Draft PR
```bash
git fetch origin
gh pr create --draft --title "..." --body-file <body> --head feat/<branch> --base main
```
- **Push pitfall:** `gh auth token` returns an OAuth (`gho_`) token here, so the `x-access-token:<token>` URL form is rejected with `Bad password`; that form is for GitHub App tokens. The form confirmed to land a push on this machine is the `gh` credential helper (no `-u`, no stored credential):
  ```bash
  GIT_TERMINAL_PROMPT=0 git -c credential.helper='!gh auth git-credential' push origin <branch>
  gh api repos/<owner>/<repo>/git/refs/heads/<branch> --jq .object.sha   # verify the remote head (prefers gh api: needs no git spawn, immune to the credential-helper hang)
  ```
  For the Basic-auth-header alternative and read fallbacks, see `references/windows-git-gh-auth.md`. A push that times out may still have landed: compare `git rev-parse HEAD` with the remote SHA before retrying, and do not re-push blindly.
- **Pitfall:** `git push ... HEAD:<branch>` via the raw token-in-URL form with `--force-with-lease` (no explicit ref) can be rejected `stale info` because the lease references the remote-tracking ref. Use `--force-with-lease=<branch>:<remote-sha>` explicitly, e.g. `--force-with-lease=feat/ch8-render-fail-closed-postcheck:8a4eddb...`.
- **PR pitfall:** `gh pr create` can hit a WindowsApps git-exec error; fall back to `gh api repos/<owner>/<repo>/pulls -f title=... -F body=@<file> -f head=... -f base=... -F draft=true`.
- **Draft PR does not start CI:** GitHub does not run `pull_request` workflows when a PR is first opened as draft. After opening the draft PR, run `gh pr ready <n> -R <owner>/<repo>` to mark it ready-for-review; only then do workflow runs appear for the head SHA and `gh run watch` has something to follow.
- **CI/reads pitfall:** `gh run watch` / `gh pr view` can fail with `git ... Access is denied` (WindowsApps git shim, no TTY) on this machine; pass `-R <owner>/<repo>` to `gh` commands run from a worktree, and poll CI instead:
  ```bash
  for i in $(seq 1 36); do
    s=$(gh api repos/<owner>/<repo>/actions/runs?branch=<branch> --jq '[.workflow_runs[] | {name,status,conclusion}] | tostring')
    echo "poll $i: $s"
    if echo "$s" | grep -qE '"conclusion":null|"status":"(queued|in_progress)"'; then sleep 25; else break; fi
  done
  ```
  Read PR state with `gh api repos/<owner>/<repo>/pulls/<n> --jq ...`; every workflow must be `success` with 0 `failure`/`cancelled` before reporting green. `gh pr checks` returning `no checks reported` means CI has not started — not green and not red; wait for a run for the head SHA before drawing a conclusion.
- **Run-list filters:** `gh run list --pr <n>` is not a valid flag (unknown flag). Use `-b <branch>` or `-c <commit-sha>` to find runs for a PR's head commit.
- Verify: `gh api repos/<owner>/<repo>/pulls/<n> --jq '{number,draft,head:.head.sha,base:.base.ref,mergeable_state}'`.

- **Red CI belongs to a run, not to a PR:** before fixing, confirm the failing run's head SHA is this PR's head. If the red run is on `main` or another branch (e.g. a service-test job timing out in an ffmpeg install step changed by an earlier PR), it is not this PR's gate — report the job name and propose the fix, and do not edit `.github/workflows/*` without explicit approval.

### 6b. Rebase onto `origin/main` when PR turns CONFLICTING

If `main` advances between push and review (README changelog appended by another PR), the PR becomes `mergeable: CONFLICTING`:

```bash
cd D:/AI/izumi-studio-rust
git fetch origin
git worktree add -B feat/<branch> D:/AI/izumi-wt-<name>-rebase origin/main
cd D:/AI/izumi-wt-<name>-rebase
git cherry-pick <head-sha>
# resolve README.md conflict: keep both changelog entries in chronological order, delete <<<<<<< / ======= / >>>>>>> markers
git add README.md
git cherry-pick --continue
GH_TOKEN=$(gh auth token)
GIT_TERMINAL_PROMPT=0 git -c credential.helper= push --force "https://x-access-token:${GH_TOKEN}@github.com/<owner>/<repo>.git" feat/<branch>
gh run watch <run-id> -R <owner>/<repo>   # re-watch CI after force-push
```

- **Pitfall:** the `git cherry-pick` README conflict is modify/modify (main appended its hash to the older line). Keep the main version of that older line (with its hash), then add the newer branch line after it — do not drop the hash.
- **Pitfall:** after force-push, CI re-runs on the new head SHA. `gh pr checks <n>` may still show old results until the new run completes — use `gh run watch` on the new run ID before reporting green.

### 7. Report
- Report the PR URL + head SHA. Note any open design questions (e.g. a behavior that intentionally deviates from the Python original).

### 8. Merge when the user asks
- Pre-merge gate: `gh pr checks <n> -R <owner>/<repo>` must show every check `success` (not `no checks reported`) and `gh api repos/<owner>/<repo>/pulls/<n> --jq '{mergeable, mergeStateStatus}'` must show `mergeable: true` / `CLEAN`. If `dirty`, `git fetch origin && git merge origin/main`, resolve the README conflict (keep the main version of the older changelog line with its hash, then the newer branch line), commit the merge, push, and re-check.
- Merge with a merge commit, not squash: `gh pr merge <n> -R <owner>/<repo> --merge` (or `gh api repos/<owner>/<repo>/pulls/<n>/merge -f merge_method=merge`). The repo records hashes in `README.md`, so squash would break that contract.
- After merge: `git fetch origin && git merge-base --is-ancestor <head-sha> origin/main` must succeed; then remove the temporary worktree if the task called for it. Do not delete the remote branch unless asked.
- If the user only asked to open a Draft PR, stop at ready/report — do not merge.

### 9. Ledger payload (Sổ Cái) after merge
- The project ledger lives outside the repo. Default: do not write it yourself — hand over the exact payload instead (section 7).
- Direct write is allowed only when BOTH hold: the Composio `googlesheets` toolkit shows ACTIVE for this machine AND the user explicitly asked to write the ledger. Procedure and pitfalls: `references/composio-ledger.md`.
- Collect after merge (or after the user merges): PR number, head SHA, merge-commit SHA + `mergedAt` (`gh api repos/<owner>/<repo>/pulls/<n> --jq '{number,head:.head.sha,merge_commit:.merge_commit.sha,mergedAt:.merged_at}'`), plus the final per-check state (`gh pr checks <n>` — every job with its conclusion, stating `skipping` explicitly rather than lumping it with `success`).
- If the merge was done by another session, label the handoff `NOTE` (not `MERGE`) so the keeper records attribution correctly.
- Append the payload to the report (section 7) with checked values only — never guess a check result or a hash.

## Pitfalls (porting Python → Rust)
- `pathlib.Path.with_name()` has no Rust equivalent — use `Path::with_file_name()`.
- `tokio::process::Command::creation_flags()` is an inherent method on Windows; importing `std::os::windows::process::CommandExt` triggers an unused-import error.
- `str::lines()` splits only on `\n` (strips a trailing `\r`); Python `str.splitlines()` splits on many more boundaries. Note the difference for `tail_file`-style ports.
- `status.code()` is `None` when the child is killed by a signal; pick a fallback (e.g. `unwrap_or(1)`) and document it.

## Verify before reporting done
- `git status --short` is clean.
- All QC gates returned exit 0.
- `gh api repos/<owner>/<repo>/pulls/<n>` shows the intended draft state and head SHA; `gh run list --commit <sha>` shows every workflow success.
- **Smoke-test `ci_changes.sh` (CI classification):** the script writes to `$GITHUB_OUTPUT`; on Windows bash `/dev/stdout` does not exist, so set `GITHUB_OUTPUT` to a real file:
  ```bash
  CI_CHANGED_FILES="crates/izumi-media/src/lib.rs" GITHUB_OUTPUT=/tmp/out.txt bash .github/scripts/ci_changes.sh pull_request main
  grep '^services=' /tmp/out.txt   # expect services=false
  CI_CHANGED_FILES="services/textts/tts.py" GITHUB_OUTPUT=/tmp/out.txt bash .github/scripts/ci_changes.sh pull_request main
  grep '^services=' /tmp/out.txt   # expect services=true
  ```
- Confirm every workflow for the head SHA is `success`; no `failure`/`cancelled` before reporting green.
- `gh pr checks <n> -R <owner>/<repo>` must list the checks (not `no checks reported`), and the PR must be `mergeable` if the user asked you to merge.