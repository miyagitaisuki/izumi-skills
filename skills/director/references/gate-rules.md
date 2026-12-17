# Checklist Tự Kiểm Tier-1 & Chuẩn Hậu Kỳ (`director`)

Rà soát toàn bộ mục dưới đây **trước khi** lưu Local (`izumi-studio-rust/apps/opencut/lessons/<ten>/`) hoặc tải file lên Google Drive `05_BAI-MOI/<Ten_Sach>/<Ma_Bai>/` (hoặc thư mục bài cũ `05_BAI-MOI/<ten-bai>/`):

## 1. Luật Gate Tĩnh (`izumi gate director`) & Ngưỡng Độ Dài (`W01`)
- **Neo thời gian:** Cấm giây cứng (`start_s`, `end_s`, `duration_s`). Mọi cảnh bắt buộc neo bằng `anchor` (`u00..u02`) hoặc `cue_start`.
- **Chống thiếu dẫn nhập Quiz (`DIR_QUIZ_MISSING_INTRO` — Phase 3.1):** Mọi cảnh luyện tập/quiz (`practice`) phải có câu dẫn/ngữ cảnh mở trước khi hiện câu hỏi, không nhảy thẳng vào đề trắc nghiệm khô khan.
- **Chống thời tiết ngoài trời trong nhà (`DIR_INDOOR_WEATHER_PARTICLES` — Phase 3.1):** Không gắn hiệu ứng/hạt thời tiết ngoài trời (mưa, tuyết, cánh hoa rơi dày) cho bối cảnh trong nhà (`CLASS`, `OFFICE`, phòng họp).
- **Pointer accent & tên thật trong registry Lottie:**
  - Chỉ dùng tên Lottie có thật trong registry: **`arrow_handdrawn`**, **`circle_highlight`**, **`circle_highlight_blue`** (hoặc nhóm không cần tọa độ `badge_*`, `stamp_*`, `swap_arrows`, `confetti_burst`).
  - **TUYỆT ĐỐI CẤM** tự chế tên không tồn tại trong registry như `arrow_point`, `circle_focus`, `underline_key` (gây lỗi `izumi gate director`).
  - Mọi `accent` bắt đầu bằng `arrow_`, `underline_`, `circle_` **BẮT BUỘC phải có `accent_pos` khác rỗng**. Nếu không cần trỏ tọa độ, đổi sang `badge_*`, `stamp_*`, `swap_arrows`, `confetti_burst`.
- **Đồng bộ `custom_scene` (~50/50):** Khai báo thẳng `"main_component": "custom_scene"` trong `storyboard.json` cho ~50% số cảnh tùy biến để khớp `storyboard coverage`.
- **Cảnh luyện đọc / shadowing (`> 8s`):** Ghi chú rõ trong cảnh để Coder gắn `allow_static = true` trong `visuals.toml`.
- **Giới hạn độ dài câu/nhãn (`W01`) & chuẩn cấp độ:**
  - Lời giải thích tiếng Việt (`vi`) giữ `<= 82` ký tự/câu; dòng tiếng Nhật trên thẻ `<= 48` ký tự; `text_lines` ngắn gọn và bám đúng cấp độ bài (ví dụ chuẩn N5 cho Minna, không nhồi câu dài/meta).
  - Cảnh hội thoại (`dialogue` / `conv`) tối đa `<= 5` dòng thoại; `note`/`label` tiếng Việt không chen chữ Nhật trần ngoài dấu `「」`.
  - `title_card` tiêu đề ngắn gọn, tối đa **2 dòng** (`<= 42` ký tự); lược bỏ dấu `「」` thừa nếu gây chật và **CẤM để ngắt dòng tách đôi giữa một mẫu câu Nhật** (ví dụ `「〜と / き」`).
