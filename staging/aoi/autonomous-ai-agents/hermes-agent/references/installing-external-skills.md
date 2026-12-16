# Installing an External Skill into Hermes

Install a skill — or a whole skill collection — from a source repository (usually
GitHub) into the local Hermes skill library so future sessions can `skill_view`
it and follow it. Use this when the user asks to "install" or "add" a skill that
lives in a repo. Authoring a skill from scratch is `skill_manage` (create);
editing one in place is `skill_manage` (patch).

## 1. Resolve the skills root

Hermes discovers a skill by finding a `SKILL.md` with both `name` and
`description` in its YAML frontmatter, somewhere under the skills root. Always
resolve the home from `$HERMES_HOME` — never hardcode `~/.hermes`, because an
active profile overrides it:

```bash
echo "$HERMES_HOME/skills"   # default profile: ~/.hermes/skills
ls "$HERMES_HOME/skills"     # category subdirs: software-development, web, ...
```

Default profile's skills are at `$HERMES_HOME/skills` (top-level); a named
profile's are at `$HERMES_HOME/profiles/<name>/skills/`. Either way: skills root
= `$HERMES_HOME/skills`.

## 2. Inspect the repo before cloning

A repo becomes a usable Hermes skill only if its `SKILL.md` has `name` +
`description` frontmatter and uses progressive disclosure (an index `SKILL.md`
plus per-topic files opened on demand). Check before cloning:

```bash
curl -sSL https://raw.githubusercontent.com/<owner>/<repo>/<branch>/SKILL.md | head -30
```

- **Pitfall:** confirm the branch name first (`git ls-remote <repo>`). The `main`
  and `master` branches differ, and a wrong branch gives a 404 that looks like
  the repo is empty.
- No `name` or `description` → add them to the frontmatter after cloning, or the
  skill will not appear in `skills_list`.

## 3. Clone into the right category

```bash
TARGET="$HERMES_HOME/skills/<category>/<skill-name>"
rm -rf "$TARGET"
git clone --depth 1 https://github.com/<owner>/<repo>.git "$TARGET"
```

`<skill-name>` should match the `name:` field in the repo's `SKILL.md`. Pick a
category that fits the domain (`software-development`, `web`, `research`, ...).

## 4. Strip everything that is not the skill

Skill repos are often also projects, so they ship tooling that does not belong in
the skill library. Keep only the index, the topic files, and provenance:

```bash
cd "$TARGET"
rm -rf .git .github checks/ tests/ benches/    # tooling, CI, test fixtures
rm -f AGENTS.md CLAUDE.md CHANGELOG.md CONTRIBUTING.md   # repo-maintenance docs
```

Keep: `SKILL.md`, topic dirs (`rules/`, `references/`, `templates/`,
`scripts/`), `LICENSE`, and `README.md`.

- **Pitfall:** remove any stray nested `SKILL.md` — discovery keys off
  `SKILL.md` files, so a leftover one risks being indexed as a second skill.
- **Pitfall:** do not leave a full toolchain (`.git`, a `Cargo` crate, `checks/`)
  in place; the skill dir must hold only the index and the topic files, or the
  skill bloats and confuses discovery.

## 5. Verify before reporting it done

Do not report the install complete until Hermes actually sees it. Verify with
the tools, not by `ls`-ing the directory:

1. `skills_list` → the skill name appears with its description.
2. `skill_view(name)` → the `SKILL.md` index loads.
3. `skill_view(name, file_path="rules/<id>.md")` → one topic file loads, proving
   the progressive-disclosure links resolve.

If it is missing from `skills_list`, the frontmatter `name` is missing or the
directory name does not match the `name:` field.

## Updating an installed skill

Installed skills are plain files on disk; there is no Hermes package manager.
Because `.git` is stripped, updating means re-cloning into the same path (step 3)
or patching the files directly with `skill_manage`. If you need frequent
updates, keep `.git` in place and `git pull` instead.
