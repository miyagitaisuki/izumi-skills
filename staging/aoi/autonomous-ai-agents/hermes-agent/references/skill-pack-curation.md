# Curating a Skill Pack (Zip or Mixed Collection)

Use when the user gives a zip or folder of skills — or a collection that mixes
`SKILL.md` files, reference-only folders, and loose docs — and wants it installed
and kept current. This is the collection-level companion to
`installing-external-skills.md` (single skill from a repo).

## 1. Inventory before copying

List every top-level folder and classify it:

| What you see | Is it a skill? | Action |
|---|---|---|
| Folder with `SKILL.md` + frontmatter `name`/`description` | Yes | Install, or update an existing skill that covers the same class |
| Folder with only `references/*.md` or a topic subfolder | No — Hermes discovers `SKILL.md` only | Write a minimal index `SKILL.md`, or attach the references under an existing skill that consumes them |
| Loose `README.md`, `CHANGELOG.md`, examples | No | Keep only if the skill body points to them; otherwise leave out |

Do not count a references-only folder as an installed skill. It contains good
prose that no future session will load.

## 2. Decide install vs. update by function, not name

For each candidate, ask: what class of task does this govern, and what trigger
should load it? Then compare with installed skills by that trigger, not by
similar words.

- **Same class, pack is newer or authoritative** → update the existing skill in
  place (`SKILL.md` + any reference it needs) and bump `version`. Do not add a
  near-duplicate; two skills with the same trigger give the next session no
  principled choice and the user's edits get lost.
- **Same class, pack is older or incomplete** → keep the installed skill; note
  the pack item only if it has a fix the installed one lacks.
- **Distinct class** → install separately.
- **Different name, same trigger** → duplicate by function. Merge the procedure
  and keep one name.

Never overwrite an installed skill just because a pack uses the same name with
different content. Check what the user has changed first (`hermes skills diff`
for bundled skills, or read the installed file) and preserve intent.

## 3. Normalize the frontmatter

Hermes discovers a skill by `SKILL.md` with `name` + `description` in YAML
frontmatter. When a pack omits them or leaves them bare:

- `name` must match the directory name.
- `description` must carry the **trigger** — what the user asks that should load
  the skill — not just a topic summary. "Rules for Rust" does not load; "Use
  when editing .rs files or fixing borrow-checker errors" does.
- Add `version` (start at `1.0.0`) and `metadata.hermes.tags` /
  `metadata.hermes.related_skills` when absent. A pack with no versions cannot
  tell you later which copy is newer.
- Put it in the category matching its domain. Keep one skill per class of task;
  do not create one skill per pipeline phase unless the phases are separate
  triggers the user invokes separately.

## 4. Verify the whole set

Do not report "installed" from `ls`. Check the loader:

1. `skills_list` shows every intended skill, enabled/local, in the expected
   category.
2. `skill_view(name)` loads each new index.
3. Every path the body points to exists (reference, template, script).
4. YAML-parse each frontmatter; a malformed block can silently drop the skill.
5. For copied files, diff the body against the source: only the frontmatter
   should differ. If prose changed, the copy is no longer a faithful install.
6. Re-check the count: number of intended skills equals the number the loader
   reports.

## 5. Validate claims before you call it installed

A skill is a set of instructions a future session will follow without re-reading
the repo. If it states a schema, command, version, API, or policy, check it
against the consuming code/toolchain before install:

- Schema/TOML/CLI: run the real parser or read the consumer (`file:line`), not
  the pack's example or comment.
- Version-specific behavior: check the version actually pinned in the project,
  not the version in the pack.
- Policy/guardrail: compare the rule with the CI invocation that is supposed to
  enforce it; note "documented but not enforced" as a finding, not as compliant.
- If you cannot verify: write `[UNVERIFIED]` in the skill or omit the claim.
  Do not present a plausible detail as verified.

When a pack is a newer/optimized version of a skill that also exists for another
host, install for the host that will load it; do not overwrite the other host's
copy. Compare the trigger and the procedure, not just the name.

## Pitfalls

- **A folder with only references is invisible.** It may look like a skill in
  the zip; Hermes will never see it. Add a `SKILL.md` or attach the files.
- **Name similarity is not function similarity.** Two names can be the same
  class twice, or two different classes with similar words. Compare the trigger
  and the procedure.
- **No version means no upgrade signal.** If you install a pack and later get a
  newer one, you cannot tell which is newer without reading both. Stamp versions.
- **Overwriting is destructive.** A pack update may discard hand edits. Diff
  first; update in place only when the pack is authoritative and the change is
  intended.
- **A summary description never loads.** The description is the selection
  surface; put the trigger there, not in the body.
- **A pack can be accurate about a project but stale about its versions.** The
  prose may describe the version it was written against; the repo may have
  moved. Verify the claim against the consumer.
- **Same name on two hosts is not the same skill.** A Hermes-specific copy must
  not replace a Claude/other-host copy; check which runtime will load it.
