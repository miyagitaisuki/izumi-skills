---
name: rigger
description: "Quy trinh Chimera auto-rig 2.5D va dien xuat AI Rust-First cho nhan vat Anime / Stylized / VTuber nguoi lon (tai su dung cho nhieu nhan vat nhu Izumi, Hana, Fumi hoac nhan vat moi) tu anh LoRA (See-Through anime decomposition + Nano Banana 3 Layer Peel/Hard Mask hoac ComfyUI cuc bo) thanh model .p2lrt (MIT p2l-runtime) dung chung cho IZUMI_TALK_RUST (Tauri/WebGL/rodio lip-sync) va IZUMI_STUDIO_RUST (Rust p2l_render tat dinh cho Remotion), kem bo test hoi quy RT-01..RT-09 va truong hop bien EC-01..EC-13. Su dung khi nguoi dung yeu cau rig 2.5D, tach lop See-Through hoac Nano Banana 3, tao Layout Manifest psd2live-layout, ket noi PSD2Live MCP, cau hinh bieu cam E01-E10 va Hand Swap Variants (p2l_pose_show), nhung p2l-runtime/WASM vao Izumi Talk, hoac xuat frame 2.5D tu izumi build."
---
# Rigger - Izumi Rig 2.5D (Chimera Rust-First Pipeline - v1.5)

Quy trình dựng, tự động rig 2.5D và điều khiển diễn xuất AI không cần người đóng mẫu cho **nhân vật Anime / Stylized / VTuber phiên bản người lớn** (tái sử dụng cho mọi nhân vật theo canonical template, ví dụ Izumi, Hana, Fumi, Nagi hoặc nhân vật mới) từ một nguồn chân lý duy nhất (**Layout Manifest** `psd2live-layout` v1 + bộ PNG tách lớp + `expressions_e01_e10.json`) ra file **`.p2lrt` v2**, chạy sạch bản quyền **MIT** trên **`p2l-runtime` (ABI 1.4)** cho cả **`IZUMI_TALK_RUST`** và **`IZUMI_STUDIO_RUST`**.

## 0. Thông tin quản trị (Governance & Agent Contract)

- **Mục đích:** Chuẩn hóa pipeline tách lớp, đóng gói SSOT `psd2live-layout`, auto-rig qua `PSD2Live` CLI/MCP và biên dịch model `.p2lrt` v2.0 thuần Rust/MIT phục vụ cả render bài giảng (`IZUMI_STUDIO_RUST`) và hội thoại trực tiếp (`IZUMI_TALK_RUST`).
- **Type:** `Pipeline` (tách lớp offline → `izumi-peel-pack` Rust → `PSD2Live` MCP/CLI → `.p2lrt` v2.0 → kiểm định `RT-01..RT-09`).
- **Tái sử dụng (Reusability):** Áp dụng cho mọi nhân vật Anime / Stylized / VTuber 2.5D theo canonical template (không khóa cứng theo 1 nhân vật).
- **Tác động lên `IZUMI_STUDIO_RUST`:**
  - *Giảm thời gian sản xuất:* `~50–60% (ước lượng)` thời gian dựng, chỉnh đường cong motion và vá lỗi rig nhờ cẩm nang thực chiến `references/psd2live-mcp-and-moc3.md`.
  - *Giảm lỗi:* `~70% (ước lượng)` lỗi "rig load OK nhưng video đơ/không há miệng" nhờ kiểm tra `oral-cavity`, `STRS` và đối chiếu 3 tầng với `visual-render-qc`.
  - *Tăng chất lượng đầu ra:* `~35–50% (ước lượng)` độ chân thực diễn xuất 2.5D (motion Cubic Bezier mượt, khoang miệng/răng/lưỡi rõ nét, biểu cảm `E01..E10` đồng bộ lip-sync).
  - *Tự động hóa pipeline:* Tự động hóa tách lớp giải phẫu offline (`see-through`), chuẩn hóa Straight RGBA/sRGB & sinh `layout.json` (`izumi-peel-pack` Rust), bake `.p2lrt` v2.0 qua `PSD2Live` CLI/MCP và chạy kiểm định hồi quy `RT-01..RT-09`.
