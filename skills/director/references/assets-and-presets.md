# Danh mục Preset Three.js 2.5D, Schema Stage Shot, Overlay, Audio & Nền Động (`director`)

## 1. 8 Preset Three.js 2.5D hợp lệ (`apps/opencut/apps/intro/src/stage/presets/presets.json`; nguồn port 1-1 từ 8 preset Blender cũ)

| Tên preset | Thời lượng (s) | Góc quay | Safe zone | Ánh sáng | Prop | Dùng tốt nhất cho |
|---|---:|---|---|---|---|---|
| `office_dialogue` | 4.0 | `dolly_in` | `bottom_subtitle_180px` | — | — | Hội thoại văn phòng 2.5D, xóa phông nền |
| `cafe_morning_props` | 2.5 | `dolly_in` | `bottom_subtitle_180px` | `morning` | `mug`, `book` | Góc ban mai, đạo cụ 3D cà phê & sách + hoa anh đào |
| `hook_drama` | 2.5 | `dutch_tilt` | `center_upper_title` | — | — | Mở đầu cao trào / tình huống bất ngờ |
| `grammar_focus_book` | 3.0 | `low_angle` | `right_panel_640px` | `morning` | `book`, `clock` | Nhấn điểm ngữ pháp với sách & đồng hồ 3D |
| `chapter_whip_transition` | 2.0 | `whip_pan` | `center_title_band` | `morning` | `sign` | Chuyển chương tốc độ cao + bảng 3D + confetti |
| `emotional_story_zoom` | 3.5 | `dolly_zoom` | `bottom_subtitle_180px` | `morning` | — | Cao trào cảm xúc / văn hóa Nhật |
| `business_desk_mail` | 3.0 | `dolly_in` | `right_panel_640px` | `business` | `desk`, `phone`, `mug` | Bài email / tiếng Nhật thương mại |
| `daily_japan_props` | 2.5 | `low_angle` | `bottom_subtitle_180px` | `morning` | `bento`, `ic_card`, `torii` | Đời sống Nhật (Minna / N2 / Shorts) |

- **Góc quay (`camera.preset` trong `stage_shots/*.json` / preset Three.js) — CHỈ nhận đúng 6 giá trị:** `dolly_in`, `low_angle`, `top_down`, `dutch_tilt`, `whip_pan`, `dolly_zoom`. **TUYỆT ĐỐI CẤM** tự chế tên ngoài danh sách (như `drift_right`, `pan_left`, `zoom_in` — engine sẽ crash khi render), và **CẤM dùng `dolly_zoom`** cho shot làm nền bảng / outro board (dùng `dolly_in` để không làm nhân vật Izumi trượt khỏi khung).
- **Prop `.glb` có sẵn (`assets/props/`):** `bento`/`bento_box`, `ic_card`, `lantern`/`lantern_chochin`, `ramen`/`ramen_bowl`, `phone`/`smartphone`, `desk`/`study_desk`, `torii`/`torii_mini`. Prop vẽ bằng code: `mug`, `book`, `clock`, `sign`, `box`.
- **Cấm đặt prop 3D lên ảnh nền 2D đã vẽ sẵn bàn/đồ vật:** Khi ảnh nền 2D đã có sẵn mặt bàn, máy tính, cốc... phải để `"props": []` để tránh vật thể 3D bị lơ lửng, lệch phối cảnh hoặc đè lên nhân vật.

## 2. Schema JSON chuẩn của `stage_shots/<shot>.json` (`Stage25DSpec`)
`Stage25DCanvas` chỉ đọc cấu trúc chuẩn bên dưới — **TUYỆT ĐỐI CẤM format cũ** (KHÔNG viết `background` dạng chuỗi, KHÔNG dùng khóa `characters`, KHÔNG dùng `duration_sec`, và KHÔNG bỏ qua `layers[]` hay `camera.preset`):

```json
{
  "resolution": [1920, 1080],
  "fps": 24,
  "character_fps": 12,
  "format": "mp4",
  "duration": 4.0,
  "background": {
    "image": "../../../apps/intro/public/scenes/background/<ten_file>.webp",
    "depth": 14,
    "cover": 1.3
  },
  "layers": [
    {
      "name": "izumi",
      "image": "../../../apps/intro/public/izumi-vn/izumi_teacher/O01_explaining.webp",
      "depth": 6.5,
      "x": 0.42,
      "bottom": -0.12,
      "height": 1.0,
      "breathe": 0.01
    }
  ],
  "props": [],
  "camera": {
    "preset": "dolly_in",
    "dof": { "focus_layer": "izumi", "fstop": 2.8 }
  }
}
```
- **Đường dẫn trong `stage_shots/<shot>.json`:** Khi đặt tại `apps/opencut/lessons/<ten>/stage_shots/`, tiền tố `../../../` đã lùi về gốc `apps/opencut/`, nên viết **`../../../apps/intro/public/...`** (KHÔNG lặp `apps/opencut/`). Luôn giữ đúng đuôi file thực tế trong `01_QUY-TAC/assets.md` (`.webp` hay `.png`).
- **Đường dẫn sprite thật (đã xác minh trên đĩa):** Dùng `../../../apps/intro/public/izumi-vn/izumi_teacher/O01_explaining.webp`, `O01_pointing.webp`, `O01_proud.webp` (đối chiếu `assets.md`). **CẤM** dùng đường dẫn cũ không tồn tại như `sprites/izumi/izumi_school/pointing.webp`.
- **Bố cục nhân vật trong `stage_shots/*.json` (kể cả `shot_01` lẫn `shot_02` outro/panel):** Mặc định BẮT BUỘC đặt nhân vật đứng **nửa phải (`x >= 0.42`, `height <= 1.0`)** vì engine mặc định `dockLeft` cho panel chữ (`440–1060px`), đặt nhân vật bên trái sẽ gây `OVERLAP_COLLISION`. **Ngoại lệ duy nhất:** chỉ được đặt nhân vật ở nửa trái (`x < 0`) khi cảnh đi kèm chủ đích dùng layout `right_panel_640px` (`custom_props.dock = "right"`).

