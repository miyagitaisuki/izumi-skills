# Cú pháp `visuals.toml`, 5 Cảnh báo Advisory & 8 Bẫy Thực Chiến (`coder`)

## 1. Quy chuẩn cú pháp `izumi.visuals.toml/2`
- Dòng đầu bắt buộc cho bài mới: `schema = "izumi.visuals.toml/2"` (`izumi.visuals.toml/1` chỉ giữ tương thích ngược bài cũ; **CẤM** `vislib.ops` hoặc `make_visuals.py`). Tùy chọn: `outfit = "izumi_teacher"` / `"izumi_casual"`.
- Mỗi cảnh là `[[scene]]` với `call = "vn" | "dialogue" | "practice" | "conv" | "custom_scene"`, hỗ trợ `id`, `shot_card` (khớp **28 Shot Cards** trong `catalog/shot_registry.json`, tra sống qua `izumi-mcp` v2: `get_studio_brief`/`list_shot_cards`/`get_shot_spec` hoặc `izumi catalog brief --role coder`; trường `signal` và `reference_patterns` từ `catalog/card_signals.json` chỉ là gợi ý advisory, không khóa cứng) và `continuity_group` (chỉ miễn trừ lặp `A-A` cho chuỗi cảnh chung `stage_preset` hoặc `shot_card` sân khấu `living_stage_backdrop` / `stage_preset:*`).
- Neo thời gian bằng `cue = <int>`, `until = <int>` (hoặc `span = [c0, c1]` cho `custom_scene`). **Cấm** giây cứng, hex màu tay, và viết `.visuals.json` bằng tay.
- **Cờ & khóa cấp `[[scene]]` bắt buộc nhớ:**
  - `allow_static = true`: **CHỈ** dùng cho prop `allowStatic={true}` của `SummaryCheatSheet` trong `.tsx` cho cảnh luyện đọc/shadowing `> 8s` (tắt Ken Burns/entrance motion tương ứng); **KHÔNG đặt khóa `allow_static = true` lên `[[scene]]` có `call = "vn"`** vì parser `vislib_toml` báo `khoá lạ "allow_static"`.
  - `caption_safe = true`: bật vùng an toàn phụ đề trên cảnh cần chừa không gian sub.
  - `hide_sprite = true`: **BẮT BUỘC** gắn trên cảnh dùng nền video/ảnh đã có nhân vật dựng sẵn (cả cảnh `title_card` mở đầu lẫn `custom_scene` dùng layout `right_panel_640px`) để tránh trùng 2 sprite và tránh `OVERLAP_COLLISION`.
  - **4 khóa mới hợp lệ trên cả 5 loại cảnh (PR #169 & PR #172 — `crates/izumi-vislib/src/visuals_toml.rs`):**
    - `bgm_duck_before_ms`: số nguyên `0..=2000` (khuyến nghị `350..=600` ms theo `STYLE-INVARIANTS.md` §7 để hạ BGM `-24 dB` trước cú chốt; ngoài `0..=1000` bị Advisory `CODER_BGM_DUCK_OUT_OF_RANGE`).
    - `sfx_snap_frame`: số nguyên `>= 0` (offset frame khớp SFX; `< 0` bị Advisory `CODER_SFX_SNAP_INVALID`).
    - `stage_preset`: chuỗi chọn nền động dùng chung `LivingStageBackdrop`, hiện `sunny_city_park`, `cozy_podcast_studio`, `night_tokyo_lounge` (Advisory `CODER_STAGE_PRESET_UNKNOWN` hiện chỉ chấp nhận `sunny_city_park`). **CHỈ dùng cho cảnh bối cảnh (`vn`, `dialogue`, Intro/Outro); CẤM dùng trên bảng ngữ pháp/so sánh/biểu đồ** (`grammar`, `compare`, `chart`, `GrammarTeardown`, `VerdictSlamPanel` — bị Advisory `CODER_STAGE_ON_GRAMMAR_BOARD`).
    - `stage_time_of_day`: số thực `0.0..=1.0` điều khiển ánh sáng `LivingStageBackdrop` (`0.15` sáng, `0.65` hoàng hôn, `0.92` đêm).
- Khóa bảng số (`danmaku`, `bubbles`) viết trong dấu nháy kép (`"2" = [...]`).
- Nền: trên `vn` / `dialogue` / `practice` / `custom_scene` dùng khóa `bg` ở top-level với hằng số `BG` (`"CLASS"`, `"OFFICE"`), đường dẫn có `/` tồn tại trong `assets.md`, hoặc `imeji-images/<ten_file>.png` (sau pha `@builder`).
- Bảng dựng sẵn (`cards`, `email`, `compare`, `title_card`, `grammar`, `kaiwa`, `chalkboard`...) viết bằng `[scene.data]` / `[scene.board]` (TOML 1.0) hoặc inline table 1 dòng (`{ fn = "...", args = [...], kwargs = {...} }`).
- Tuple: mảng toàn giá trị đơn nằm trong mảng tự thành tuple; tuple đứng riêng viết `{ tuple = [...] }`. TOML không có `null`: dùng `""` cho icon bỏ trống.
- `[intro]`, `[outro]`, `[short]`, `[save]` (`check = true`, `strict = true`) là bảng đơn. Đối chiếu đúng schema trong `01_QUY-TAC/VISUALS-TOML-MAU.md` khi khai báo `bgm` và `sfx` (không tự bịa khóa `sfx`, `accent_duration` hay `accent_at` dạng số ngoài schema trên `[[scene]]`).

## 2. 8 Bẫy Thực Chiến Bắt Buộc Tránh
1. **Schema `vislib_toml` (`check_keys`) & cú pháp `overlay`:** Parser `vislib_toml` kiểm tra nghiêm ngặt từng khóa (`check_keys`). Sau PR #148/#169/#172, `vislib_toml` đã nhận `id`, `bgm_duck_before_ms`, `sfx_snap_frame`, `stage_preset`, `stage_time_of_day` ở mọi cảnh, `overlay`/`accent` ở `conv`, `overlay`/`bg` ở `dialogue` và `custom_scene`, và `background` tùy chọn trong `title_card`. **Vẫn CẤM** đặt các khóa ngoài schema lên `[[scene]]` (như `sfx`, `accent_duration`, hay `accent_at` dạng số). Khóa `overlay` bắt buộc viết dạng bảng `overlay = { kind = "washi_paper" }` (hoặc `[scene.overlay]` có `kind = "..."`), **TUYỆT ĐỐI KHÔNG** viết chuỗi trần `overlay = "washi_paper"` và **KHÔNG** điền tên `tactile` (`washi_grain`, `halftone_accent`, `blueprint_grid`) vào `overlay`.
2. **Cảnh hội thoại & `title_card` có nền video/ảnh:** Với `call = "conv"` dùng `title_card` trên nền video (nếu có), đặt `hide_sprite = true` và truyền `background = "<đường_dẫn_video_tồn_tại>"` trong `data.kwargs` (legacy `blender-shots/<ten>/<shot>.mp4` chỉ dùng cho bài cũ; bài mới dùng `stage_preset`/nền ảnh) (engine tự dạt trái bảng tiêu đề `<= 1040px`, xuống tối đa 2 dòng). Với cảnh hội thoại có ảnh nền riêng, đặt `bg = "..."` trên `call = "dialogue"` / `"vn"` (hoặc `background` trong `[scene.data.kwargs]` của `conv`).
3. **Khi bài có bảng `[short]` (giới hạn đứng hình `<= 8s`):** `start = [a, b]` BẮT BUỘC thỏa `b < grammar.cue < ex1 < ex2`. Phân bổ các ví dụ qua các cue liên tiếp trong `[short]` sao cho **khoảng cách giữa 2 lần đổi thẻ tối đa `<= 8 giây`** (thường dùng 4 thẻ ví dụ liên tiếp) để không bị đứng hình rớt `short qc` — đồng thời đối chiếu 1-1 nội dung từng thẻ với đúng dòng cue tương ứng trong `<ten>.script.vi.txt` để tránh lệch âm–hình, và **KHÔNG chèn dòng meta thừa** vào `[short].examples` (`Short.tsx` tự giữ 2 thẻ gần nhất, tự gắn sprite từng câu và tự lấy badge cấp độ từ `project.yaml`).
4. **Pose thật `izumi_teacher/` & `[outro].video_bg`:** Ưu tiên 7 file pose có thật trong `assets.md` (`explaining.png`, `pointing.png`, `proud.png`, `clap.png`, `wink.png`, `bow.png`, `worried.png` — luôn đối chiếu lại đuôi file theo `assets.md` hiện hành) thay vì dựa vào fallback. Riêng `stage_shots/*.json` dùng sprite thật `izumi-vn/izumi_teacher/O01_explaining.webp`, `O01_pointing.webp`, `O01_proud.webp` (CẤM đường dẫn cũ `sprites/izumi/izumi_school/...`). Luôn đặt `[outro].video_bg` là file tồn tại trong `assets.md`.
5. **Ảnh AI (`imeji_v2`), tiền tố mã bài, cảnh kể chuyện toàn màn hình & CẤM âm thầm thế phông có sẵn:**
   - **Tiền tố mã bài bắt buộc:** tên file ảnh AI phải có tiền tố mã bài (vd `b28_ai_01_cold_open.png`, `b28_ai_short_01_baking.png`) để không ghi đè ảnh cùng tên của bài trước.
   - **Cấm âm thầm thế phông có sẵn:** đối với cảnh kể chuyện toàn màn hình (Cold Open, xen giữa thân bài, Short) yêu cầu ảnh ComfyUI chibi (mỗi lúc 1 bong bóng chat phía trên đầu người nói: tên, câu Nhật furigana, 1 dòng nghĩa Việt; không bảng chữ, không phụ đề đáy trùng nội dung), **nếu thiếu ảnh hoặc dịch vụ sinh ảnh chưa chạy thì DỪNG và báo thầy — tuyệt đối không tự thế bằng phông có sẵn** cho bản dựng.
   - **Pha `@coder` dựng nháp trước khi sinh ảnh (CHỈ khi chưa chạy `@builder`):** chỉ gắn `# NOTE(Izumi/imeji_v2): imeji-images/<prefix>_<ten_file>.png` và ghi rõ vào mục `[CHƯA XÁC MINH]` là đang chờ `@builder` sinh ảnh + thầy duyệt trước khi ghép ảnh thật (KHÔNG dùng `TODO`, KHÔNG coi nền stock tạm là xong). Khi ảnh thật đã sinh và thầy đã xem duyệt, ghép trực tiếp `imeji-images/<prefix>_<ten_file>.png`.
   - **Xử lý cảnh `practice` nếu `storyboard.json` đầu vào đã gắn `image_prompt`:** Không để `practice` rỗng `bg` khi `storyboard.json` có `image_prompt` ở cảnh đó (vì `assets2b` sẽ báo `<scene> <- (rỗng)`). Nếu `storyboard.json` upstream đã lỡ gắn `image_prompt` cho `practice`, `@coder` phải gán `bg` hợp lệ kèm `# NOTE(Izumi/imeji_v2)` ngay trên `[[scene]]` `practice` đó (hoặc Fail-Closed báo thầy sửa upstream nếu cảnh đó chủ đích không dùng nền).
   - **Pha Build Local thuộc vai `@builder`:** Toàn bộ bước sinh ảnh NetaYume (`ComfyUI :8188`), sinh SFX (`imeji :8002` / `assets2b --skip-images`), đồng bộ `# NOTE(Izumi/imeji_v2)` & `build/assets2b_manifest.json`, xả VRAM R12, bật `textts`, soi nhanh `--lookdev-sample`, `izumi pipeline build` và `izumi gate score` được **bàn giao trọn vẹn sang skill `@builder`** qua Prompt Bàn Giao ở cuối câu trả lời.
6. **Nền stage/video cũ (legacy):** Bài cũ còn `blender-shots/<ten>/<shot>.mp4` thì dùng `bg`/`background` trỏ đúng file (luôn kèm `hide_sprite = true` nếu shot đã chứa nhân vật); bài mới dùng `stage_preset` (Three.js) hoặc nền `imeji-images/`/`scenes/background/`.
7. **Trần tái dùng ảnh nền `<= 35%` (`MEDIA_IMAGE_REUSE_TOO_HIGH`):** Đa dạng hóa ảnh nền giữa các cảnh bằng kho ảnh trong `assets.md`; không lặp lại 1–2 ảnh nền quen thuộc quá nhiều cảnh khiến tỷ lệ tái dùng vượt ngưỡng `35%` của `izumi gate score`.
8. **Guardrails ký tự & Furigana:**
   - KHÔNG lồng `{furigana}` bên trong `[[...]]`.
   - **CẤM đặt chữ số ASCII (`0–9`) ngay trước `{furigana}`** (ví dụ `第1{だいいち}`) — viết Kanji đầy đủ (`第一{だいいち}`) hoặc tách chữ số ra ngoài cụm `{...}`.
   - Giữ nguyên nội dung tiếng Việt theo `notes` trong `storyboard.json`; thuật ngữ Nhật trong câu Việt đặt trong `「」`.
   - Trần ký tự: `grammar` pill/label `<= 14`, `result.text <= 11`, `title_card` title `<= 42` (bỏ `「」` thừa nếu chật, không ngắt dòng giữa mẫu ngữ pháp Nhật) / subtitle `<= 36`, `cards` JP `<= 23` / VI `<= 30`.

## 3. Overlay được phép dùng & Overlay bị cấm (`crates/izumi-gate/src/presets.rs`)
- **14 overlay được phép dùng:**
  - **10 nền tảng:** `dust_particles`, `god_ray`, `grid_notebook`, `impact_flash`, `line_badge`, `luminous_ribbon`, `magical_transition`, `speedlines`, `washi_paper`, `white_flash`.
  - **4 Phase 5C:** `shutter_flash`, `eye_blink_reveal`, `chromatic_pulse`, `striped_iris_wipe`.
- **2 overlay có trong `presets.rs` nhưng CẤM DÙNG trong `visuals.toml` bài giảng:**
  - `camera_viewfinder`: sinh chữ `REC ● 60FPS` cỡ `20px < 28px` (`FONT_TOO_SMALL`).
  - `next_stop_hud`: sinh nhãn hardcoded `"next: Next lesson"` cỡ `13–21px` (`FONT_TOO_SMALL` + trừ điểm `technical_polish`).
  - **Xử lý khi `storyboard.json` upstream lỡ chỉ định 1 trong 2 overlay này:** Tự động thay sang overlay an toàn (`washi_paper`, `grid_notebook`, `dust_particles`, `luminous_ribbon`) dạng `overlay = { kind = "..." }` và ghi rõ vào báo cáo bàn giao.
- **CẤM TUYỆT ĐỐI (không hợp lệ trong `presets.rs`):** `cinema_letterbox` / `CinemaLetterbox` và các tên cũ (`sunbeam_diagonal`, `sparkle_dust`, `bokeh_*`, `light_leak_warm`).

## 4. Cổng Chống Lặp Shot Card, `asset.lock.json` & 5 Cảnh báo Advisory trong `izumi gate coder`
- **Cổng chống lặp `shot_card` & `stage_preset` (PR #187 — Error cứng cho bài `>= 6` cảnh, Warning cho bài `< 6` cảnh gồm Short `<= 4` cảnh):**
  - `SHOT_REPEAT_CONSECUTIVE` / `STAGE_PRESET_REPEAT_CONSECUTIVE`: cấm lặp trực tiếp `A-A` ở 2 cảnh liền kề (`continuity_group` **chỉ miễn trừ cho `stage_preset` và `shot_card` sân khấu `living_stage_backdrop` / `stage_preset:*`**, không miễn trừ cho các `shot_card` thường).
  - `SHOT_REPEAT_ABA` / `STAGE_PRESET_REPEAT_ABA`: cấm mẫu `A-B-A` (quay lại cùng 1 `shot_card` / `stage_preset` ngay sau 1 cảnh xen giữa).
  - `SHOT_REPEAT_DOMINANCE` / `STAGE_PRESET_REPEAT_DOMINANCE`: cấm 1 `shot_card` (dùng `>= 2` lần) chiếm `> 40%` tổng số cảnh của bài (`scenes.len()`).
- **Kiểm tra `asset.lock.json` (`sha2`, PR #186):** Thiếu hoặc lệch hash lockfile là Warning ở `preview` và **Error cứng** ở `final`.
- **Cảnh báo `CODER_DOUBLE_TEXTURE_STACK`:** Không bật đồng thời `tactile` (`"washi_grain"`, `"blueprint_grid"`, `"halftone_accent"`) trên `CustomSceneFrame` trong `.tsx` **và** `overlay = { kind = "washi_paper" }` trên `[[scene]]` tương ứng trong `visuals.toml` — chỉ giữ 1 lớp texture giấy duy nhất.
- **5 Cảnh báo Advisory (`Severity::Warning`, PR #169 & PR #172) phải giữ sạch (0 Warning):**
1. **`CODER_BGM_DUCK_OUT_OF_RANGE`**: `bgm_duck_before_ms` ngoài khoảng `0..=1000` (khuyến nghị `350..=600` ms theo `STYLE-INVARIANTS.md` §7).
2. **`CODER_SFX_SNAP_INVALID`**: `sfx_snap_frame < 0`.
3. **`CODER_CJK_READCHECK_SHORT`**: `anchor.duration_s` (hoặc `duration_s`) ngắn hơn `max(2.5, cjk_chars / 4.5 + 1.5)` giây cho chữ Nhật trong `question` hoặc `props` (`jp`, `rule`, `text`, `verdict`, `headline`).
4. **`CODER_STAGE_PRESET_UNKNOWN`**: `stage_preset` khác `"sunny_city_park"` (Advisory hiện chỉ chấp nhận giá trị này; `stage_presets.toml` còn `cozy_podcast_studio`, `night_tokyo_lounge`).
5. **`CODER_STAGE_ON_GRAMMAR_BOARD`**: gắn `stage_preset` trên cảnh có `kind` thuộc `grammar | compare | chart` hoặc `component` thuộc `GrammarTeardown | VerdictSlamPanel`.

## 5. Chữ ký hàm `vislib_toml` & Lưu ý MCP Windows (đã xác minh từ `minna-27`)
- **`compare()`**: bắt buộc **5 tham số vị trí** `(title, left_title, left_items, right_title, right_items)` — không hỗ trợ kwargs `left_note` / `right_note`.
- **`grammar()`**: `kwargs.join` chỉ nhận `"+"` hoặc `"→"` (cấm `"vs"`).
- **`[short]` (`profile = "situation_mini"`)**: trong `beats[].text` phải tô sáng **đúng 1** cụm `[[...]]` (2 cụm trở lên sẽ rớt guardrail).
- **Lệch đường dẫn & Windows `\\?\` trên MCP**: `izumi_gate_check` nhận `apps/opencut/lessons/<ten>`, còn `opencut__gate_coder` nhận `lessons/<ten>`. Trên Windows, MCP `izumi_validate_visuals` có thể gãy `TS18003` do tiền tố `\\?\` trong `build/.tsconfig.custom_gate.json` → luôn đối chiếu lại `CODER_TSX_TSC` bằng CLI `izumi gate coder "apps/opencut/lessons/<ten>"`.
