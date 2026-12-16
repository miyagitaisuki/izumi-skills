---
name: izumi-talk-rules
description: "Use when coding Izumi-talk: follow the repo's rules."
version: 1.0.0
author: Aoi (Hermes Agent)
license: MIT
metadata:
  hermes:
    tags: [izumi-talk, rust, architecture, guardrails, conventions, coding, ci]
    related_skills: [ci-red-triage]
---

# Izumi-talk Repo Rules & Architecture

> Legacy: skill này mô tả repo cũ `IZUMI_TALK_RUST` (`D:\AI\Izumi-talk`, dual-lane streaming). Dự án hiện tại là `IZUMI_STUDIO_RUST` (`D:\AI\izumi-studio-rust`) — source of truth là `AGENTS.md`/`CLAUDE.md` trong repo đó. Chỉ dùng skill này khi làm đúng repo cũ; task mới mặc định theo `izumi-studio-rust-pr` + `local-gate-audit` + `con-do`.

Use when coding in / modifying the Izumi-talk repo (`D:\AI\Izumi-talk`, GitHub `miyagitaisuki/IZUMI_TALK_RUST`). All Rust code must follow the **10 Rust Guardrails** + **11 CI Quality Gates**. Source of truth: `docs/IZUMI-TALK-CTO-ARCHITECTURE-ROADMAP-v1.1.md` and `README.md`. Repo is private — read from local checkout, never the web (404).

## 10 Rust Guardrails (Rules 1–10)
1. **Edition 2024** (Rust 2024).
2. **Zero `unwrap`/`expect`/`panic!` in business logic** — return `Result`/`Option`; the only panic hook is `fail-fast` in `main.rs`.
3. **Zero `unsafe`**.
4. **\u2264 500 LOC per module** (hard limit, enforced by CI Gate 10).
5. **Zero lock across `.await`** — never hold a `Mutex`/`RwLock` guard while awaiting.
6. **Every `tokio::spawn` has owner + cancellation token**.
7. **Public API has doc comments + examples**.
8. **No large clones** — use `Arc<str>`, `Cow<str>`, `&[u8]` (16 GB RAM discipline, Rule 2).
9. **YAGNI Trait Policy (ADR-007)** — only create a trait when \u2265 2 real implementations exist (e.g. `SttClient`: `WhisperHttpClient` + `MockSttClient`).
10. **Result-based error handling** — `AppError` via `thiserror` (context, source, recovery_hint); every state transition carries context + recovery suggestion.

## 11 CI Quality Gates (all must PASS before merge)
1. `cargo fmt --all -- --check`
2. `cargo clippy --all-targets --all-features -- -D warnings`
3. `cargo test --all-features` (includes doctests)
4. `cargo nextest run --all-features`
5. `cargo deny check` (license + vulnerability)
6. `cargo audit --db <db> --ignore RUSTSEC-2026-0459 --ignore RUSTSEC-2023-0071`
7. `cargo machete` (unused deps)
8. `cargo +nightly udeps --all-targets`
9. Benchmark regression check (skip if no `benches/`; < 5% drift vs baseline)
10. Static security, LOC \u2264 500 & guardrail scan (forbid `unsafe {`, `panic!(`, `todo!(`, `unimplemented!(`, `std::thread::sleep(`; each file \u2264 500 LOC)
11. Gitleaks secret scan (`.gitleaks.toml`)

Note: the doc's DoD calls these "10 CI Quality Gates" (it groups the static scan + gitleaks as one security gate); the real workflow runs 11 steps. `RUSTFLAGS="-D warnings"` — any clippy warning fails the build.

## Architecture (Dual-Lane Streaming)
- **Lane A (Input & Reasoning):** Mic (WASAPI/cpal) \u2192 Whisper CUDA \u2192 Bonsai 2.5 27B (8K realtime ctx).
- **Lane B (Voice & Presentation):** Bonsai SSE (segment Japanese sentences `。？！`) \u2192 AivisSpeech `:10101` \u2192 Audio Output + Sprite [E01\u2013E10].
- **Async Coach & State Machine:** off the latency path — grammar hints, expression suggestions, suggested reply, milestones, end-of-session summary.
- **Module layout** (`src-tauri/src/`): `main.rs`, `error.rs`, `config.rs`, `gpu/` (watchdog, lifecycle), `audio/` (capture, playback, vad_guard), `stt/` (whisper_client, prompt_builder), `llm/` (bonsai_client, segmenter, sanitizer), `tts/` (aivis_client, fallback), `conversation/` (state_machine, engine, coach, summary), `db/` (pool, lessons_repo, sessions_repo), `bridge/` (hermes_ingress), `commands/` (call_cmds, lesson_cmds, analytics_cmds).

## Hard Language Rule (ADR-006)
- **VI/Mixed input \u2192 100% JP NPC output.** The NPC ALWAYS answers in Japanese regardless of the learner's language. Vietnamese explanations go to the Coach Panel, not the NPC. Lane A (SSE) has `ctx 8K`, `thinking=OFF`, Hard Rule JP-only.