- **Overlap Audit:** Overlap < 15% với `izumi-layered-sprite` (chibi 1024px tĩnh) và `visual-render-qc` (nghiệm thu đầu ra).
- **Agent Contract:**
  - `Input`: Ảnh nhân vật chính diện (PNG/PSD) hoặc bộ layer tách sẵn + profile đích (`studio_2048` hoặc `live_1024`) + âm thanh mẫu `.wav` (nếu test lip-sync).
  - `Output`: Thư mục SSOT (`layout.json`, `parts/*.png`, `expressions_e01_e10.json`) + file `.p2lrt` v2.0 (zstd, `losses: []`, `PHYS > 0`) + báo cáo `RT-01..RT-09`.
  - `Required Tools`: `izumi-peel-pack` (Rust), `shitagaki-lab/see-through` (offline), ComfyUI cục bộ (`:8188`) hoặc `gemini-nano-banana-3` (khi cần), `PSD2Live >= v3.9.1` (CLI/MCP), `cargo test`, `lookup_skills` (`visual-render-qc`).
  - `Cost`: `$0` nếu chạy tuyến offline (`see-through` + ComfyUI cục bộ); nếu gọi bổ sung `gemini-nano-banana-3` cần nạp tối thiểu `$5` Prepay trên Cloud Billing để mở khóa Paid API Key, sau đó tốn khoảng `$0.5–$1.0`/nhân vật (nằm trong gói `$10/tháng` Google AI Pro credit).
  - `Execution Time`: 5–15 phút/nhân vật (tách lớp offline + bake + verify).
  - `Dependency Risk`: **Trung bình–Cao (6/10)** — phụ thuộc:
    - `PSD2Live >= v3.9.1` (GPL-3.0 authoring): **không có fallback tự động để xuất trực tiếp `.p2lrt` ABI 1.4**; dự phòng là ghim bộ cài cục bộ đã lưu trữ hoặc chuyển sang xuất `.moc3`/rig thủ công.
    - `tools/mcp_proxy.py`: đi kèm PSD2Live; dự phòng gọi trực tiếp Streamable HTTP `/mcp`.
    - `see-through` (Apache-2.0), `ComfyUI :8188` cục bộ và tùy chọn `gemini-nano-banana-3` (API trả phí): dự phòng bằng `zeikar/iki` (MIT) hoặc vẽ/inpaint cục bộ ComfyUI.
    - Runtime `p2l-runtime` thuần Rust (MIT) độc lập hoàn toàn với các công cụ authoring.
