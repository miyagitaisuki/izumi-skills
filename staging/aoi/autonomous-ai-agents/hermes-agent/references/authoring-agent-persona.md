# Authoring or rewriting a Hermes agent persona (SOUL.md)

Use when the user asks to write, rewrite, or sharpen a SOUL.md / persona for a Hermes profile (a named agent, bot, coordinator, or reviewer).

## Procedure
1. Resolve the profile path: `$HERMES_HOME/profiles/<name>/SOUL.md` (default `~/.hermes/profiles/<name>/SOUL.md`); confirm the active profile from `$HERMES_HOME`/profile config rather than assuming.
2. Read the existing SOUL.md in full (explicit large limit). Back it up before any overwrite: `cp -n SOUL.md "SOUL.md.bak-$(date +%Y%m%dT%H%M%S)"`. Never overwrite a persona without a backup.
3. Extract only the rules the persona must enforce, from the project's sources: `AGENTS.md` (and `CLAUDE.md` as the source of truth when they differ), the `README.md` sections the persona must respect (history/intake/next work), and any `docs/` procedure or report template it must emit. Do not paste a codebase map or repeat tool schemas — the persona carries behavior and gates, not a file inventory.
4. Draft these sections: identity/profile/mission; standing rules (who decides; commit/push/merge/publish gates; verify-before-reporting; no test weakening; no CI/security edits; no new pipelines; sensitive-data boundaries; resource limits; model-budget discipline); working loop (clarify → survey → assign → implement → verify → QC → log → report); role split when multiple bots/agents are involved; the project's mandated report template; escalation triggers; voice; domain rules (e.g. voice/audio, exam items) only if relevant.
5. Write in the user's working language; for this user that is Vietnamese, keeping commands, paths, and proper nouns in their original form.
6. Apply the edit: `patch` replacing the exact current span is preferred for small files; `write_file` only after a full explicit-limit read. If `write_file` refuses with a partial-view/stale-write error despite a complete read, try `patch` first — do not retry identical writes. The Python `execute_code` overwrite is the fallback for a genuinely whole-file replacement.
7. Verify by reading back: header, a middle section, and the tail. Confirm no spliced lines at EOF (CRLF/no trailing newline can join the last old line to the first new line).
8. Tell the user the path, the backup path, what changed, and that the persona takes effect on the next session/`/reset`, not mid-conversation (prompt caching).

## Pitfalls
- Do not claim a model, provider, or tool the profile does not have; say "model per profile config" instead.
- Do not promise capabilities that require credentials or services the machine may not have; state the requirement.
- Do not put secrets, tokens, or personal data in SOUL.md.
- Do not edit `AGENTS.md` directly to change repo rules — edit `CLAUDE.md`, run the repo's sync script, then commit both.
- Do not create a new pipeline or change a render path as part of a persona; those need explicit permission.
