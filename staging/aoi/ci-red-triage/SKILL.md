---
name: ci-red-triage
description: "When CI is red: find the gate, review code, fix root cause."
version: 1.0.0
author: Aoi (Hermes Agent)
license: MIT
metadata:
  hermes:
    tags: [ci, quality-gates, rust, triage, github-actions]
    related_skills: [systematic-debugging, github]
---

# CI Red Triage (Izumi-talk)

## When to Use

Use when the user says CI is red / failing, or asks me to handle a failing CI run. Standing rule: review the code and provide a concrete solution (diagnose root cause + propose/apply a fix), not just report the error.

## Repo & CI setup
- Repo: `miyagitaisuki/IZUMI_STUDIO_RUST` (private; `gh` authenticated as `miyagitaisuki`).
- Local checkouts: `D:\AI\izumi-studio-rust` (bản làm việc ổ D, HEAD `f131a6d`) và `C:\Users\miyag\IZUMI_STUDIO_RUST` (mirror); terminal chạy qua git-bash, dùng cú pháp POSIX, tool native cần path `C:/...`.
- Source of truth cho gate: `AGENTS.md`/`CLAUDE.md` + `.github/workflows/` trong repo — đọc trước khi triage; skill này chỉ là tóm tắt, CI có thể đã đổi (ví dụ gate 7 cũ `tools/test_architecture.py` đã bị xoá ở `0f421cf`).
- Local gate chuẩn hiện tại (7 gate): `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test --workspace`; `RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps`; `cargo deny check`; `ruff check .` (máy thiếu binary thì `python -m ruff check .`); guard kiến trúc hiện hành `.github/scripts/check_rust_guardrails.ps1` (thay cho file `.py` đã xoá).

## The gates (xem AGENTS.md/CI làm chuẩn; tóm tắt hiện tại)
1. `cargo fmt --all -- --check` — formatting
2. `cargo clippy --workspace --all-targets -- -D warnings`
3. `cargo test --workspace` (chạy thêm `--no-fail-fast` khi cần thấy hết lỗi; test đỏ mà log chỉ chết ở compile/link thì đó chưa phải kết quả test)
4. `RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps` (lỗi `unresolved link` là lỗi doc thật, ví dụ `[0,255]` phải backtick)
5. `cargo deny check` — license + advisory (lỗi `failed to spawn git` là lỗi PATH môi trường, rerun với git `C:\Program Files\Git\cmd` lên đầu PATH)
6. `ruff check .` (thiếu binary thì `python -m ruff check .`)
7. Guard kiến trúc hiện hành `.github/scripts/check_rust_guardrails.ps1` (file `tools/test_architecture.py` cũ đã bị xoá ở `0f421cf` — đừng báo đỏ oan)

Phân loại đỏ trước khi sửa (xem `local-gate-audit`): obsolete command | environment/PATH | stale artifact (`cargo clean -p <crate>` rồi rerun) | resource lock (`target/debug/<bin>` đang chạy → dùng `CARGO_TARGET_DIR` riêng, không kill process của thầy) | real source failure | test isolation (test đọc nhầm `workspace/opencut.db` thật → cho test dùng temp DB).

## Procedure
1. **Identify failing run**: `gh run list --workflow ci.yml --limit 10` — note run ID + commit.
2. **See which step failed**: `gh run view <run_id> --log` (prefer this; the API steps endpoint can 404 while the job is still starting). Note the gate number.
3. **Read the exact error** from the failing step's logs.
4. **Map gate → code** (table below), read the relevant source.
5. **Diagnose root cause** — fix the root cause, not the symptom; check sibling call sites for the same flaw.
6. **Provide the solution** — explain in 1–2 sentences; apply with `patch`/`write_file`; verify by running the relevant gate locally where possible.
7. **Report the actual result** — did the local check pass / did CI go green. Never claim success without real verification.

## Gate → likely code areas
- Gate fmt: file `.rs` chưa `cargo fmt` clean.
- Gate clippy: warning (unused, `unwrap`/`expect`, lint). Nếu compiler báo thiếu item nhưng source có định nghĩa → nghi stale artifact: `cargo clean -p <crate>` rồi rerun trước khi sửa code.
- Gate test: test fail thật; nếu log chỉ chết ở compile/link (ví dụ `failed to remove target\debug\izumi.exe — Access is denied` do exe đang chạy) thì đó là lock, chưa phải kết quả test — rerun với `CARGO_TARGET_DIR` riêng. Test fail mà log nhắc run/override ID thật trong workspace → nghi test isolation (default DB), không phải logic sản phẩm.
- Gate doc: lỗi `unresolved link`/rustdoc warning với `-D warnings`.
- Gate deny: dependency license/advisory; `failed to spawn git` = lỗi PATH, không phải advisory.
- Gate ruff/guardrails: lint Python hoặc rule `unsafe`/`SAFETY`, `thread::sleep`, `.clone()`/`CLONE_REASON`.
- Gate 3/4 (TSX gates via `izumi-gate`): `bun x tsc --noEmit` errors such as `TS5102` on `baseUrl` mean `node_modules/typescript` diverges from `bun.lock` (e.g. TS 7 installed vs `typescript@5.9.3` locked). Do NOT edit Rust gate code or `tsc.rs`; replace only `node_modules/typescript` to the locked version (see references/tsc-node-modules-mismatch.md).
- Before push: run QC in fixed order — `cargo fmt --all -- --check`, then `cargo clippy --all-targets --all-features -- -D warnings`, then `cargo test --workspace` (see references/pre-push-verification.md). Commit only the task's files via pathspec; do not sweep in pre-existing `M`/`D` working-tree changes.
- `git push` on this Windows host can hang on `credential.helper=helper-selector` (no TTY). Use `git -c credential.helper=` + `GIT_TERMINAL_PROMPT=0` + token-in-URL, or set up the upstream once with `-u` so later `git push` resolves credentials from cache.

## Rules
- Do NOT commit/push a fix unless the user explicitly asks (review = diagnose + propose; applying/pushing needs go-ahead, though the user has asked for it before).
- Repo uses conventional commits (`feat:` / `fix:` / `chore:`).
- Follow the `systematic-debugging` skill for the root-cause investigation once the failing gate is identified.