## Security Model
- **Network isolation:** all services bind `127.0.0.1` only; forbid `0.0.0.0` and public IPs. Local profile: `127.0.0.1`/`localhost`. Remote/Tailscale profile: CGNAT `100.64.0.0/10` only, on-demand via Hermes Agent / SSH.
- **SQL:** 100% sqlx parameterized queries; no SQL string concatenation.
- **Prompt-injection defense:** wrap learner utterance in `<learner_utterance>` tag; separate data from instructions; check output Japanese ratio before playing.
- **Hermes ingress:** strict JSON schema, \u2264 2 MB, block path traversal.
- **Supply chain:** lock `Cargo.lock`; must pass `cargo deny` + `cargo audit`.

## Testing Guardrails (coverage thresholds)
- Global \u2265 80%.
- Core Engine (audio, stt, llm, tts, db) \u2265 90%.
- Conversation State Machine (`conversation/state_machine.rs`) \u2265 95%.
- Tiers: Unit & Property (nextest); Contract & Mock Pipeline (wiremock); DB & Migration (keyset pagination \u2265 20ms, no N+1); Windows Hardware & Soak (Phase 5).

## Performance Gates
- Whisper ASR < 1,000 ms; LLM TTFT < 1,500 ms; Reply complete < 3,000 ms; TTS (1st sentence) < 1,000 ms; Peak VRAM < 14.0 GB (RTX 5060 Ti 16 GB).

## Definition of Done (per PR / feature)
1. 7-Pass Code Review done: Architecture \u2192 Concurrency \u2192 Memory \u2192 Error Handling \u2192 Performance \u2192 Security \u2192 Testability.
2. Rust Guardrails 1\u201310 followed.
3. All CI Quality Gates PASS.
4. Coverage thresholds met.
5. `README.md` + changelog updated before merge.

## Commit & Push to main

Local verification (all must PASS before commit): `cargo fmt --all -- --check`, `cargo clippy --all-targets --all-features -- -D warnings`, `cargo test --all-features`, `cargo nextest run --all-features`, `cargo test` + `cargo clippy` in `src-tauri`, `npm --prefix ui run build`. CI runs the full 11 gates on push.

Order matters — `git pull --rebase` fails with "cannot pull with rebase: You have unstaged changes" on a dirty tree, so commit before pulling:
1. `git fetch origin`.
2. If the working tree has changes: `git add -A` + commit first.
3. `git pull --rebase origin main`.
4. On a feature branch: `git checkout main` → `git merge --no-ff <branch> -m "merge: <description>"`; on conflict, resolve, then re-run `cargo test --all-features` + `cargo fmt --all -- --check` before finishing.
5. On main: commit directly.
6. `git push origin main`.
7. Report the latest CI run on main (see the `github` skill for the `gh api` query).

Pitfalls:
- Review untracked files via `git status --short` before `git add -A`: never stage credential files (e.g. `secret.json` holding an OAuth `client_secret`); add them to `.gitignore` — Gitleaks gate 11 will block them.
- Commit messages must describe what the diff actually contains; do not claim to "integrate" a package that is not present in the tree.

## DB Rules (ADR-005)
- SQLite (`sqlx`) WAL + Foreign Keys ON + bounded pool (max 4) + `busy_timeout 5000ms`.
- Keyset pagination (`WHERE id < ? LIMIT 50`); forbid deep OFFSET; no N+1.
- Backup: `VACUUM INTO` before migration + end of day; keep 7 daily + 4 weekly; `quick_check` on startup.

## Multi-Agent Workflow (Nagi → Drive → Aoi)
- **Nagi (Gemini Neon)** authors the code, then uploads it to the Google Drive folder: `https://drive.google.com/drive/folders/1G8PQcPBMMabDcpJX8NXm4tfedWWzazoN`.
- **Aoi (this agent)** is then asked to run the local verification suite, fix any build/test errors, and commit + push to `main` (see "Commit & Push to main").
- Before testing, **confirm the local checkout reflects Nagi's latest code** (it may arrive as uncommitted changes or a fresh sync). Run `git status --short`; if the tree is clean but the task references new code, ask the user how the Drive code reaches the working tree — do not guess or fabricate.
- Keep Aoi's diffs minimal: fix only the specific errors at the root cause, follow the 10 Guardrails; do not rewrite Nagi's authoring.

## When to Use
- Before writing or editing any Rust code in this repo: check the 10 Guardrails and 11 CI gates.
- Before pushing: ensure `cargo clippy -D warnings`, tests, and the static LOC/guardrail scan will pass; when CI is red, use `ci-red-triage` to review code and propose a fix.
- When adding a new module or trait: verify \u2264 500 LOC and \u2265 2 implementations for the trait.
- When handling user/learner input: enforce the Hard Language Rule (JP-only NPC output) and prompt-injection defense.
