---
name: github
description: "GitHub via gh CLI: PRs, issues, reviews, repos, auth."
version: 2.0.0
author: Ben Barclay (benbarclay), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, gh, git, pull-requests, issues, code-review, repos, auth, ci]
    category: software-development
    related_skills: [codebase-inspection, requesting-code-review]
---

# GitHub

Work GitHub end to end with the `gh` CLI (REST fallback where noted): auth,
issues, the PR lifecycle, issue-to-PR delivery, code review, and repo
management. This skill consolidates six former skills; each workflow lives
complete in its reference file — ALWAYS read the matching reference before
starting that workflow, the body below only routes.

## Routing

| Task | Read first |
|---|---|
| Auth broken / new machine / token or SSH setup / gh login | `references/auth.md` |
| Create, triage, label, assign, close issues | `references/issues.md` |
| Branch, commit, open PR, watch CI, merge | `references/pr-workflow.md` |
| Carry an ISSUE to a verified PR (full delivery loop) | `references/issue-to-pr.md` |
| Review someone's PR: diffs, inline comments, verdict | `references/code-review.md` |
| Clone/create/fork repos, remotes, releases | `references/repo-management.md` |

Supporting assets: `scripts/gh-env.sh` + `scripts/git-credential-token.py`
(auth helpers), `templates/` (PR bodies, bug report, feature request),
`references/ci-troubleshooting.md`, `references/conventional-commits.md`,
`references/github-api-cheatsheet.md`, `references/review-output-template.md`.

## Core discipline (applies to every workflow)

- Preflight once per session: `gh auth status` — if it fails, go to
  `references/auth.md` before anything else.
- Prefer `gh` over raw REST; drop to `gh api` only for endpoints the
  porcelain lacks (the cheatsheet lists them).
- Never report CI green without checking `gh pr checks` yourself; never
  claim merged without verifying `state,mergedAt`.
- Read full context before writing: `gh issue view --comments` /
  `gh pr view --comments` — decisions live in threads, not titles.
- Sweep for duplicates before creating anything:
  `gh pr list --search` / `gh issue list --search`.

## Verification

- The workflow's own reference file defines done for that task.
- Cross-cutting: every claim about remote state (CI, merge, release, issue state) is backed by a fresh `gh` read, never memory.

## Machine-specific pitfalls (this host)

- `gh run list` fails on this machine (WindowsApps git shim: "failed to determine base repo"). Query workflow runs for a head SHA instead: `gh api repos/<owner>/<repo>/actions/runs?head_sha=<sha>&per_page=50 --jq '.workflow_runs[] | [.name,.status,.conclusion]'`
- REST `PATCH .../pulls/<number>` with `draft=false` does not change the draft state; `gh pr ready <number> --repo <owner>/<repo>` works on this host (verified repeatedly) — use it first, GraphQL `markPullRequestReadyForReview` only as fallback.
- The merge API endpoint is `.../pulls/<number>/merge` with `merge_method=...`; `.../pulls/<number>` (PUT) returns 404.
- Never pipe `git commit` output through `head`/`tail` on this host: a failing pre-commit hook (verified 4/4 with a crashing gate) still lets the commit land when stdout is piped, but blocks correctly unpiped — always run `git commit` unpiped so gates actually enforce.
- `gh pr create` fails against this host's WindowsApps git shim — open PRs via REST instead: `gh api repos/<owner>/<repo>/pulls -f title=<t> -F body=@<file> -f head=<branch> -f base=<base> [-F draft=true]`, then `gh pr ready` after CI passes.
- `git push` hangs here when the credential helper opens an interactive prompt with no TTY — push with the helper disabled and the token in the URL: `git -c credential.helper= push 'https://x-access-token:$(gh auth token)@github.com/<owner>/<repo>.git' <branch>` plus `GIT_TERMINAL_PROMPT=0`; never stack retries on a hung push, check remote state first.