- **Nguồn tham khảo (`Sources`):**
  - [tsunehimatoi/psd2live](https://github.com/tsunehimatoi/psd2live) — `p2l-runtime` (MIT) & `PSD2Live Editor` (GPL-3.0 authoring).
  - [shitagaki-lab/see-through (Apache-2.0)](https://github.com/shitagaki-lab/see-through) — tách lớp giải phẫu anime offline.
  - [fifteen42/live2d-from-art](https://github.com/fifteen42/live2d-from-art) — No explicit license / All Rights Reserved (**CHỈ tham khảo quy trình/ý tưởng clean-room, CẤM copy code**: `SKILL.md`, `references/direct-moc3.md`, `references/validation.md` — quy tắc miệng giữ môi trên ổn định, mở môi dưới + khoang miệng, kiểm keyform delta & 3 tầng nghiệm thu).
  - [RevStudio/Rev2D](https://github.com/RevStudio/Rev2D) — No explicit license / All Rights Reserved (**CHỈ tham khảo tư duy đo dịch chuyển tọa độ/bounding-box số học clean-room, CẤM copy code**).
  - [zeikar/iki (MIT)](https://github.com/zeikar/iki) — tham khảo drawn variants & kiến trúc rig mở MIT.
  - [Lputaa/kuroha](https://github.com/Lputaa/kuroha) — **CHỈ tham khảo nguyên lý toán học clean-room** (split-lip 6–8 lớp, `1 - exp(-k*dt)`, coarticulation `<55ms/<95ms`); **CẤM copy code/shader/prompt do license AGPL-3.0**.
- **Khi nào dùng:** Khi cần tách lớp ảnh nhân vật người lớn (`see-through` / `ComfyUI` / `Nano Banana 3`), đóng gói SSOT `psd2live-layout`, auto-rig/bake `.p2lrt` v2.0 qua `PSD2Live` CLI/MCP, cấu hình biểu cảm `E01-E10` & Hand Swap Variants, hoặc tích hợp/kiểm thử `p2l-runtime` trong `IZUMI_STUDIO_RUST` / `IZUMI_TALK_RUST`.
- **Khi nào KHÔNG dùng:** Không dùng cho sprite chibi `1024x1024` (dùng `izumi-layered-sprite`), không dùng để dựng sân khấu Blender (dùng `builder`), không dùng để soạn kịch bản (dùng `director`).
- **Ví dụ Input:**
  - Yêu cầu: `Tách lớp offline và đóng gói .p2lrt v2.0 (profile studio_2048) cho <target_character> từ char_front.png, giữ đủ 15 motion Bezier + biểu cảm E01..E10.`
- **Ví dụ Output:**
  - Thư mục SSOT `assets/<target_character>/` (`layout.json`, `parts/*.png`, `expressions_e01_e10.json`) + `<target_character>.p2lrt` (`losses: []`, `PHYS > 0`, `TEXR <= 2048` cho Studio hoặc `<= 1024` cho Live, 15/15 `CoreClip::ALL`) + báo cáo `RT-01..RT-09` xanh và sẵn sàng chuyển sang `visual-render-qc`.

## 1. Phạm vi, Bản quyền, Ranh giới Rust-First & Ngân sách

- **Phạm vi nhân vật:** Chỉ áp dụng cho phiên bản **người lớn** (tỉ lệ anime/stylized chuẩn, chính diện bán thân/nửa thân, dùng chung canonical silhouette template `2048x2048` cố định đường mắt, vai, khuỷu tay để tái sử dụng Animation Templates giữa nhiều nhân vật `<base_character>` → `<target_character>`, ví dụ Izumi, Hana, Fumi hoặc nhân vật mới). Sprite chibi `1024x1024` dùng skill `izumi-layered-sprite`.
- **Tách bạch bản quyền:** PSD2Live Editor (`>= v3.9.1`) dùng giấy phép **GPL-3.0** (chỉ chạy ngoại tuyến làm công cụ authoring trên Windows 11); `shitagaki-lab/see-through` dùng giấy phép **Apache-2.0** (offline authoring); toàn bộ **`p2l-runtime`** (`runtime/`, `p2l.js`, `p2l_runtime.wasm`, C ABI, Rust crate) dùng giấy phép **MIT** nên được phép nhúng trực tiếp vào binary đóng của `IZUMI_TALK_RUST` và `IZUMI_STUDIO_RUST`.
- **Ranh giới Pure-Rust vs Công cụ Authoring:**
  - **Runtime (`IZUMI_STUDIO_RUST`, `IZUMI_TALK_RUST`):** 100% Rust/WASM, tuyệt đối không gọi Python hay API ảnh.
  - **Offline Authoring:** Chỉ cho phép phụ thuộc ngoài `shitagaki-lab/see-through` (bước tách lớp offline) và `tools/mcp_proxy.py` (cầu nối MCP đi kèm PSD2Live). Toàn bộ pipeline đóng gói & kiểm toán mới (như CLI `izumi-peel-pack` gọi API, chuẩn hóa Straight RGBA/sRGB, kiểm toán alpha, lọc `alpha < 16`, crop bounding box và sinh `layout.json` ở Bước 2-3) phải viết hoàn toàn bằng **Rust** (không gọi script Python nội bộ hay `pytest`).
- **Single Source of Truth (SSOT):** Thư mục nguồn gồm `layout.json` + `parts/*.png` + `expressions_e01_e10.json` là SSOT. File `.p2lrt` v2 chỉ là build artifact tái tạo được.
- **Ngân sách API tách lớp 1 lần (Google AI Pro $10/tháng):**
  - `gemini-nano-banana-3` **không có Free Tier**. Trước khi gọi API lần đầu, bắt buộc hoàn tất **Pre-flight Billing Checklist**: (1) đăng nhập Google AI Studio đúng tài khoản `@gmail.com` đang có Google AI Pro, (2) bấm nhận `$10/tháng` Gemini API credits, (3) liên kết Cloud Billing và nạp Prepay tối thiểu (thường `$5`, một số tài khoản mới có thể yêu cầu ngưỡng cao hơn) để mở khóa Paid API Key, (4) kiểm tra thử bằng `curl`.
  - Iterative Layer Peel (`previous_interaction_id`) chạy **Standard Tier** trên Interactions API (ước lượng `$0.5–$1.0`/nhân vật ở mức 2K, tương đương `$1.5–$3.0` cho 3 nhân vật, nằm gọn trong `$10/tháng` credit). Không dùng Batch API cho chuỗi peel nối tiếp vì Batch API hiện chỉ hỗ trợ `generateContent` đơn lượt độc lập.
- **Ngân sách RAM, VRAM & 2 Profile Atlas (Windows 11):**
  - Offline authoring: luôn dừng stack AivisSpeech/LLM trước bằng PowerShell 5.1-safe: `powershell -NoProfile -ExecutionPolicy Bypass -File ".\stop-izumi-talk-stack.ps1" -IncludeAivis`.
  - **2 Profile Texture Atlas (`TEXR`):**
    - **Studio offline (`IZUMI_STUDIO_RUST`):** `TEXR <= 2048px` (ưu tiên độ nét cho render video 1080p/4K).
    - **Live (`IZUMI_TALK_RUST` / WebView2):** `TEXR <= 1024px`, chỉ nạp tối đa **1 file `.p2lrt` active** tại một thời điểm (unload trước khi đổi nhân vật), không chạy kèm tiến trình Python/CUDA AI mặt hoặc tay song song; phải đo thực tế Working Set của WebView2 (`< 50 MB` theo `RT-08`) trước khi merge.

## 2. Quy trình 4 bước từ ảnh LoRA / Layer PNG sang `.p2lrt`

### Bước 1: Tách lớp & Hand Swap Variants (`PSD_LAYER_SPEC.md`)

1. **Tuyến chuyên biệt Anime (Khuyến nghị ghép đôi - `See-Through` + `Nano Banana 3`):**
   - **Tách bộ lớp cơ thể anime bằng `shitagaki-lab/see-through` (Apache-2.0, 0 phí):** Chạy chế độ *Low-VRAM* trên RTX 5060 Ti 16 GB (hoặc Hugging Face Demo) để tách 1 ảnh bán thân anime thành các lớp bộ phận ngữ nghĩa có inpaint sẵn.
   - **Bổ sung bằng Nano Banana 3 (`gemini-nano-banana-3`) Offline 1 lần:** Dùng **Binary Hard Mask** để sinh 3-5 biến thể bàn tay giảng dạy (`hand_rest`, `hand_open`, `hand_point`, `hand_count`, `hand_chin`) và dùng **Iterative Layer Peel** nếu cần bóc thêm phụ kiện/áo khoác phức tạp.
2. **Hoặc chạy toàn bộ bằng Nano Banana 3 (`gemini-nano-banana-3`) qua `izumi-peel-pack`:**
   - **Endpoint & Header (AI Studio / Gemini Developer API):** Gọi `POST https://generativelanguage.googleapis.com/v1beta/interactions` kèm `x-goog-api-key`, `Api-Revision: 2026-05-20`, và **HTTP timeout `>= 300s`** (không gắn `locations/global` vào URL này; `location="global"` chỉ dành cho Vertex AI). Không dùng model cũ `gemini-2.5-flash-image`.
   - **Iterative Layer Peel (2-3 lượt nối tiếp qua `previous_interaction_id`):** Mỗi lượt trả về 3-6 PNG RGBA full-canvas khóa tọa độ pixel gốc kèm tự động inpaint vùng bị che. Không đặt `background: "transparent"` khi peel (giữ `"auto"` và `mime_type: "image/png"`), không viết `"checkerboard"` hay `"white background"` trong prompt, và luôn gửi lại `generation_config`/`system_instruction` ở mỗi lượt sau. Lưu đĩa ngay sau từng lượt (`peel_pass_1/`, `peel_pass_2/`).
   - **Hand Swap Variants bằng Binary Hard Mask:** Truyền `annotations` với đúng 1 `base_image` **bắt buộc đục (opaque `2048x2048`, tuyệt đối không truyền PNG đã tách nền)** + 1 `mask` PNG lossless khớp kích thước pixel sau EXIF (`> 127` vùng sửa, `<= 127` vùng giữ, tối thiểu 1 pixel trắng), kèm ảnh `hand_rest` làm reference phụ và mã HEX màu da/tay áo để chống trôi màu. Sau khi sinh, copy pixel vùng ngoài mask tại khớp nối vai/khuỷu từ `base_image` gốc để triệt tiêu sai lệch `±3 RGB`.
   - **Ràng buộc payload cấm (HTTP 400):** Tuyệt đối không gửi `temperature`, `topP`, `topK`, `seed`, `logprobs`, `responseLogprobs`, `max_output_tokens`, hoặc `thinking_level: "low"` (chỉ hỗ trợ `"minimal"`, `"medium"`, `"high"`). Luôn kiểm tra/chỉnh tay các vi chi tiết chồng khít (`irides` tròn đầy, `eyewhite` rộng, `mouth` cavity) trước khi nạp PSD2Live.
3. **Dự phòng (Vẽ tay / ComfyUI):** Tách lớp bằng ComfyUI inpaint cục bộ trên RTX 5060 Ti, Iki MCP (`view_illustration_grid` + `cut_layers_from_illustration`), hoặc PNG vẽ sẵn.

**Bộ lớp bắt buộc:** `BACK_HAIR`, `FRONT_HAIR`, `SIDE_HAIR`, `FACE`, `EARS`, `NOSE`, `FACE_DETAIL`, `EYEWHITE`, `IRIDES`, `EYELASH`, `EYEBROW`, `MOUTH_OPEN` (`TOOTH_T`, `TOOTH_B`, `TONGUE`), `MOUTH_CLOSE`, `NECK`, `TOPWEAR`, `HANDWEAR` trái/phải (cẳng tay gập tối đa `90` độ + Pose Group 3-5 biến thể bàn tay điều khiển bằng `p2l_pose_show`).

### Bước 2: Chuẩn hóa Straight RGBA / sRGB & Cổng Rust Alpha Gate

- **Chuẩn hóa đầu vào (`izumi-peel-pack` Rust):** Chuyển toàn bộ PNG về **8-bit straight (unpremultiplied) RGBA + không gian màu sRGB** (strip/convert chunk `iCCP` Display P3 về sRGB) trước khi lọc alpha.
- **Lớp lớn (`face`, `neck`, `topwear`, `front_hair`, `back_hair`):** Chạy bộ lọc Rust alpha gate (`stray_islands == 0`, `white_fringe_ratio <= 0.008`, `low_alpha_ratio <= 0.015`, khử viền trắng không khử xanh).
- **Lớp nhỏ (`eyewhite`, `irides`, `eyelash`, `eyebrow`, `mouth`, `hand_*`):** Chỉ dùng flood-fill + decontaminate rìa (`trim_halo_px=1`) trong Rust để bảo toàn `alpha == 255` vùng lõi mắt/răng.

### Bước 3: Đóng gói Layout Manifest (`psd2live-layout` v1) bằng `izumi-peel-pack` (Rust)

- **Ngưỡng crop chống nhiễu Alpha:** Nano Banana 3 thường sót nhiễu `alpha = 1..5` ở vùng nền. Tool Rust phải xóa toàn bộ pixel **`alpha < 16` về `0`** trước khi tính bounding box (`alpha >= 16`) để sinh `rect.{left, top, width, height}`.
- **Đặc tả `layout.json` (`LAYOUT_MANIFEST.md`):**
  - Mảng `layers[]` phải xếp đúng **painter's order (từ sau ra trước)**: `BACK_HAIR` đứng trước `FACE`, `IRIDES_L` đứng trước `EYELASH`, `FRONT_HAIR` đứng sau cùng.
  - Các trường hợp lệ trong `layers[]`: `id`, `name`, `group` (khớp `groups[].path`), `image: {path, width, height}`, `rect: {left, top, width, height}`, `tags` (mảng nhãn ngữ nghĩa như `["eye", "iris", "left"]`), `variant`, `visible`, `opacity`, `reference`. Cấm dùng các trường sai chuẩn như `x/y/w/h`, `groups[].id`, `groups[].parent`.
  - Tên file trong `parts/` dùng ASCII không dấu, `image.path` dùng dấu `/` tương đối, `image.width`/`height` khớp pixel PNG thật.

```json
{
  "format": "psd2live-layout",
  "version": 1,
  "name": "izumi_adult",
  "canvas": { "width": 2048, "height": 2048 },
  "groups": [
    { "path": "head", "visible": true, "opacity": 1.0 },
    { "path": "head/eyes", "visible": true, "opacity": 1.0 },
    { "path": "hand_system", "visible": true, "opacity": 1.0 }
  ],
  "layers": [
    {
      "id": "back_hair",
      "name": "BACK_HAIR",
      "group": "head",
      "image": { "path": "parts/back_hair.png", "width": 1200, "height": 1500 },
      "rect": { "left": 424.0, "top": 120.0, "width": 1200.0, "height": 1500.0 },
      "tags": ["hair", "back"]
    },
    {
      "id": "layer_irides_l",
      "name": "IRIDES_L",
      "group": "head/eyes",
      "image": { "path": "parts/eye_irides_l.png", "width": 128, "height": 128 },
      "rect": { "left": 880.0, "top": 740.0, "width": 128.0, "height": 128.0 },
      "tags": ["eye", "iris", "left"]
    }
  ]
}
```

### Bước 4: Auto-Rig, Biểu cảm `E01-E10` & Action Clips qua `PSD2Live >= v3.9.1` MCP

1. Cài và mở **PSD2Live Editor `>= v3.9.1`** (offline - bắt buộc từ v3.9.1 trở lên để có bản vá `#100` sửa `ParamArm*` khi bật modifier stack), bật **Settings -> MCP** (Streamable HTTP `POST http://127.0.0.1:<port>/mcp`, bắt buộc kèm header `Authorization: Bearer <token>` và `Accept: application/json, text/event-stream`, gọi `initialize` lấy `Mcp-Session-Id` rồi gửi `notifications/initialized`, hoặc qua `tools/mcp_proxy.py`; chi tiết xem `references/psd2live-mcp-and-moc3.md`). Gọi `workspace_overview` -> `workspace_list_operations` -> `workspace_get_operation` để xác minh danh sách operation trên phiên bản PSD2Live đang cài.
2. Luôn chạy `workspace_preview_edits` kiểm tra `diagnostics.violations` (chặn `geometry_unsafe`) trước `workspace_apply_edits`.
3. Định nghĩa đủ **10 biểu cảm `E01-E10`** (`E01` neutral .. `E10` wink), xuất `expressions_e01_e10.json`, dựng bộ clip lõi trên `<base_character>` rồi áp Animation Templates sang các `<target_character>` khác trong dự án -> biên dịch `.p2lrt` v2.
4. **Kinh nghiệm thực chiến & Nghiệm thu bắt buộc:** Đọc `references/psd2live-mcp-and-moc3.md` (công thức Bezier `motion_put`, giải phẫu 15 chunk `.p2lrt`, bẫy `oral-cavity`/tên clip `STRS`), sau đó **BẮT BUỘC gọi `lookup_skills` cho `visual-render-qc`** và chạy đủ 3 tầng kiểm tra trước khi kết luận `PASS`.

## 3. Diễn xuất AI Rust-First & Tích hợp (`izumi-avatar-core`)

- **Chống ghi đè `BREATH`:** Thứ tự cập nhật chuẩn trong `p2l-runtime` (`p2l_backend.rs`): `CLIPS -> EXPRESSIONS -> overrides -> BEHAVIORS -> PHYSICS -> evaluate -> POSES`. Bắt buộc tắt bit `P2L_BREATH` qua `p2l_behaviors` (`flags & !P2L_BREATH`) và bật bit `P2L_LIP_SYNC` (`8u`), phát `idle_breath` ở Layer 0 để `body_sigh` ở Layer 1 ghi đè sạch.
- **4 lớp chuyển động:** Layer 0 (`idle_breath` + procedural `EyeBlink`/`look_at`), Layer 1 (`body_bounce`, `body_sigh`, `body_turn_board_L`), Layer 2 (cánh tay `<= 90` độ + `p2l_pose_show`), Layer 3 (`head_nod`, `head_tilt_curious`, `head_tilt_listen`).
- **`PerformanceDirector` (Rust):** Ưu tiên thẻ tường minh (`[E01]-[E10]`, `[G:*]`, `[LOOK:*]`), fallback 3 luật (mốc `visuals.toml`, dấu `?`/`!`, khoảng lặng PCM `> 0.4s`), anticipation `150-250 ms`, cooldown tay `>= 2.5s`, `seeded PRNG`.
- **Lip-sync thuần Rust trên WAV/PCM:** Tuyệt đối không đọc `consonant_length`/`vowel_length`/`pau` của AivisSpeech (luôn trả `0.0`). Tính RMS cửa sổ động `(sample_rate * channels) / 30` cho `ParamMouthOpenY`, tỉ lệ năng lượng tần số cao/thấp cho `ParamMouthForm`, ngưỡng im lặng `< -45 dBFS` kéo dài `> 0.4s`.
- **`IZUMI_TALK_RUST`:** `p2l.js` + `p2l_runtime.wasm` trong `ui/` (tối đa 1 `.p2lrt`, atlas `<= 1024px`). `rodio Source::next()` ghi RMS lock-free vào `AtomicU32`/`rtrb` (không `Mutex`, không `app.emit()`), task 30Hz bù `40-60 ms` qua `tauri::ipc::Channel`. Barge-In (`12 us`): fade-out `3-5 ms`, `AtomicU32 = 0.0`, `head_tilt_listen`. EOF gửi `0.0`.
- **`IZUMI_STUDIO_RUST`:** Crate `p2l-runtime` biên dịch tĩnh vào `izumi build`, bước tuần tự `p2l_update(1.0 / fps)` -> `p2l_render` RGBA8 cho Remotion.

## 4. Bộ Test Hồi Quy (`RT-01..RT-09`) & Trường Hợp Biên (`EC-01..EC-13`)

### 4.1. Bộ Test Hồi Quy bắt buộc

- **RT-01 (`cargo test` - Nano Banana 3 Payload & Mask Guard):** Khẳng định request tới `generativelanguage.googleapis.com/v1beta/interactions` có `Api-Revision: 2026-05-20`, `timeout >= 300`, không chứa khóa cấm (`temperature`, `topP`, `topK`, `seed`, `logprobs`, `responseLogprobs`, `max_output_tokens`, `thinking_level: "low"`), `background` không phải `"transparent"` khi peel; với Hard Mask phải khẳng định `base_image` opaque và `mask` PNG lossless khớp pixel.
- **RT-02 (`cargo test` - Straight RGBA / sRGB & Rust Alpha Gate):** Mọi PNG đều 8-bit straight RGBA sRGB; không còn pixel nhiễu `1 <= alpha < 16` ở rìa ngoài bbox; lớp lớn đạt ngưỡng (`stray_islands == 0`, `white_fringe_ratio <= 0.008`, `low_alpha_ratio <= 0.015`); lớp nhỏ bảo toàn `alpha == 255` vùng lõi mắt/răng.
- **RT-03 (`cargo test` - Layout Manifest Schema & Painter's Order):** Validate `layout.json` chuẩn `psd2live-layout` v1: mọi `layer.group` (nếu có) tồn tại trong `groups[].path`, không có khóa cấm (`x/y/w/h`, `groups[].id`, `groups[].parent`), `image.width`/`height` khớp PNG thật, mọi `image.path` là ASCII tồn tại và dùng `/`, `layers[]` đúng thứ tự sau-ra-trước (`BACK_HAIR` trước `FACE`, `FRONT_HAIR` sau).
- **RT-04 (`cargo test` - `BREATH` vs `body_sigh`):** `P2L_BREATH` tắt và `P2L_LIP_SYNC` bật; kích hoạt `body_sigh` (Layer 1) đè lên `idle_breath` (Layer 0) cho `max(|param_breath(t) - sigh_curve(t)|) < 1e-4`.
- **RT-05 (`cargo test` - Hand Swap, Góc cánh tay & Color Drift):** Khi gọi `p2l_pose_show(group, i)`, `opacity[i] == 1.0` và mọi `j != i` có `opacity[j] == 0.0`; mọi keyframe khớp khuỷu `abs(angle_deg) <= 90.0`; sai lệch màu cổ tay giữa `hand_*` với cánh tay gốc đạt `Delta E < 3.0`.
- **RT-06 (`cargo test` - Rust PCM Lip-Sync & Barge-In):** WAV tiếng Nhật có khoảng lặng `> 0.4s` cho `ParamMouthOpenY > 0` lúc nói và `0.0` lúc im/EOF; sau Barge-In trong `<= 1` tick 30Hz giá trị `ParamMouthOpenY == 0.0`, phát `head_tilt_listen`, `underrun_count == 0`.
- **RT-07 (`cargo test` - Remotion Determinism):** Chạy `izumi build` 2 lần liên tiếp cùng `seed` cho `sha256(run1) == sha256(run2)` trên toàn chuỗi frame RGBA8.
- **RT-08 (`Manual Win11 / PowerShell` - RAM Budget):** Lặp 10 chu kỳ đổi nhân vật `<char_A> -> <char_B> -> <char_C>` trong WebView2 (profile Live `TEXR <= 1024px`, unload trước khi load), độ tăng Working Set giữa chu kỳ 2 và chu kỳ 10 `< 50 MB`.
- **RT-09 (`cargo test` - Expression Contract `E01-E10`):** Validate `expressions_e01_e10.json` đủ 10 mã `E01..E10` và nạp `.p2lrt` kích hoạt từng biểu cảm thành công mà không rơi fallback `E01`.

### 4.2. Ma trận Trường Hợp Biên (`EC-01..EC-13`)

- **EC-01:** Lớp peel dính mảng hoặc lỗi alpha -> Fail-closed tại Rust Alpha Gate, chạy lại 1 lượt hard mask khoanh riêng hoặc cắt tay.
- **EC-02:** Lỗi mạng / `429` / `5xx` hoặc hết hạn TTL của `previous_interaction_id` -> Lưu đĩa từng lượt (`peel_pass_1/`), khởi tạo phiên mới từ PNG đã lưu nếu `previous_interaction_id` trả 404/400.
- **EC-03:** PNG trả về lệch `2048x2048` -> Chuẩn hóa đồng bộ kích thước trước khi tính `rect`.
- **EC-04:** Đường dẫn Windows có dấu cách / tiếng Việt / `\` -> Bắt buộc tên file ASCII và `/` trong `layout.json`.
- **EC-05:** Barge-In cắt ngang lúc anticipation hoặc đang giữ tay -> Hủy hàng đợi gesture, về `hand_rest`, fade-out `3-5 ms`, `AtomicU32 = 0.0`, chuyển `head_tilt_listen`.
- **EC-06:** Câu thoại `< 150 ms` hoặc `?` liên tiếp -> Bỏ anticipation và giữ cứng cooldown tay `2.5s`.
- **EC-07:** WAV khác sample rate / số kênh -> Dùng cửa sổ động `(sample_rate * channels) / 30`.
- **EC-08:** Thẻ biểu cảm lạ (`[E11]`) -> Fail-safe rơi về `E01` kèm log cảnh báo, không panic.
- **EC-09:** Trôi màu da/nét vẽ giữa các `hand_*` do không có `seed` -> Truyền `hand_rest` làm reference phụ + khóa HEX màu + copy pixel `base_image` tại khớp nối.
- **EC-10:** `rtrb` ringbuffer đầy trong `IZUMI_TALK_RUST` -> Drop-oldest / ghi đè non-blocking, tuyệt đối không block luồng audio `rodio`.
- **EC-11:** WebView2 `webglcontextlost` / ngủ dậy trên Windows 11 -> Tạm dừng render loop, tự nạp lại `.p2lrt` hiện hành khi `webglcontextrestored`.
- **EC-12:** File `.p2lrt` thiếu clip hoặc thiếu 1 pose -> Kiểm tra danh mục ngay khi load, thiếu thì log lỗi và fail-safe no-op / `hand_rest`, không panic.
- **EC-13:** Chưa claim credit `$10/tháng` / chưa nạp Prepay tối thiểu trên AI Studio hoặc gọi timeout mặc định -> Kiểm tra Pre-flight Billing Checklist trước khi chạy và ghim `timeout >= 300s`, tránh retry tạo lặp chi phí khi server đang xử lý.
