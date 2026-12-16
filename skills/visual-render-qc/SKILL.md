---
name: visual-render-qc
description: "Nghiệm thu thị giác, số học 3 tầng và quy chuẩn ghép cảnh anime (BG/Cel/BOOK, framing safe-area, scene-linear bloom, kiểm thực họa 100%) cho mọi nhân vật 2.5D/stylized và video trong IZUMI_RIG và IZUMI_STUDIO_RUST. Luôn dùng trước khi báo PASS/DONE cho tác vụ rig, compositing hoặc render video."
---

# Visual Render QC & Anime Compositing

**Mục đích:** Ngăn chặn triệt để tình trạng "unit test / exit code xanh nhưng hình ảnh hoặc video đầu ra bị lỗi" thông qua quy chuẩn ghép cảnh anime và cổng kiểm định 3 tầng bắt buộc (Cấu trúc → Số học Pixel/ROI → Giải mã & Soi thực họa 100%).

## 1. Thông tin quản trị (Governance & Agent Contract)

- **Type:** `Pipeline` (tích hợp `Automation` ở Tầng 1–2 qua lệnh `ffprobe`/`ffmpeg`/`cargo test` và `Knowledge` ở Tầng 3).
- **Tái sử dụng (Reusability):** Áp dụng chung cho mọi nhân vật Anime / Stylized / 2.5D (`.p2lrt`, `.moc3`, sprite tách lớp, VRM/3D render) và mọi khung hình bài giảng/talkshow (`16:9` & `9:16`), không khóa cứng nhân vật.
- **Tác động dự kiến lên `IZUMI_STUDIO_RUST` (ước lượng thực nghiệm từ sự cố `izumi_pilot_01..02`):**
  - **Giảm thời gian sản xuất (ước lượng):** ~30–40% ở khâu debug hình ảnh (bắt lỗi miệng đóng/thiếu clip/lệch khung trước khi render full bài).
  - **Giảm lỗi đầu ra (ước lượng):** ~60–75% các lỗi hình ảnh lọt qua unit test (thiếu `oral-cavity`, sai tên clip `STRS`, `underfilled` framing, viền đen alpha).
  - **Tăng chất lượng đầu ra (ước lượng):** ~25–35% độ tự nhiên thị giác (framing bust-up, kiểm thực họa 100%, bloom/shadow chuẩn scene-linear).
  - **Khâu tự động hóa được:** Kiểm định Tầng 1 (kiểm danh mục mesh/clip/expr/pose), Tầng 2 (đo dịch chuyển bounding-box & ROI pixel diff), và bước giải mã/cắt frame tự động bằng `ffprobe`/`ffmpeg` ở Tầng 3.
- **Kiểm tra trùng lặp (Overlap Audit):** Đã **gộp (merge)** bản nháp `compositing-and-staging` (overlap ~70%) vào duy nhất skill này; overlap với `con-do` < 20%; các thông số chiếu sáng/camera Blender chi tiết đặt SSOT tại `builder/references/blender-lighting-and-framing.md` (không nhân bản luật riêng).

