# Windows git/gh auth and PR/CI reads (IZUMI_STUDIO_RUST)

Use when `git push` or `gh` fails on this machine, or when a watched CI run does not tell the whole story.

## Git push with a `gh` token

Symptom: `https://<user>:<token>@github.com/...` returns `Invalid username or token. Password authentication is not supported for Git Operations`, even though `gh api` and `git ls-remote` with the same token work.

Working recipe (no `-u`, no credential stored in `.git/config`):

```bash
TOKEN=$(gh auth token)
B64=$(printf 'miyagitaisuki:%s' "$TOKEN" | base64 -w0)
git -c credential.helper= -c "http.extraHeader=Authorization: Basic $B64" push origin HEAD:<branch>
git ls-remote --heads origin <branch>   # verify the remote head
```

Alternative — token directly in the URL (worked on this machine; simpler, but some transports mangle URL userinfo):

```bash
GIT_TERMINAL_PROMPT=0 git -c credential.helper= push "https://x-access-token:$(gh auth token)@github.com/miyagitaisuki/IZUMI_STUDIO_RUST.git" HEAD:<branch>
```

- `-c credential.helper=` disables the interactive selector; without it the push can hang on a credential prompt with no TTY.
- `GIT_TERMINAL_PROMPT=0` prevents the credential helper from blocking on an interactive prompt.
- Test with `push --dry-run` first if you are unsure; a successful read does not prove write access.
- Never echo the token or put it in a committed file, PR body, or log.

## `gh` flags and reads

- `gh run watch <id> --repo <owner>/<repo> --exit-status` — this build has no `--exit-code`; passing it exits with a usage error before watching.
- `gh run watch` can fail with `failed to determine base repo: failed to run git: Access is denied` (WindowsApps git shim, no TTY). Workaround: poll CI status via the API instead:

```bash
gh api repos/<owner>/<repo>/actions/runs?branch=<branch> --jq '.workflow_runs[] | [.id, .status, .conclusion] | @tsv'
```

- `gh pr view` can fail with `git ... Access is denied` when it shells out to an unexpected git executable. Read the PR with the API instead:

```bash
gh api repos/<owner>/<repo>/pulls/<n> --jq '{number,draft,head:.head.sha,base:.base.ref,mergeable}'
```

- `gh run list --commit <sha> --json workflowName,status,conclusion` shows every workflow for a SHA. A watched workflow can pass while another is still running or failed; require all `success` and zero `failure`/`cancelled` before reporting green.
- `gh run list --commit <sha>` can return empty for the first several seconds after a push; re-check once before concluding no CI ran.

## Push checklist

- [ ] Remote head SHA equals local `HEAD` (`git ls-remote --heads origin <branch>`).
- [ ] PR is in the intended draft state (`draft: true/false` via `gh api`).
- [ ] Every workflow for the head SHA is `success`; no failing/cancelled checks.
- [ ] PR body states only checks that actually ran, and names the environment limits that remain (e.g. a crate excluded by CI).