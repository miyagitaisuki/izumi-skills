---
name: izumi-lesson-drive-import
description: "Izumi: nhap bai tu Drive, chay xac minh truoc khi build."
version: 1.0.0
author: Aoi
license: MIT
metadata:
  hermes:
    tags: ["izumi", "google-drive", "lesson-setup", "visuals-toml", "gate"]
    related_skills: ["coder", "director", "izumi-talk-rules"]
---
# Izumi Lesson Drive Import

## When to Use

Importing a new lesson's artifacts from a shared Google Drive folder into `apps/opencut/lessons/<ten>/` in izumi-studio-rust, then running pre-build verification (tsc, izumi gates) before pipeline build.

## Always-on rules

1. **Extract Drive file IDs from the shared folder HTML.** `curl -sL` the folder URL with a browser User-Agent; parse `data-id="..."` attributes paired with preceding `aria-label="..."` entries to map each file/folder name to its Google Drive ID. Do not use web search backends — they cannot extract Drive URL content.

2. **Download via the direct export endpoint.** `curl -sL --max-time 90 -H "User-Agent: Mozilla/5.0" -o <name> "https://drive.google.com/uc?export=download&id=<ID>"`. Verify HTTP 200 and non-zero file size before placing.

3. **Create the lesson folder.** Under `apps/opencut/lessons/<ten>/`: root files (`visuals.toml`, `project.yaml`, `storyboard.json`, `<ten>.description.txt`, `<ten>.script.vi.txt`, `y-tuong.md`); `custom_scenes/` with exactly the 5 `.tsx` files (no `make_visuals.py`); `stage_shots/` with the 2 `shot_*.json` metadata files (legacy `blender_shots/` chỉ còn cho bài cũ).

4. **Mirror .tsx into the intro app source tree.** Copy the 5 `.tsx` files into `apps/opencut/apps/intro/src/lesson/_custom_scenes/<ten>/` so `bunx tsc --noEmit` can type-check them against `custom-kit`.

5. **Run izumi gate director first.** Then `gate coder` can proceed; `gate coder` additionally requires `build/.approved_tsx_hash`, which only `gate approve-tsx --yes` can write — this is thầy's approval step and must not be auto-approved. Note: the current `izumi.exe` build does **not** auto-write `build/.approved_hash` on director PASS — if `approve-tsx`/`gate coder` report `CODER_APPROVAL_HASH`, create it manually with `storyboard_sha256` = SHA256 of the raw `storyboard.json` bytes (plus lesson_id/scene_count/components/level/aspect), as documented in `izumi-lesson-runner` §5.

6. **Run `bunx tsc --noEmit` at `apps/intro`.** Expect pre-existing `TS2307: Cannot find module 'custom-kit'` errors on all lessons' `.tsx` files — this is repo-level, not caused by the new lesson. Do not treat it as a blocker specific to this lesson.

7. **Do not commit or push.** Leave staged/modified files for thầy review unless explicitly asked.

8. **Validate visuals.toml scene keys against the template schema.** Before building, ensure no scene uses keys outside its template's allowed set: `sfx` is not a valid scene-level key for any template; `accent_at`/`accent_duration` are only valid for `conv`/`vn` (not `custom_scene`); `bg` is not valid for `practice` scenes. Check `template_keys()` in `crates/izumi-vislib/src/validate.rs`. Keys rejected by `vislib_toml` block the build at gate time.

9. **Do not leave duplicate comment lines when patching `visuals.toml`.** A patch replaces by exact match; if a TODO comment and its replacement both remain, you get two `# s02_...` lines. Verify with `search_files` after each edit.

## Pitfalls

- Drive folder pages may return an empty body without a browser User-Agent; always include `-H "User-Agent: Mozilla/5.0 ..."`.
- `visuals.toml` contains `# TODO(Izumi/imeji_v2)` comments pointing to `imeji-images/ai_0*.png` that may not exist yet. Do not fabricate or guess image paths — report them as missing.
- Legacy Blender `.mp4` shots are not delivered as video files from Drive; only `shot_*.json` metadata exists. Bài mới dùng Three.js stage (`Stage25DCanvas`/`LivingStageBackdrop`/`stage_preset`) nên không cần render Blender; chỉ báo thiếu asset nếu bài cũ còn trỏ `blender-shots/*.mp4`.
- `izumi gate coder` will FAIL on `CODER_APPROVAL_HASH` and `CODER_APPROVAL_TSX` until thầy runs `gate approve-tsx --yes`; this is a gating step, not a code error.
- `vislib_toml` runs **before** `tts` in the preview pipeline stage. Scenes with `call = "conv"` and numeric `cue`/`until` fail with `KeyError: 0` if audio lines are not yet generated. Either pre-run `izumi pipeline tts` or convert conv scenes with audio-dependent cues to `vn`.
- IMEJI v2 API uses model **keys** (`sd15_fp16`, `sd15_base`, ...), **not** filenames (`dreamshaper_8.safetensors`). Width/height are capped at 1024px — requesting 1920x1080 returns a validation error.

## References

- `references/drive-html-extraction.md` — regex/extraction pattern for mapping Drive folder HTML `data-id` to `aria-label` names
- `templates/lesson-folder-structure.md` — checklist for placing imported Drive artifacts into the lesson folder
- `scripts/extract_drive_ids.py` — script to extract Drive IDs and names from a saved folder HTML page