## 3. Overlay được phép dùng & Overlay bị cấm (`crates/izumi-gate/src/presets.rs`)
- **14 overlay được phép dùng:**
  - **10 nền tảng:** `dust_particles`, `god_ray`, `grid_notebook`, `impact_flash`, `line_badge`, `luminous_ribbon`, `magical_transition`, `speedlines`, `washi_paper`, `white_flash`.
  - **4 hiệu ứng Phase 5C:** `shutter_flash`, `eye_blink_reveal`, `chromatic_pulse`, `striped_iris_wipe`.
- **2 overlay có trong `presets.rs` nhưng CẤM DÙNG trong bài giảng:**
  - `camera_viewfinder`: sinh chữ `REC ● 60FPS` cỡ `20px < 28px` (`FONT_TOO_SMALL`).
  - `next_stop_hud`: sinh nhãn hardcoded `"next: Next lesson"` cỡ `13–21px` (`FONT_TOO_SMALL` + trừ điểm `technical_polish` và độ nhất quán huy hiệu).
- **CẤM TUYỆT ĐỐI (không hợp lệ trong `presets.rs`):** `cinema_letterbox` và các tên cũ (`bokeh_*`, `sunbeam_diagonal`, `light_leak_warm`, `sparkle_dust`).
- **Phân biệt `tactile` với `overlay` (`STYLE-INVARIANTS.md` §2):** `washi_grain`, `halftone_accent`, `blueprint_grid` là các vân giấy/lưới (`TactileKind`) truyền vào prop `tactile` của `CustomSceneFrame` trong `custom_scenes/*.tsx` — **KHÔNG** ghi vào khóa `overlay` của `storyboard.json` hay `visuals.toml`.

## 4. Audio (BGM & SFX)
- **BGM:** Chỉ chọn file có sẵn trong `assets.md` (`assets/audio/bgm/lyria_*.mp3`). Không viết BGM dạng prompt.
- **SFX:** Viết `sfx_prompts` (tối thiểu `>= 3` cue cho `japanese_lesson_v1`) đặt riêng ở `scenes[].sfx_prompts` và ghi **giống hệt 1-1** trong `asset_contract.sfx_cues` (không nhồi lẫn vào mảng `overlay`). **Ưu tiên tái sử dụng SFX đã có sẵn** trong `apps/opencut/apps/intro/public/sfx/` (hoặc danh sách SFX trong `01_QUY-TAC/assets.md` khi chạy Cloud), như `sfx_01_hook_pop`, `sfx_02_snap_formula`, `sfx_05_quiz_bell`, `sfx_06_outro_chime`: tách rõ 2 nhánh — **(a) tái sử dụng file đã tồn tại trên đĩa trong `public/sfx/`**: được ghi tên file không đuôi (vd `"sfx_01_hook_pop"`) giống hệt ở cả 2 chỗ; **(b) cue mới cần sinh qua `audioldm2`**: BẮT BUỘC ghi chuỗi mô tả đầy đủ kèm thời lượng `"<tên_file>: <mô_tả âm thanh>, <thời_lượng>s"` ở cả `asset_contract.sfx_cues` lẫn `scenes[].sfx_prompts` (cấm ghi mã rút gọn trần vì `audioldm2` sẽ sinh nhiễu 3s). Chỉ đặt tên cue mới khi thật sự cần hiệu ứng mới.

## 5. Nền Động Dùng Chung (`LivingStageBackdrop` / `Stage25DCanvas` — `stage_presets.toml`, PR #171/#172 + Wave 3)
- **Preset hiện có (`apps/opencut/apps/intro/src/stage/stage_presets.toml`):** `sunny_city_park`, `cozy_podcast_studio`, `night_tokyo_lounge` (đều có 3 mốc `morning`/`sunset`/`night`). Lưu ý `izumi gate coder` Advisory `CODER_STAGE_PRESET_UNKNOWN` hiện chỉ chấp nhận `sunny_city_park` — kiểm lại trước khi chọn preset khác.
- **Prop `useBlenderAssets` đã bị gỡ (Wave 3):** không còn export `.blend`/VP9 pass; dùng Three.js `LivingStageBackdrop` / `Stage25DCanvas` (opt-in `LivingStageGlslLayer` `twinkle`/`noiseFlow`, `TwinklePlane` trong `Stage25DCanvas`; mặc định shader tắt, tối đa 1 `<ThreeCanvas>`/cảnh, 0 `useFrame()`).
- **3 mốc thời gian `stage_time_of_day` (`0.0..=1.0`):**
  - `0.15` — buổi sáng (`morning`)
  - `0.65` — hoàng hôn (`sunset`)
  - `0.92` — ban đêm (`night`)
- **Quy tắc sử dụng bắt buộc (`STYLE-INVARIANTS.md` §10):**
  - **CHỈ dùng cho cảnh bối cảnh / hội thoại / dẫn nhập:** `vn`, `dialogue`, Intro, Outro.
  - **CẤM DÙNG trên bảng ngữ pháp / so sánh / biểu đồ:** `grammar`, `compare`, `chart`, `GrammarTeardown`, `VerdictSlamPanel` (sẽ bị cảnh báo `CODER_STAGE_ON_GRAMMAR_BOARD`). Các cảnh này luôn giữ nền sạch hoặc `tactile` phẳng.