### Aoi Agent Contract
- **Input:** Đường dẫn file model (`.p2lrt` / `.moc3` / `layout.json`), hoặc video/chuỗi frame render (`.mp4`, `.png`), kèm audio test (`.wav`) và mục tiêu khung hình (`16:9` hoặc `9:16`).
- **Output:** Báo cáo đúng **4 trạng thái tách bạch** theo chuẩn *anime satsuei*: `Exported` (đã xuất & kiểm container) | `Structure-Checked` (đã kiểm cấu trúc + số đo Numeric Pixel-Delta) | `Real-Image-Inspected` (đã giải mã và soi 100% bằng Vision) | `Approved` (chờ/đã được người dùng duyệt).
- **Required Tools:** `ffmpeg`, `ffprobe`, `cargo test` / `izumi.exe` (cho `.p2lrt`), công cụ xem ảnh (Vision).
- **Cost:** `$0` phí render cục bộ; chỉ tốn token API nếu dùng model Vision trên cloud.
- **Execution Time:** 1–3 phút (Tầng 1–2: < 30 giây; trích frame `ffmpeg` & soi Vision Tầng 3: 1–2 phút).
- **Dependency Risk:** **Thấp (2/10)** — phụ thuộc `ffmpeg`/`ffprobe` và công cụ Vision.
  - *Fallback thiếu `ffmpeg`:* Nếu input là chuỗi PNG trước khi mux thì kiểm trực tiếp PNG; nếu input chỉ có `.mp4` thì **fail-closed** (báo thiếu `ffmpeg`, không đoán nội dung video).
  - *Fallback thiếu Vision:* Dừng ở trạng thái `Structure-Checked`, tuyệt đối không tự gắn `Real-Image-Inspected` hay `Approved`.

## 2. Nguồn tham khảo bắt buộc (`Sources`)

