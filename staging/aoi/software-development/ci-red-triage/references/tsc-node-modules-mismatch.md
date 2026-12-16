# Node_modules TypeScript mismatch vs lockfile (izumi-studio-rust)

## Rule
When the repo runs TSX quality gates (`izumi-gate`) under Bun but `node_modules/typescript` diverges from `bun.lock` (e.g. 7.0.2 installed vs `typescript@5.9.3` locked), fix by replacing **only** `node_modules/typescript` (and its `.bin/tsc(.exe)`), never the lockfile, never package.json, never Rust gate code.

## Why
`bun x tsc` resolves TypeScript from `node_modules/typescript`, not from `package.json` ranges. TS 7 dropped `baseUrl`, so `crates/izumi-gate/src/tsc.rs:81` emits `baseUrl` → `tsc` errors `TS5102` and every gate Coder / approval TSX test fails even though Rust code is correct.

## Procedure (order matters)
1. **Confirm installed version:** `node -p "require('./node_modules/typescript/package.json').version"` → expect lockfile version (here 5.9.3).
2. **Confirm locked version:** `grep -n 'typescript@' bun.lock` → `typescript@5.9.3`.
3. **Confirm binary resolution:** `bun x tsc --version` → prints what `bun x` will actually run.
4. **Replace only `node_modules/typescript`:**
   - `mv node_modules/typescript <tmp>/typescript-<old-version>` (stash for rollback).
   - `npm pack typescript@<locked-version>` → `tar -xzf typescript-<ver>.tgz -C <tmp>/pkg` → `cp -r <tmp>/pkg/package node_modules/typescript`.
   - Repair `.bin/tsc(.exe)`: it points at `../typescript/lib/tsc.js` and must resolve. In this repo the reliable entry is `packages/line_cut/node_modules/.bin/tsc.exe` (tsc.exe 5.9.3) copied over `node_modules/.bin/tsc(.exe)`, then remove the old `.bin/tsc` shim and `bun x tsc --version` re-verified at root and `apps/opencut/apps/intro`.
5. **Run the gate:** `cargo test -p izumi-gate --test approve_tsx` → all pass.

## Pitfalls
- **Do not run `bun install` / `npm install typescript@<ver>`.** Those rewrite `bun.lock` and touch every dependent package — the user explicitly forbids rewriting the lockfile or dirtying files outside `node_modules/typescript`.
- **Do not write a JS shim with `require('../lib/tsc.js')` into `.bin/tsc`.** Node resolves `..lib` from `.bin/`, which does not exist; `tsc.exe` from `line_cut` is the stable native entry on this Windows host.
- **Do not verify only at root.** Run `bun x tsc --version` from `apps/opencut/apps/intro` too — Bun can hoist a different copy per workspace.
- **Gate test scope:** the two previously-failing TSX approval tests are `write_creates_approval_that_gate_accepts` and `prepare_lists_tsx_sorted_with_digest_and_writes_nothing` in `crates/izumi-gate/tests/approve_tsx.rs`. Pass them before declaring done.
- **Windows + MSYS terminal:** native tools (git, `tsc.exe`) need `C:/...`-style forward-slash paths; do not pass `/c/...` or `/tmp/...` to native .exe.
- **Only `node_modules/typescript` may change.** `bun.lock`, `package.json`, `crates/izumi-gate/src/*`, CI/gate config, and all `M`/`D` working-tree files stay untouched.

## Verification
- `./node_modules/.bin/tsc --version` == locked version.
- `bun x tsc --version` at root and intro == locked version.
- `cargo test -p izumi-gate --test approve_tsx -- --exact` → 4 passed, 0 failed.

## References
- `crates/izumi-gate/src/tsc.rs` — `baseUrl` emission at line 81, `run_tsc` spawns `bun x tsc --noEmit -p <cfg>`.
- `crates/izumi-gate/tests/approve_tsx.rs` — gate Coder / TSX approval tests.
- `bun.lock` — line with `typescript@5.9.3` integrity hash.
- `apps/opencut/apps/intro/package.json` — devDependency `typescript: "^5.9.0"`.
