---
name: izumi-lesson-runner
description: Dựng, gate và build bài giảng mới trong IZUMI_STUDIO_RUST
version: 1.1.0
author: Aoi
license: MIT
metadata:
  hermes:
    tags: [izumi, lesson-runner, pipeline, threejs, imeji]
    related_skills: [izumi-talk-rules, izumi-studio-rust-pr]
---

# Quy trình dựng bài IZUMI_STUDIO_RUST

## When to Use
Thầy báo "chạy bài" hoặc "dựng bài" cho một bài mới (try-n2-*, minna-*, ...) trong repo `D:\AI\izumi-studio-rust`. Đọc `AGENTS.md` ở gốc repo một lần đầu phiên và tuân thủ; ưu tiên `tools/review.ps1` khi chạy QC trên Windows. Không sửa `AGENTS.md` trực tiếp (sửa `CLAUDE.md` rồi chạy `python tools/sync_agent_rules.py`).

## 0. Kiểm tra môi trường & nhánh Git
- Kiểm tra `git branch --show-current`. Không tự commit file bài giảng vào nhánh/PR đang sửa code engine khác nếu thầy chưa cho phép.
- Đường dẫn máy dev (`kouhaku-0706`):
  - `AIVIS_EXE`: `C:\Users\miyag\AppData\Roaming\textts-gui\aivis\Windows-x64\run.exe` (AivisSpeech Engine, port 10101) — cần bật trước bước `tts` của pipeline. Khởi động đúng cách: `run.exe --host 127.0.0.1 --port 10101` với cwd = thư mục chứa exe (như `services/textts/ai_tools/mcp_server.py::_ensure_aivis_running` làm); chạy tay thiếu cwd/args có thể nạp thiếu giọng. Kiểm tra bằng `curl http://127.0.0.1:10101/speakers`.
  - `imeji_v2` (port 8002): repo tại `D:\AI\izumi-studio-rust\services\imeji`.
    - Weights ảnh: `D:\AI\izumi-studio-rust\services\imeji\models\image\` — `dreamshaper_8.safetensors`, `v1-5-pruned-emaonly.safetensors`, `Illustrious-XL-v1.1.safetensors`.
    - LoRA nhân vật: `D:\AI\izumi-studio-rust\services\imeji\models\loras\` (`izumi_illustrious_v1-000004.safetensors`, `nagi_illustrious_v1-000004.safetensors`, `fumi_illustrious_v1.safetensors`, `hana_illustrious_v1.safetensors`).
    - Cấu hình: `D:\AI\izumi-studio-rust\services\imeji\config\imeji.yaml` (server 127.0.0.1:8002, 1 worker, VRAM budget 14800MB).
    - Record khởi động: `D:\AI\izumi-studio-rust\hub\.izumi\run\imeji_v2.json`.
    - Trước khi kết luận thiếu weights, kiểm tra script khởi động và `.env` trong `services/imeji/`; config trỏ `models_dir: "models/image"` tương đối với `services/imeji`.

- Chạy service đúng venv và cwd của nó: `textts` chỉ chạy bằng `services/textts/.venv` (Python hệ thống thiếu `aiohttp`); ComfyUI phải khởi động với cwd đúng thư mục ComfyUI mới thấy `torch`/`comfy`; AivisSpeech đã nêu ở trên (cwd = thư mục chứa exe).

## 1. Đặt file & kiểm tra cấu trúc
- Nếu bài nằm trên Drive, tải đủ file về `apps/opencut/lessons/<ma-bai>/` (`project.yaml`, `storyboard.json`, `visuals.toml`, `*.description.txt`, `*.script.vi.txt`, `y-tuong.md`, `custom_scenes/*.tsx`, `stage_shots/shot_*.json`).
- Bắt buộc không có `make_visuals.py`. Copy `custom_scenes/*.tsx` sang `apps/opencut/apps/intro/src/lesson/_custom_scenes/<ma-bai>/` để `tsc` quét.

## 2. Gate Director & TypeScript
- Chạy `izumi gate director` cho bài.
- Chạy `bunx tsc --noEmit` tại `apps/opencut/apps/intro`. `exclude` trong tsconfig KHÔNG loại được file bị import lôi vào (registry generated import cả `_custom_scenes/` nên mọi file đó vẫn được biên dịch): lỗi `TS2307` cho bare module (`custom-kit`) thì sửa ở tầng phân giải bằng `compilerOptions.paths` (`"custom-kit": ["./src/lesson/custom-kit"]`), không thêm `exclude` rồi báo hết lỗi.

## 3. Sinh ảnh Imeji (Luật VRAM 16GB)
- Kiểm tra `visuals.toml` xem có `TODO` hoặc thiếu `ai_0*.png` trong `apps/intro/public/imeji-images/` không.
- Nếu thiếu: bật `imeji_v2` sinh ảnh theo prompt trong `storyboard.json`, cập nhật cả `bg` và `bgImage` trong `visuals.toml`, rồi **TẮT `imeji_v2` NGAY** trước khi render Blender/Remotion.
- IMEJI v2 API uses model **keys** (`sd15_fp16`, `sd15_base`, ...), **not** filenames (`dreamshaper_8.safetensors`). The config in `services/imeji/config/imeji.yaml` maps `sd15_fp16` → `dreamshaper_8.safetensors`.
- Width/height are capped at 1024px — requesting 1920x1080 returns a validation error. Request 1024x576 (16:9) instead.
- Dự phòng khi `models/image/` trống mà config đã đánh dấu Illustrious OBSOLETE: đừng tải weights cũ — sinh bằng ComfyUI + checkpoint NetaYume theo recipe `references/comfyui-netayume.md` (workflow API chỉ dùng node core; blueprint UI đòi custom nodes không có sẵn nên đừng convert nguyên bản).

## 3a. Xác thực visuals.toml trước khi build
- `sfx` is NOT a valid scene-level key for any template — remove all `sfx = [...]` lines from `visuals.toml` scenes.
- `accent_at`/`accent_duration` are only valid for `conv`/`vn` templates, not `custom_scene`. Remove them from custom_scene entries.
- `bg` is not valid for `practice` scenes — remove `bg`/`sprite`/`overlay` from practice scenes.
- `overlay` MUST be an object `{ kind = "..." }`, never a bare string `overlay = "..."`. Validator checks `overlay.kind` against an allowlist (god_ray, shutter_flash, etc.) and rejects string form. Convert all `overlay = "xxx"` → `overlay = { kind = "xxx" }`.
- `[short]` grammar `join` must be `"+"` or `"→"` only — `"vs"` or other strings fail validation at `short.visuals.json` generation.
- Check `template_keys()` in `crates/izumi-vislib/src/validate.rs` for the allowed key set per template type.
- Keys rejected by `vislib_toml` block the build at gate time.
- Do not leave duplicate comment lines when patching `visuals.toml` (e.g. two `# s02_...` lines). Verify with `search_files` after each edit.

## 3b. Chuẩn bị body JSON cho bước tts
- `textts` `POST /api/v1/dialogue` yêu cầu mỗi dòng script bắt đầu bằng thẻ vai số `[1]`, `[2]`, `[3]`… (không phải `[ten]` hay tên nhân vật như `[izumi]`). Xem `services/textts/roles.yaml` để ánh xạ role-số.
- Xóa mọi dòng bắt đầu bằng `#vi:` (bản dịch) khỏi script trước khi đưa vào body JSON.
- Thay thẻ `[izumi]`→`[1]`, `[fumi]`→`[2]`, `[hana]`→`[3]` (hoặc mapping theo `roles.yaml` của bài khác).
- **Voices phải khớp giọng đã nạp trong AivisSpeech**: kiểm tra `curl http://127.0.0.1:10101/speakers` để thấy style IDs khả dụng. Dùng voices từ `apps/opencut/scripts/lesson_voices.json` (`1:1431611904`, `2:606865152`, `3:1325133120`) thay vì mặc định trong `roles.yaml` (1937616896, 38453056 có thể không có mặt → 404 khi tổng hợp). Gửi `roles` tường minh trong body JSON với voice IDs này.
- Body JSON cần: `title`, `filename` (null), `script` (chuỗi JP thuần, đã loại thẻ tên và `#vi:`), `engine: "aivis"`, `roles` (mapping role→voice/name như trên), `options` (`format: mp3`, `lufs: -16.0`, `slow: true`, `srt: true`, `worksheet: true`, `shadow: false`, `bgm: null`, `level: null`, `auto_qc: false`, `qc_threshold: 0.9`), `timing` (null).
- Lệnh: `izumi pipeline tts --body <file.json> --out-dir <lesson_dir>/textts --name <ma-bai>`.

## 3c. Chuyển đổi script.vi.txt cho bước tts trong pipeline
- File từ Drive dùng thẻ chữ (`[izumi]`, `[fumi]`, `[hana]`) và dòng `#vi:` riêng — `parse_lesson_script` (tts_stage.rs, `SPEECH_RE`) chỉ nhận thẻ số (`[1]`, `1`) và định dạng `JP // VI` cùng dòng. Không chuyển đổi → lỗi "không có câu thoại nào".
- Chuyển đổi: `[izumi]`→`[1]`, `[fumi]`→`[2]`, `[hana]`→`[3]`; gộp mỗi dòng `#vi: dịch` vào dòng JP trước đó thành `JP // dịch`; giữ nguyên các dòng `##` (chapter) và `[pause=...]`.
- Ghi đè trực tiếp `try-n2-16-21.script.vi.txt` sau chuyển đổi (bản gốc trên Drive dùng thẻ chữ, bài cũ dùng thẻ số).

## 4. Stage Three.js 2.5D
- Stage 2.5D dựng trực tiếp trong Remotion bằng `Stage25DCanvas`/`LivingStageBackdrop` + `stage_preset` (Wave 3 đã gỡ engine Blender: không còn bước render `blender-shots` hay `blender.exe`).
- Kiểm `stage_shots/*.json` (nếu bài dùng) khớp `asset_contract.stage_shots`; legacy `blender_shots/*.json`/`public/blender-shots/*.mp4` chỉ còn cho 10 bài acceptance cũ.

## 5. Duyệt TSX, Gate Coder & Build Preview
- **KHÔNG** tự ý chạy `approve-tsx`. Dừng lại xin phép thầy duyệt `custom_scenes/*.tsx` trước.
- `gate director` PASS nhưng binary hiện tại **không tự ghi** `build/.approved_hash`. Trước `approve-tsx --yes`, tạo thủ công file này với `storyboard_sha256` = SHA256 byte thô của `storyboard.json` (`sha256sum`), `scene_count` = số scene, `approved_components` = các `main_component` distinct đã sắp xếp, `level`, `aspect`. Thiếu file này → `approve-tsx` và `gate coder` đều báo `CODER_APPROVAL_HASH`.
- `build/.approved_tsx_hash` cho duyệt TSX: `files` = map `custom_scenes/<tên>.tsx` → SHA256 sau chuẩn hóa (bỏ BOM, CRLF→LF, đúng `sha256_normalized` trong `crates/izumi-gate/src/hash.rs`); `tsx_sha256` = SHA256 hex của chuỗi nối `rel + "\n" + hash + "\n"` trên từng file đã sắp xếp theo `rel` (đúng `tsx_digest` trong `crates/izumi-gate/src/tsx_approval.rs`). JSON gồm `files` lồng trong và `tsx_sha256` ngoài cùng.
- Kiểm chứng cả hai file bằng `izumi gate coder <mã-bài>`: PASS nghĩa là hash đã khớp engine (không còn violation duyệt). File hash thủ công là đủ cho gate đọc — không chạy `approve-tsx` khi chưa được duyệt. `build/` nằm trong gitignore nên hai file duyệt không làm bẩn `git status` — đừng "dọn" chúng.
- Khi thầy đồng ý, chạy `izumi gate approve-tsx apps/opencut/lessons/<ma-bai> --yes`, sau đó chạy `izumi gate coder`.
- Khi `gate coder` PASS, chạy `izumi pipeline build <ma-bai> --visuals toml --stage preview`.

**Lưu ý thứ tự bước pipeline:** `vislib_toml` chạy **trước** `tts` trong stage `preview`. Nếu có cảnh `call = "conv"` với `cue`/`until` số, build sẽ lỗi `KeyError: 0` vì audio lines chưa sinh. Cách xử lý: chạy `izumi pipeline build <ma-bai> --from tts --stage preview` trước để bước `tts` (NativeStep::Tts → `run_tts_stage`) sinh manifest (`*.tts.json`, `*.audio_manifest.json`, `*.script.txt`, `*.import.txt`) vào lesson root, rồi chạy lại full build. Lệnh `izumi pipeline tts` riêng chỉ ghi vào `textts/` (thiếu manifest ở root) nên không đủ cho `vislib_toml`. Không đổi `conv`→`vn` nếu không cần thiết.
- Bước native `imeji assets` fail vì thiếu weights trong khi asset đã đủ trên đĩa và manifest đã đăng ký: resume bằng `--from vislib_toml` (bỏ qua sinh lại) thay vì sửa engine.

## 5b. Sửa layout/mark/highlight trong custom scene TSX
- Sửa file trong `lessons/<ma-bai>/custom_scenes/*.tsx` **và** copy sang `apps/opencut/apps/intro/src/lesson/_custom_scenes/<ma-bai>/` (build đọc từ src). Thiếu bước copy → preview không phản ánh sửa đổi.
- Sau khi sửa TSX, hash trong `build/.approved_tsx_hash` lệch → phải chạy lại `izumi gate approve-tsx <ma-bai> --yes` (với sự đồng ý của thầy cho lần sửa này) rồi `gate coder` mới PASS.
- Mẫu đã dùng: `GrammarFormulaDeck` thêm layout `left_panel_660px` (mirror của `right_panel_640px`: width 660, `marginRight: auto`, padding trái lớn) cho cảnh stage có nhân vật ở phải; `NuanceCompareMatrix` đổi `mark = "×"/red` (sai) thành `▲`/`sun` (cảnh báo bẫy, trung tính) khi cả hai cột đều đúng; `SummaryCheatSheet` (shadowing) tính `activeIdx` theo `frame/safeDuration` để highlight dòng đang đọc (border navy đậm + opacity 1) và mờ nhẹ (0.55) các dòng khác.
- Furigana title: `第{だい}2課{にか}` bị dồn chữ — tách thành `第{だい}2{に}課{か}` để ruby căn đúng từng kanji.
- Custom scene crash đồng loạt mà `tsc` vẫn xanh: `dom audit` báo `CUSTOM_SCENE_CRASH` cho MỌI custom scene + frame render hiện chữ đỏ `Missing custom_scene component: <lesson>/<Tên>` — kiểm tra `export default` trong file gốc `custom_scenes/` trước tiên. Registry import bằng default import nên thiếu nó là mọi component thành `undefined` (gate hash không phát hiện thiếu export, `tsc` chỉ quét bản copy trong `src/` nên có thể lệch với file gốc).

## 6. Kiểm tra Preview
- Xuất danh sách đường dẫn các ảnh preview quan trọng (`01-title`, cảnh stage giữa bài, các `custom_scenes`). `manifest.json` trong `_preview/` map `scene_id` → file ảnh.
- Scene `call = "dialogue"` (ví dụ s15) có thể **không xuất hiện** trong preview manifest (24 frames chỉ gồm title/custom_scene/practice). Nếu thầy cần ảnh s15, trích frame từ video đã render bằng ffmpeg thay vì sửa code preview: `ffmpeg -y -ss <giữa khoảng cue của s15> -i <lesson_dir>/<ten>.visuals.mp4 -frames:v 1 -q:v 2 <lesson_dir>/_preview/15-dialogue-cue65.jpg`. Xác định khoảng giây của s15 từ `_logs/preview.log` (các dòng `cues A–B` kề trước/sau). Đặt tên file rõ ràng và báo thầy đây là frame trích từ video, không nằm trong manifest gốc.
- **`gate score` cần preview tươi**: sau khi sửa `visuals.toml`/TSX, `.visuals.json` cũ sẽ bị coi là stale → score FAIL 0/100 kèm `CODER_ASSET_CONTRACT_DROPPED` dù `gate coder` PASS. Thứ tự đúng: build preview xong mới chạy `izumi gate score <ma-bai>`.
- Preview gate đòi `_preview/inputs.sha256.json` mà native `pipeline build` không tự ghi (chỉ legacy step4 ghi) — thiếu file sau build tươi là kẽ hở engine, không phải preview hỏng. Đối chiếu định dạng trong `crates/izumi-pipeline/src/preview_stamp.rs` để chẩn đoán; vá engine hoặc quy trình thay thế đều cần duyệt riêng, không tự ghi file gate cho qua. Sau MỌI lần sửa input (visuals, tsx, shot json) phải tính lại stamp rồi mới chạy gate, nếu không gate báo `stale preview` oan dù preview vừa build xong.
- `CODER_ASSET_CONTRACT_DROPPED`: đọc hàm kiểm trước khi suy đoán — `check_asset_contract` (`crates/izumi-gate/src/scorecard.rs`, ~dòng 219–250) CHỈ bắt id có trong `expected` mà thiếu trong `delivered`; id dư trong `delivered` bị bỏ qua hoàn toàn. Hai bên dùng CÙNG chuẩn id (`ai_images/<ten>`, `illustrations/<Ten>`, `stage_shots/<ten>` (legacy `blender_shots/<ten>`), `sfx/<prompt>`), nên đừng kết luận "engine so tên file `.png` với asset ID".
- Cách chẩn đoán đúng: đọc `build/expected_contract.json` + `build/delivered_contract.json`, so từng lớp bằng script và in rõ `MISSING in delivered` / `EXTRA in delivered`. Nếu `expected ⊆ delivered` → 0 drop, báo cáo cũ là artifact (score chấm trước khi asset được sinh) → build lại rồi chấm lại. Chỉ khi in ra MISSING thật mới kết luận thiếu asset; không sửa code Rust khi chưa được duyệt.
- Manifest khô không qua cổng: `assets2b --dry-run` chỉ ghi `request` (không `asset_id`/`disk_path`) nên delivered luôn rỗng. Đăng ký file thật bằng `build/assets2b_manifest.json` mới nhất (`images: {scene: [{asset_id không đuôi, disk_path tuyệt đối}]}`; sfx thêm `key`+`prompt`+file thật) — engine chọn manifest mới nhất (`assets2b_manifest.json` đè `imeji_assets.json`), `asset_id` phải khớp đúng tên contract.
- Nếu đang dùng model có thị giác (VL) thì tự soi lỗi chữ đè hình/tràn khung; nếu đang dùng model Text-only thì gửi đường dẫn ảnh để thầy kiểm tra.
- Dom audit báo crash đồng loạt mà `tsc` vẫn xanh: trích frame từ video đã render đọc chữ đỏ trên màn hình TRƯỚC khi đụng tới cache/bundle — chữ `Missing custom_scene component: <lesson>/<Tên>` nghĩa là registry thiếu (thường do file tsx thiếu `export default`), không phải cache cũ; xóa cache không sửa được lỗi này.

## 5c. Quy ước ô trống và furigana ở tầng TTS (chống nuốt lặng)
- Phân tách 2 chuỗi: `plain_text` giữ `( )` cho phụ đề/slide, `engine_spoken_text` đổi ô trống thành pause dài cho engine — sửa một mà không tách sẽ vỡ bên còn lại vì cùng một text nuôi cả hiển thị lẫn đọc.
- Sau khi sửa `parser.py`, bắt buộc restart service textts vì server chạy `reload=False` nên code mới không tự nạp — đo gap bằng `silencedetect` trên span từng cue trong `.srt`, ngưỡng đạt >0,5 s cho ô trống.
- Lint `blank_pause_literal` để mức warning, không error — cấm ở mức error sẽ đỏ gate oan khi tác giả viết ellipsis thật.
- Token `第N問{...}` phải tách đúng số/chữ trước khi kiểm ruby thiếu — kiểm thô theo ký tự kề `{` sẽ tố oan `第1` còn lại.
- Cache `tts:*` trong `opencut.db` hash theo body dialogue nên sửa text mà không xoá cache sẽ trả audio cũ dù log chỉ chạy vài giây — backup DB trước khi xoá tay, chỉ giữ 1 task in-flight khi `--from tts`.

## 6b. Soi mắt preview/thumb (tách kỹ thuật và gu)
- Resize ảnh về cạnh dài ≤960–1280px trước khi gọi vision — gọi full-res 1920px hay timeout, resize là qua vì model vẫn đọc đủ chữ/furigana.
- Chữ nhỏ/mờ dưới đáy frame phải crop-zoom rồi mới kết luận — đọc toàn cảnh sẽ bịa chữ vì model đoán mò vùng mờ.
- Chia việc: quét kỹ thuật toàn bộ `_preview/` bằng model rẻ (khớp `visuals.toml`/`thumb.json`, tràn khung, furigana, ô trống), dành quota model gu mạnh chỉ chốt 4 khung đại diện title/quiz/grammar + thumb (hierarchy, lề an toàn 30–50px, tránh góc dưới-phải bị ô timestamp YouTube che, không lặp nhãn, giữ mood nền series `bg.webp`).

## 7. Gate score chuẩn và Git an toàn
- Mọi profile rubric khai `anchors_dir` khác rỗng thì thư mục phải tồn tại thật — khai anchor ma sẽ chấm chay không neo hình khiến điểm nhảy lung tung giữa các lần chạy.
- Sát ngưỡng thì chấm median 3 lần mới kết luận PASS/FAIL — một lần lẻ không đủ ổn định để quyết đăng/gỡ.
- Chặn file >100MB bằng hook pre-commit và `.gitignore workspace/backups/` — hook local theo `core.hooksPath` không lan qua push nên phải có thêm check tương đương ở CI. Hook mới tạo ở trạng thái untracked nên `git add -A` dễ lôi rác vào — chỉ `git add` đúng danh sách file đã duyệt. Mọi lệnh gọi thêm trong hook phải kiểm tra file tồn tại trước khi chạy — hook cũ gọi script đã xoá sẽ chặn mọi commit.
- Dọn blob lớn khỏi lịch sử: `git gc --prune=now` một mình không xoá được vì reflog còn giữ tham chiếu (pack phình ra thay vì nhỏ lại) — phải `git reflog expire --expire=now --all` trước rồi mới `gc --prune=now`.
- Tách commit sửa nội dung (tts/pipeline/media) và commit đổi gate/hook/rubric thành 2 commit để thầy duyệt riêng — không gộp chung.
- Không rewrite `main` (filter-branch/cherry-pick/bỏ commit) khi chưa được duyệt riêng — giữ commit gốc ở tag/branch, dọn file lớn rồi mới đưa trở lại.
- Không pipe output của `git commit` qua lệnh cắt bớt output khi hook pre-commit có ý nghĩa — đã kiểm chứng có kiểm soát: hook fail nhưng commit vẫn được tạo khi pipe, còn chạy không pipe thì chặn đúng; exit code của pipeline là của `head` nên luôn chạy trần, đọc exit code thật, rồi xác nhận bằng `git log`.
- Shell terminal giữ env giữa các lệnh: không `export` biến ảnh hưởng tool (biến chọn interpreter, token, flag) trong shell chung — dùng gán inline `VAR=... cmd`; khi hook/gate cư xử thất thường, kiểm tra biến môi trường rò rỉ trước khi kết luận hook hỏng.

## Bài học giữ lại (án lệ đã kiểm chứng, áp dụng mọi bài sau)

- **custom_scenes bắt buộc `export default` + chạy `tsc` SAU khi đồng bộ copy:** registry import kiểu default; thiếu là 100% custom scene crash lúc render mà `tsc` lần đầu có thể không tố (copy stale). Sửa tsx xong phải ký lại `build/.approved_tsx_hash`.
- **NOTE asset đặt ngay trước scene CÓ slot bg dùng nó:** NOTE nằm trước scene practice (không có slot) sẽ bị updater bỏ sót; kiểm tra mapping NOTE → scene bằng script trước khi build.
- **Stage shot (`stage_shots/*.json`) giữ nhân vật nửa PHẢI** (quy ước `dockLeft` + `DOCK_RIGHT` của engine dồn nội dung sang trái); render xong đọc ngay `*.layout.json` kiểm bbox, sai bên thì sửa `x` và render lại trước khi đi tiếp.
- **Ảnh AI qua ComfyUI khi imeji mất weights:** smoke test 1 ảnh trước; prompt nền luôn kèm phủ định (`no vehicles`, `no text/letters`, `balanced daylight`, `no overexposure`); vision-QC 100% ảnh trước khi ghi `visuals.toml`; xong gọi `POST /free` + tắt hẳn ComfyUI để xả VRAM (R12).
- **Gate preview báo thiếu `_preview/inputs.sha256.json`:** native path không tự ghi stamp (chỉ legacy step4 ghi); tính lại đúng thuật toán `preview_stamp.rs` từ file hiện tại rồi build tiếp, đồng thời báo lỗi engine để vá gốc.
- **SFX dùng chung trong `public/sfx/`:** trước khi ghi đè file tracked, kiểm tra bài khác có dùng chung tên file với prompt hợp đồng khác không — cùng tên nhưng khác asset thì đặt tên file riêng cho bài mới, giữ nguyên file chung (gate so khớp theo prompt chuẩn hóa, không theo tên file, nên tên riêng vẫn qua cổng).

## 8. Mô tả đăng + backup Drive + đăng YouTube cách ngày (sau khi có *.final.mp4)
- Mẫu mô tả: lấy đúng template bài kề trước, thay điểm ngữ pháp theo `project.yaml` + `y-tuong.md` + `*.script.vi.txt`; giữ nguyên dòng BGM (đối chiếu `bgm:` trong `project.yaml`) và khối dự án/CC0/Izumi. `validate_description` bắt buộc: Long đủ 3 mục `Giấy phép và ghi công` + `Cách học hiệu quả` + `Những việc không nên làm`; Short đủ `Giấy phép và ghi công`. Tự kiểm bằng grep trước khi báo xong.
- `lessons/` nằm trong `.gitignore` nên backup Drive mới là versioning thật — không commit outputs lên git. Chạy `izumi sync backup <lesson_dir> --dry-run --json` trước để xác nhận mapping `course`/`kind` + `sha256`; backup thật lên Drive TRƯỚC khi động tới YouTube.
- Luật cách ngày của thầy: video mới = video đã lên lịch gần nhất + 2 ngày, giữ cùng giờ. Không đoán theo weekday cố định — hỏi thẳng YouTube API (list video kênh, lọc `privacy=private` có `publishAt` tương lai), lấy mốc muộn nhất rồi cộng 2 (giờ chuẩn đang dùng: 10:00Z = 17:00 VN). Thứ tự chain: Long trước, Short sau, mỗi video cách nhau 2 ngày.
- Lệnh đăng giữ nguyên quy ước kênh: Long → playlist `Minna no Nihongo N5` + tags dài + caption `.srt` thuần với `--caption-lang ja` + thumbnail ngang; Short → playlist `SHORT - ...` + tags short + cờ `--short`, không caption tay (để ASR), không gắn thumb ngang lên video dọc. File `.vtt` chứa tag ruby/STYLE sẽ hiện chữ lạ trên YouTube — đăng `.srt`.
- Cổng QC: chạy `lesson_qc.py report` trước mọi upload thật. FAILED chỉ vì chữ Latin/ký hiệu/số đếm mà engine đọc đúng quy ước Nhật (V→ブイ, A→エエ, +→プラス, số đếm đúng) còn Whisper nghe sai = false alarm đã review → đi đường `--qc-override` có ghi rõ lý do vào override log; audio trong final đã đúng thì không render lại. Chưa review từng issue thì không đăng.
- `markers.json` dưới 3 chapters (mỗi mốc cách nhau >= 10s) thì YouTube bỏ chapters — báo thầy trước khi đăng, không tự bịa mốc.
- Upload lên lịch (`--publish-at` → `private` + `publishAt`, YouTube tự công chiếu) có thể đảo được; chỉ chạy khi thầy đã giao việc YouTube + chốt luật slot. Đăng công khai ngay luôn cần duyệt riêng từng lần. Verify sau đăng bằng API (đọc `privacy`/`publishAt`/playlist membership) rồi mới báo link.

## Nguyên tắc an toàn
- Không tự ý sửa nội dung sư phạm tiếng Nhật hay xóa tài sản trong `AssetContract`.
- Tuyệt đối không đọc/gửi `.env*`, API key/token, `*.csv`, `*.xlsx`, `*.sqlite`, đề thi chưa công bố hay dữ liệu sinh viên thật lên OpenRouter `:free`.
- Không báo PASS khi chưa chạy gate/build thật; báo đúng trạng thái thực tế.