- [MisakiAkatsuki/anime-compositing-skill (MIT)](https://github.com/MisakiAkatsuki/anime-compositing-skill) — `SKILL.md`, `references/compositing.md`, `references/delivery-and-qa.md` (thứ tự `BG / Cel / BOOK`, kiểm thực họa 100%, tách bạch 4 trạng thái).
- [EL4CTEO/blender-skills (MIT)](https://github.com/EL4CTEO/blender-skills) — `skills/blender-compositing/SKILL.md`, `skills/blender-camera-framing/SKILL.md` (scene-linear grading, bloom threshold, safe-area & `min-fill`, kiểm nền sáng/tối).
- [fifteen42/live2d-from-art (No explicit license / All Rights Reserved — CHỈ tham khảo quy trình clean-room, CẤM copy code)](https://github.com/fifteen42/live2d-from-art) — `SKILL.md`, `references/validation.md` (nghiệm thu 3 tầng: tải được ≠ cử động được ≠ đẹp).
- [RevStudio/Rev2D (No explicit license / All Rights Reserved — CHỈ tham khảo tư duy đo số học clean-room, CẤM copy code)](https://github.com/RevStudio/Rev2D) — `README.md` (đo dịch chuyển tọa độ/bounding-box thực tế).

## 3. Khi nào dùng / Khi nào KHÔNG dùng

- **Dùng khi:** Nghiệm thu model `.p2lrt`/`.moc3` mới bake, kiểm tra clip lip-sync/biểu cảm, hoặc ghép nhân vật vào `LivingStageBackdrop` / xuất video từ `IZUMI_STUDIO_RUST`.
- **KHÔNG dùng khi:** Chỉ sửa logic Rust thuần không chạm render/hình ảnh (dùng `con-do` + `local-gate-audit`), hoặc chỉ soạn kịch bản chữ (dùng `director` / `kich-ban`).

## 4. Quy trình Compositing & Nghiệm thu 3 Tầng

### Phần A — Chuẩn Anime Compositing & Framing (trước khi render)
*(Các thông số chi tiết cho Blender lighting/camera xem SSOT tại `builder/references/blender-lighting-and-framing.md`)*
1. **Thứ tự lớp `BG / Cel / BOOK` (`anime-compositing-skill`):** Chốt thứ tự từ dưới lên dựa trên độ che khuất thực tế (`BOOK` tiền cảnh như bàn, `TactileOverlay`, hạt không khí nằm trước `Cel`); bóng đổ (`neck_shadow`, `bangsShadow`) chốt rõ màu, độ mờ và đồng bộ khoảng frame với thân chính.
2. **Framing & Safe Area (`blender-camera-framing`):** Cảnh thoại/nghiệm thu mặt bắt buộc dùng góc **bust-up (bán thân)** (mặt chiếm ~25–35% chiều cao, headroom 8–12%). Cấm dùng góc full-body `512×512` để chấm mặt/miệng.
3. **Scene-Linear Bloom & Premultiplied Alpha (`blender-compositing`):** Chỉnh exposure/saturation/bloom trên `scene-linear` (đặt `threshold` cao hơn diffuse thường); dùng **Premultiplied Alpha** (`ONE, ONE_MINUS_SRC_ALPHA`) và kiểm viền tóc/ngón tay trên **cả nền sáng lẫn nền tối**.

### Phần B — Nghiệm thu 3 Tầng (kèm lệnh thực thi)

1. **Tầng 1 — Cấu trúc & Giải phẫu (`Structure-Checked` phần 1):**
   - Kiểm đủ lớp giải phẫu cho cử động mục tiêu: miệng nói phải có **`oral-cavity` + `teeth` + `tongue`**; biểu cảm cười (`E02`) phải có **`ParamMouth*`** (không chỉ `eyes-only`).
   - *(Chỉ áp dụng cho `.p2lrt`)* Kiểm tên `STRS` khớp 15/15 `CoreClip::ALL`, mã `E01..E10`, `PHYS > 0`, `TEXR` đúng profile (`<= 2048px` cho Studio offline, `<= 1024px` cho Live `IZUMI_TALK_RUST`), và trạng thái chunk `POSE`.
2. **Tầng 2 — Đo số học Pixel/ROI (`Structure-Checked` phần 2):**
   - Chạy test đo tọa độ/ROI của repo (trên Windows nhớ bỏ `CARGO_TARGET_DIR` trong phiên nếu bị trỏ chéo):
     ```powershell
     Remove-Item Env:CARGO_TARGET_DIR -ErrorAction SilentlyContinue
     cargo test --locked --all-targets
     ```
   - Yêu cầu đo trên pipeline thật (`apply_lipsync` → `update(dt)` → `render()`, luôn gọi `update(dt)` sau override): kéo `ParamMouthOpenY: 0 -> 1` phải mở `ArtMeshMouth` bbox height từ ~2 px lên `>= 8 px`, và vùng ROI miệng có `changed_pixels > 0`.
3. **Tầng 3 — Giải mã Video & Soi Thực Họa 100% (`Real-Image-Inspected`):**
   - **Cấm** chấm đạt chỉ từ exit code `0`. Giải mã container và trích các frame đại diện (đầu, cuối, mốc giây đọc nguyên âm hoặc mỗi `0.5s`):
     ```powershell
     ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of default=noprint_wrappers=1 "<video.mp4>"
     if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
     ffmpeg -y -v error -i "<video.mp4>" -vf "fps=2" "<out_dir>\frame_%04d.png"
     if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
     ```
   - Dùng Vision soi **miệng, mắt, viền tóc ở tỉ lệ gốc 100%** trên các frame đang phát âm và chuyển trạng thái; đối chiếu với ảnh gốc / bản trước đó.

## 5. Ví dụ Input & Output

- **Ví dụ Input:** `Kiểm định clip D:\AI\izumi-rig-work\_deliver_izumi\izumi_pilot_03.mp4 (model Izumi.p2lrt, audio test_12s.wav, góc bust-up 720x736).`
- **Ví dụ Output (đúng 4 trạng thái chuẩn):**
  - `Exported`: `405 frames, 30fps, 720x736, audio AAC 13.5s (ffprobe exit 0)`.
  - `Structure-Checked`: `15/15 CoreClip, oral-cavity/teeth/tongue=OK, E02 ParamMouth=OK, TEXR=2048 (Studio); Numeric-Gate: ParamMouthOpenY 0->1 bbox h 2.4px -> 13.0px, ROI miệng đổi 1977/14700 px`.
  - `Real-Image-Inspected`: `Frame 0005 (2.5s - あ), Frame 0013 (6.5s - え) soi 100%: thấy rõ lỗ miệng tối + răng trên, không viền đen trên nền sáng, headroom 10%`.
  - `Approved`: `PENDING (Chờ thầy Quang duyệt trực quan trước khi chép đè rigged/)`.
