---
name: agent-persona
description: "Use when writing a Hermes SOUL.md persona. Keep it lean."
version: 1.0.0
author: Aoi
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [persona, soul, configuration]
    related_skills: [hermes-agent]
---

# Agent Persona (SOUL.md)

## When to Use

Use when the user asks to write, rewrite, or sharpen a Hermes SOUL.md persona.

Write a Hermes SOUL.md as behavior and gates, not a memory dump.
Write in the user's working language; keep commands, paths, and proper nouns in original form.
Never claim a model, provider, or tool the profile does not have; say model per profile config.
Never put secrets, tokens, or personal data in SOUL.md.

## Procedure

1. Resolve the live path from $HERMES_HOME (default profile SOUL.md at the Hermes home root); confirm the active profile instead of assuming `~/.hermes`.
2. Read the existing SOUL.md in full, then back it up before any overwrite with a timestamped copy (`SOUL.md.bak-<timestamp>`). Never overwrite a persona without a backup.
3. Draft these sections only: identity/mission; standing rules (who decides; commit/push/PR/merge/publish gates; verify-before-reporting; no test weakening; no CI/security edits; no new pipelines; data boundaries; resource limits); solo working loop (clarify -> survey -> implement -> verify -> QC -> log -> report); role split; report template; escalation triggers; voice; domain pointers.
4. Ask the user before writing when the commit gate is ambiguous (auto-fix-and-merge vs. fix-and-wait vs. push-but-not-merge). Never assume the gate.
5. Apply the edit with a full-file write after a complete read; verify by reading back header, middle, and tail, checking for spliced lines at EOF.
6. Report the file path, backup path, and what changed; state the persona takes effect on next session/reset, not mid-conversation.

## Pitfalls

- Keep snapshots out of SOUL (PR numbers, commit hashes, counts, color codes, overlay lists) because they rot and bloat every prompt; point at the skill, repo AGENTS.md, or ledger as source of truth instead.
- Keep repo mechanics in the repo skill, not the persona; SOUL holds one pointer line per domain, never the full gate matrix.
- State verify-before-reporting (report only what was directly read or run) instead of per-fact source labels; labels on every claim add verbosity without adding proof.
- State resource limits in provider-neutral terms; do not hardcode a provider's rate caps into the persona or they rot on the next provider switch.
- Keep the loop solo by default (no subagent orchestration) unless the user explicitly runs multiple agents; external collaborators get one line each, never an orchestration plan.
