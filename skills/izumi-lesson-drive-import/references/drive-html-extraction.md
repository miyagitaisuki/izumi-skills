# Drive Folder HTML Extraction

## Technique

1. Fetch the shared folder page:
   `curl -sL --max-time 45 -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)" -H "Accept: text/html" "https://drive.google.com/drive/folders/<FOLDER_ID>" -o drive_page.html`

2. The page embeds `data-id="<ID>"` attributes. Each `data-id` is paired with the nearest preceding `aria-label="<NAME> <TYPE> Shared"` entry:
   - `data-id` contains the Google Drive file/folder ID
   - `aria-label` contains `<filename> Text Shared` or `<filename> Unknown Shared` or `<filename> Shared folder`

3. Extraction pairing rules:
   - Iterate the HTML in document order
   - Track the most recent `aria-label` whose text matches `^(.*?) (Text|Shared|folder|Unknown)$`
   - When a `data-id="<ID>"` is encountered, assign the most recent name to that ID
   - Strip the type suffix (` Text`, ` Shared`, ` folder`, ` Unknown`) to get the bare filename

4. Distinguish files from subfolders:
   - File IDs appear in `file/d/<ID>/view` patterns
   - Folder IDs appear in `drive/folders/<ID>` patterns
   - `_gd` is a pseudo-ID for the folder itself — ignore it

## Pitfalls

- Without a browser User-Agent, Google may return an empty or challenge page.
- The `aria-label` type suffix varies (`Text`, `Shared`, `folder`, `Unknown`, `Markdown`, `toml`, `json`, `yaml`, `png`, `tsx`, `mp4`) — match on the suffix generically, not hardcode specific types.
- Do not attempt to parse the embedded `_DRIVE_ivd` JSON blob directly; the `data-id`/`aria-label` pairing is more reliable.

## Example output mapping

| Name | ID | Type |
|------|-----|------|
| visuals.toml | `1rPwjyseRSA73d_umCDf8n7dmz4__yBlV` | file |
| custom_scenes | `1TKVRNMPF5ieozeBbdUkOA64tLsGfW6wK` | folder |
| blender_shots (legacy folder) | `1zSyGOsEilkt3FmeB5jByYl_h4LfN6XfV` | folder |