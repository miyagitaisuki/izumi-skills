# Lesson Folder Structure Template

Use this as a checklist when placing imported Drive artifacts into `apps/opencut/lessons/<ten>/`.

## Required root files

- [ ] `visuals.toml` — schema `"izumi.visuals.toml/2"`, contains `# NOTE(Izumi/imeji_v2)` comments for AI image slots
- [ ] `project.yaml` — lesson metadata (version, lesson id, title, lane, level, etc.)
- [ ] `storyboard.json` — lesson storyboard with `asset_contract` listing blender_shots, ai_images, illustrations
- [ ] `<ten>.description.txt` — YouTube description
- [ ] `<ten>.script.vi.txt` — Vietnamese script
- [ ] `y-tuong.md` — creative concept note

## Required subdirectories

### `custom_scenes/`

Exactly 5 `.tsx` files:
- [ ] `SpeechSpotlightCard.tsx`
- [ ] `NuanceCompareMatrix.tsx`
- [ ] `TimelineNuanceCard.tsx`
- [ ] `GrammarFormulaDeck.tsx`
- [ ] `SummaryCheatSheet.tsx`

Forbidden: `make_visuals.py` must NOT be present.

### `blender_shots/`

Metadata JSON files only (no `.mp4` from Drive):
- [ ] `shot_01_farewell_stage.json`
- [ ] `shot_02_farewell_toast.json`

## Mirror in intro app source tree

Copy the 5 `.tsx` files to:
`apps/opencut/apps/intro/src/lesson/_custom_scenes/<ten>/

## Gate artifacts (created by izumi commands, not manually)

- [ ] `build/.approved_hash` — from `izumi gate director`
- [ ] `build/.approved_tsx_hash` — from `izumi gate approve-tsx --yes` (thầy approval)

## Blockers to report

- Missing `imeji-images/ai_0*.png` referenced by `# TODO(Izumi/imeji_v2)` in `visuals.toml`
- Missing Blender `.mp4` shots (only `.json` metadata exists; `blender` may not be installed)
- `izumi gate coder` blocked on missing approval hashes
