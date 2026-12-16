# Manual Composio CLI install on Windows (git-bash, no WSL)

Use when the vendor install script refuses the shell. Replicates the vendor's
Windows installer logic with MSYS tools (`curl`, `sha256sum`, `unzip`).
All native-tool paths are `C:/...` forward-slash; never MSYS `/tmp/...`.

## Procedure

1. Confirm arch and latest tag:
   - `PROCESSOR_ARCHITECTURE` is `AMD64` → artifact `composio-windows-x64.zip`
     (`ARM64` → `composio-windows-aarch64.zip`).
   - Latest stable tag: fetch the vendor `cli-release-metadata/latest.txt`
     (plain text, e.g. `@composio/cli@0.6.7`). Fallback: newest non-draft,
     non-prerelease `tag_name` in the GitHub releases API whose assets contain
     the artifact name (check up to 5 pages).
2. Download into the profile scratch dir (NOT `/tmp`):
   - Base: `https://github.com/ComposioHQ/composio/releases/download/<tag>/`
   - Files: `<artifact>.zip` + `checksums.txt`.
3. Verify: `sha256sum -c` against the `checksums.txt` entry for the artifact.
   Abort on mismatch.
4. Unpack: the zip contains one bundle dir (e.g. `composio-windows-x64/`)
   holding `composio.exe` plus support files. Copy the bundle CONTENTS
   (not the wrapper dir) into the install dir, default `~/.composio`.
   Sanity: `<install>/composio.exe --version` prints the tag version.
5. PATH, both layers:
   - Current shell: `export PATH="$HOME/.composio:$PATH"`.
   - Persistent: prepend `C:\Users\<user>\.composio` to the HKCU
     `Environment/Path` value (e.g. via `setx.exe`) — read the current value
     with `reg.exe query`, skip if already present.

## Pitfalls

- Downloading straight into the final dir mixes a partial zip with the live
  install on retry — stage in scratch, copy only after checksum OK.
- The tag string contains `@` characters; keep it quoted so the shell and
  `curl` treat the release URL as one literal string.
