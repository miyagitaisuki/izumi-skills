# Drive doc/pack sync for IZUMI_STUDIO_RUST

> **DEPRECATED (2026-12-22):** Mirror tài liệu `.md` và `skills/` lên Google Drive (`IZUMI-STUDIO-GEMINI` / `workspace/gemini-drive-pack/`) đã được ngưng sử dụng. SSOT duy nhất là GitHub + local `D:\AI` (`IZUMI_STUDIO_RUST` + `izumi-skills` + `sync-skills.ps1`). Giữ file này chỉ để tham khảo lịch sử cho đến khi `workspace/gemini-drive-pack/` được gỡ khỏi repo.

Use when a change touches rule docs, presets, templates, `visuals.toml` docs, or the video pipeline, and the repo
ships a Drive pack for the Gemini App (Nagi). The pack is a committed folder (`workspace/gemini-drive-pack/`),
built from repo sources and pushed to Drive by the repo's scripts.

## Procedure

1. **Locate the builder and the pusher before editing.**
   - `workspace/gemini-drive-pack/build_pack.ps1` — copies a fixed list of repo sources into the pack and can
     regenerate derived files (e.g. an assets index).
   - `workspace/gemini-drive-pack/upload_pack.ps1` — recurses subfolders and pushes by filename.
2. **Edit the repo sources, not the pack folder.** The build overwrites pack files from its copy list; hand edits
   in the pack are lost on the next build.
3. **Build** (PowerShell, from the repo root):
   `powershell.exe -File workspace/gemini-drive-pack/build_pack.ps1`
   - The copy helper warns and continues when a source is missing, so the build can "succeed" with a file absent.
     Read the output for warnings and confirm every expected file exists before uploading.
   - Generated files can produce unrelated churn; review the diff and don't commit unrelated regenerated noise.
4. **Upload** (PowerShell):
   `powershell.exe -File workspace/gemini-drive-pack/upload_pack.ps1 -Update`
   - `gdrive` may not be on PATH; the pusher adds the Gemini plugin script directory. If it cannot find the CLI,
     prepend `~/.gemini/config/plugins/gdrive/skills/gdrive/scripts` to PATH and retry.
5. **Delete what the build no longer produces.** The upload only creates/overwrites; it never deletes. After the
   upload, list the destination and delete retired files by ID. Check for duplicate filenames — the upload does
   not merge them, so a stale twin stays until deleted explicitly.
6. **Verify the synced copy, not the repo.** Grep the pack folder (or the Drive listing) for the retired
   identifiers; repo hits inside historical notes are not active instructions in what agents read.
7. **Commit the rebuilt pack** with the docs/pack change. The pack is tracked; an unrebuilt pack and Drive can
   diverge, and a PR that changes rules without the pack is incomplete.

## Decision points

- **Destination level.** If the upload root is the parent of the pack folder it recurses; if it is the pack folder
  itself only that folder is pushed. Confirm the ID before the first push of a new pack — pushing a tree to a
  parent creates duplicate top-level folders.
- **What to delete.** Only files the new build no longer produces. Keep templates, sample lessons, and placeholder
  folders that the pack intentionally ships.
- **Rate limits.** A `403 RATE_LIMIT_EXCEEDED` on list/upload is transient; wait and retry once or twice rather
  than looping.

## Verification

- Grep the synced pack for the retired strings; expect zero active hits (prohibition notes may remain).
- `git status` shows only the intended doc/script/pack changes, with the README changelog in its own commit.
- If the build produced warnings or missing files, fix the source or the copy list before uploading — never
  upload a pack with an expected file missing.