- **Short (`<= 8s` không đứng hình):** Chọn 1 ý đinh duy nhất và rải đủ thẻ ví dụ qua các cue liên tiếp (thường 4 thẻ liên tiếp) sao cho khoảng cách giữa 2 lần đổi khung hình `<= 8s`. KHÔNG chèn dòng meta thừa vào danh sách ví dụ Short.
- **3 lớp cảnh & chống lặp `shot_card` (`catalog/shot_registry.json` — 18 Shot Cards):** Mỗi cảnh đủ `background`, `main_component`, `overlay` (nếu dùng phải thuộc **14 overlay được phép dùng**, cấm `camera_viewfinder`, `next_stop_hud`, `cinema_letterbox`, và **không** đưa tên `tactile` như `washi_grain`/`halftone_accent`/`blueprint_grid` vào `overlay`); không lặp cùng một `main_component` ở 2 cảnh liền kề. Khi chọn `shot_card` (6 Native Moves + 7 Shared Shot Cards gồm `GlassBentoCard`, `MarkerHighlightShotCard` + 5 Primitives, tra qua `izumi-mcp`: `list_shot_cards`/`get_shot_spec`; trường `signal` và `reference_patterns` từ `card_signals.json` chỉ là gợi ý advisory, không khóa cứng), tuân thủ cổng chống lặp (`SHOT_REPEAT_CONSECUTIVE`, `SHOT_REPEAT_ABA`, `SHOT_REPEAT_DOMINANCE`, `STAGE_PRESET_REPEAT_*`): cấm `A-A`, cấm `A-B-A`, và 1 `shot_card` (dùng `>= 2` lần) không vượt `40%` tổng số cảnh `scenes.len()` của bài (Error cứng cho bài `>= 6` cảnh; Warning cho bài `< 6` cảnh gồm Short `<= 4` cảnh). `continuity_group` **chỉ miễn trừ lặp `A-A` cho `stage_preset` và `shot_card` sân khấu (`living_stage_backdrop` / `stage_preset:*`)**, không miễn trừ cho các `shot_card` thường.
- **Pin phiên bản trong `project.yaml`:** Ghi rõ `content_pack_version` và `style_version` trong `project.yaml` để đồng bộ với catalog SSOT (`catalog/assets.manifest.json`, `catalog/shot_registry.json`) và `asset.lock.json` (`sha2`).
- **Ràng buộc Advisory mới (PR #169 & PR #172 — `STYLE-INVARIANTS.md` §4, §7, §10):**
  - **Thời lượng đọc CJK (`CODER_CJK_READCHECK_SHORT`):** Với cảnh có câu hỏi/công thức tiếng Nhật dài (`question`, `jp`, `rule`, `text`, `verdict`, `headline`), đảm bảo lời thoại/cue đủ dài tối thiểu `max(2.5, cjk_chars / 4.5 + 1.5)` giây để người học kịp đọc.
  - **Nền động `stage_preset` (`CODER_STAGE_PRESET_UNKNOWN`, `CODER_STAGE_ON_GRAMMAR_BOARD`):** Hiện chỉ có preset `"sunny_city_park"` (`stage_time_of_day`: `0.15` sáng / `0.65` hoàng hôn / `0.92` đêm). Chỉ chỉ định cho `vn`/`dialogue`/Intro/Outro; **CẤM** gắn cho `grammar`, `compare`, `chart`, `GrammarTeardown`, `VerdictSlamPanel`.
- **Khối `creative_direction` & `asset_contract` (`AssetContract` tên thật, khớp 1-1):**
  - Có đủ `mood`, `visual_metaphor`, `palette_bias`, `pacing_notes` và khóa JSON `asset_contract` cam kết đủ 4 lớp (`blender_shots`, `ai_images`, `illustrations`, `sfx_cues`).
  - **`illustrations`:** Ở bước Director **trước khi `@coder` tạo `custom_scenes/*.tsx`**, để `[]` trong `asset_contract.illustrations` (vì `izumi gate director` tại `director.rs:411` kiểm tra tồn tại thật `custom_scenes/<name>.tsx` hoặc `illustrations/<name>.png|jpg|webp` trên đĩa), và ghi rõ **5–6 tên component `.tsx` dự kiến** trong `general_notes` (có thể gợi ý dùng **6 Native Moves** của `custom-kit`: `VerbMotionCard`, `GrammarTeardown`, `PaceLadderReveal`, `VerdictSlamPanel`, `FocalSweepHighlight`, `ProgressTickHud`) để `@coder` bổ sung vào `asset_contract.illustrations` sau khi tạo file (CẤM liệt kê 14 tên minh họa không tồn tại).
  - **`sfx_cues`:** BẮT BUỘC ghi **giống hệt 1-1** với `scenes[].sfx_prompts` (cùng tên file không đuôi nếu tái sử dụng từ `public/sfx/`/`assets.md`, hoặc cùng chuỗi `"<tên_file>: <mô_tả>"` nếu tạo mới — **CẤM** khai ID trần ở `asset_contract.sfx_cues` rồi viết `"id: prompt"` ở từng cảnh).
  - **`blender_shots`:** ghi tên `<shot>` thật khớp 1-1 với `blender_shots/<shot>.json`.
- **Chuẩn màu `DESIGN.md` (`1A + 2A`) & chống nền cam chữ đỏ:**
  - Áp dụng bắt buộc cho thân video `japanese_lesson_v1` (và `code_review_v1` nếu không yêu cầu riêng); **miễn trừ** cho Thumbnail Mục 3.5, `personal_memory_pet`, và `experimental`.
  - `creative_direction.palette_bias` khóa hệ xanh–trắng `C` trong `DESIGN.md`; mọi `image_prompt` nền cảnh (cho `imeji_v2` local) **phải kèm `"16:9 visual novel background"`** (để engine tự chọn preset `bg_anime` `1024×576` thay vì `ui_flat` `256×256`) và **dùng ngôn ngữ ánh sáng tự nhiên dương tính** (*"crisp bright daylight, cool cerulean blue and clean white palette, airy anime background, sharp architectural lines, 16:9 visual novel background"*, không dùng `warm daylight` và không nhồi `no sunset, no orange, no warm amber tint` vào positive prompt).
  - Highlight ngữ pháp (`[[...]]` & bảng cấu trúc) dùng hệ xanh `EC-01` (Phương án C: ô đặc navy chữ trắng, đảo sang ô sky trên bong bóng navy), dành riêng đỏ `EC-03` cho lỗi sai (`×`), giữ ngoại lệ `C.chalk` cho bảng phấn (`EC-08`).
- **Chuẩn viết `image_prompt` minh họa Chibi đa cảnh (NetaYume v3.5 — `16:9` & `9:16`):**
  - Với các cảnh cần tranh minh họa có nhân vật chibi (tặng quà, chỉ đường, chuyển đồ, nấu ăn, Short kể chuyện), mỗi mục trong `storyboard.json` ghi rõ `id`, `seed` gốc và mô tả tiếng Anh đầy đủ theo **4 phần cố định** để `@builder` chạy thẳng trên ComfyUI (`D:\AI\izumi-chibi-gen`):
    1. **Bối cảnh lặp cố định** giữa các cảnh cùng chuỗi.
    2. **Vị trí trái/phải + mô tả ngoại hình lặp y hệt từng từ** cho mỗi nhân vật (tóc, mắt, phụ kiện, trang phục).
    3. **Hành động, biểu cảm, số lượng đồ vật rõ ràng** (`one white gift box`) và **khóa sĩ số** (`Exactly two characters.` / `Exactly one character.`).
    4. **Vùng trống UI cho Remotion:** chừa tường trống phía trên đầu (cho nhãn/mũi tên/biểu tượng) và sàn trống ở 1/4 dưới nếu là Short `9:16`.
  - **Cấm yêu cầu AI vẽ chữ, mũi tên, dấu `?` hay nhãn** (toàn bộ phủ bằng Remotion). Các khung giải thích đơn giản chỉ có nhân vật đứng trên nền hành lang/lớp học → chỉ định tái sử dụng sprite + nền có sẵn, không tạo `image_prompt` thừa. Các cảnh tổng kết 4–5 hình nhỏ cuối bài tái sử dụng lại đúng bộ ảnh đã sinh.
- **Bắt buộc đặt prompt sinh tài sản ngay trong `scenes[]` (cho `izumi pipeline assets2b`):** Mọi ảnh AI trong `asset_contract.ai_images` phải có `image_prompt` (hoặc `image_prompts`) ở đúng cảnh tương ứng trong `scenes[]` (kèm `scene_id`), và mọi SFX trong `asset_contract.sfx_cues` phải có `sfx_prompts` ở đúng cảnh tương ứng trong `scenes[]`. **KHÔNG gắn `image_prompt` vào cảnh `practice` không có nền `bg`** (vì `assets2b` sẽ đòi `bg = "imeji-images/..."` cho mọi cảnh có `image_prompt`). **CẤM chỉ để prompt trong `asset_contract`** (sẽ khiến `assets2b --dry-run` báo `has_requests=false`, `imeji_assets.json` rỗng).
- **Đồng bộ bàn giao sang Coder (`<ten>` & `<shot>`):** Quy ước `<ten>` = giá trị trường `lesson` trong `project.yaml`. Nếu bài có shot Blender, mỗi mục trong `blender_shots` của `storyboard.json` **bắt buộc ghi tường minh tên `<shot>` khớp 1-1** với file `blender_shots/<shot>.json` (đã viết đúng schema engine mới ở `references/assets-and-presets.md`) để Coder trỏ đúng đường dẫn.

## 2. Chuẩn Hậu Kỳ YouTube / Short (`<ten>.description.txt` — theo `AGENTS.md` quy tắc 18)
- **Định dạng tiêu đề YouTube chuẩn vidIQ (chốt 2026-12-11, thay Option A cũ):**
  Đưa điều người xem học được lên đầu bằng tiếng Việt, sau đó mới tên giáo trình + số bài (ví dụ: `Thể て trong 11 phút: 〜てください・〜ています | Minna no Nihongo Bài 14`).
  - Series chuẩn: `【TRY! N2】`, `【Minna no Nihongo】`, `【Tiếng Nhật thương mại】` (loạt thương mại dùng `Chương <N> ①` thay `Bài X`).
  - Đặt từ khóa tiếng Việt quan trọng trong ~60 ký tự đầu (ưu tiên `Minna no Nihongo`, `học tiếng Nhật`, `JLPT N2`), cắt ở 100 ký tự.
  - **KHÔNG** gắn đuôi lặp `| Tiếng Nhật cho người Việt`.
- **Nội dung mô tả bắt buộc:**
  - **Video dài:** bắt buộc có đủ 3 mục `"Cách học hiệu quả:"`, `"Những việc không nên làm"`, `"Giấy phép và ghi công"` (thiếu sẽ bị script publish chặn), kèm mốc chia chương khớp video thật và ghi công nhạc nền (nếu dùng Lyria).
  - **Short:** có giới thiệu mẫu câu + ví dụ, dòng `Dự án: dạy tiếng Nhật bằng tiếng Nhật cho người Việt (OpenCut IMEJI).`, mục `"Giấy phép và ghi công"`, và gắn link video dài; **Short không đặt thumbnail riêng**.
