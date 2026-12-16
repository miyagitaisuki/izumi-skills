# Pre-push verification order (izumi-studio-rust)

## Rule
Before pushing any branch, run QC in this fixed order and do not skip a step just because an earlier session already passed it:

1. `cargo fmt --all -- --check` — must be clean; apply `cargo fmt --all` first if a new `.rs` file was added.
2. `cargo clippy --all-targets --all-features -- -D warnings` — CI compiles with `-D warnings`, so any clippy warning fails the build.
3. `cargo test --workspace` (or the scoped gate, e.g. `-p izumi-gate`) — run the gate that covers the changed crate, then the full workspace as the final confirmation.

## Why
`-D warnings` turns clippy warnings into hard errors on CI. A file that compiled locally can still fail CI if fmt/clippy were not re-run after the last edit.

## Git hygiene
- Commit only the files belonging to the current task via pathspec (`git commit --only -m '...' -- <file>`); never sweep in pre-existing `M`/`D` working-tree changes.
- After commit, verify `git log -1 --stat` shows exactly the intended file(s), then run the workspace test once more before push.
- To push: confirm the remote branch does not already contain the commits (`git ls-remote origin <branch>` returns nothing or an older SHA). If remote tracking is missing, push with `-u`. On this Windows host the git credential helper may hang on an interactive prompt; prefer `git -c credential.helper=` + `GIT_TERMINAL_PROMPT=0` + token-in-URL, and never paste the token in prose.

## Pitfalls
- `cargo fmt --check` failing on a newly added bin file is common after adding a new crate binary; always fmt before clippy.
- Clippy `manual_checked_ops` on a hand-written division guard: replace with `std::num::NonZeroU32::new(a)` rather than `#[allow]`, since `-D warnings` rejects allow-attributes.
- `git push` on this Windows host can hang on `credential.helper=helper-selector` (no TTY). Use `git -c credential.helper=` + `GIT_TERMINAL_PROMPT=0` + token-in-URL, or set up the upstream once with `-u` so later `git push` resolves credentials from cache.
- A `git reset --soft HEAD~1` followed by `git commit --only` discards nothing staged for other tasks; verify `git diff --cached` only lists the intended file before committing.