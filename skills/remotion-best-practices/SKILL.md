---
name: remotion-best-practices
description: "Quy chuẩn viết Remotion React/TSX tinh gọn riêng cho dự án IZUMI_STUDIO_RUST (custom_scenes/*.tsx và component trong apps/intro): timing, spring/interpolate, bố cục 16:9 & 9:16, ảnh/video nền, sequencing và đo chữ chống tràn. Đã loại bỏ toàn bộ phần thừa (Maps, SaaS, Studio CLI, FFmpeg, 3D Three.js, License). Dùng khi cần kỹ thuật Remotion markup/motion/layout cho bài giảng hoặc sửa component trong apps/intro."
---
# Remotion Best Practices (IZUMI_STUDIO_RUST Edition)

Hướng dẫn kỹ thuật Remotion React/TSX tinh gọn dành riêng cho `custom_scenes/*.tsx` và các component dựng cảnh trong `apps/intro`. Toàn bộ nội dung không phục vụ dự án (Maps/Cesium, SaaS/Lambda, Studio CLI, Render CLI, FFmpeg, Three.js, Arabic, Lottie, License/Upgrade) đã được lược bỏ.

## 0. Thông tin quản trị (Governance & Agent Contract)

- **Mục đích:** Cung cấp bộ quy chuẩn kỹ thuật Remotion React/TSX tất định (deterministic), cô lập re-render, nhịp chuyển động (`spring`/`interpolate`/`Easing`), bố cục an toàn 16:9 & 9:16 và media/sequencing để các skill khác (`coder`, `code-implementer`) viết TSX sạch lỗi ngay từ lần đầu.
- **Type:** `Knowledge` (module chuẩn kỹ thuật Remotion dùng chung, nạp theo nhu cầu qua `get_skill_resources` để không làm phình ngữ cảnh).
- **Tái sử dụng (Reusability):** Áp dụng cho mọi component Remotion TSX trong `custom_scenes/*.tsx` và `apps/intro/src/` ở cả 2 khổ hình 16:9 (Long) và 9:16 (Shorts), mọi khóa học và mọi thể loại video, không khóa cứng 1 bài học hay 1 nhân vật.
- **Tác động lên `IZUMI_STUDIO_RUST`:**
  - *Giảm thời gian sản xuất:* `~35–45% (ước lượng)` thời gian viết và chỉnh sửa component TSX nhờ tách sẵn 3 tài liệu chuyên sâu (`timing-and-motion.md`, `layout-and-text.md`, `media-and-sequencing.md`).
  - *Giảm lỗi:* `~75–85% (ước lượng)` lỗi render không tất định (CSS `transition`/`animation`, `Math.random()`, lệch `fps`), tràn chữ CJK/Việt, hoặc nhầm lệnh CLI Remotion bên ngoài `izumi pipeline build`.
  - *Tăng chất lượng đầu ra:* `~30–40% (ước lượng)` độ mượt animation và độ sạch khung hình 16:9/9:16 (vùng an toàn phụ đề/nhân vật, nhịp stagger 3–6 frame, đo chữ bằng `@remotion/layout-utils`).
  - *Tự động hóa pipeline:* Làm lớp tri thức nền chuẩn hóa đầu vào giúp `coder` vượt cổng `izumi gate coder` (`CODER_TSX_TSC` + AST) tự động ngay ở vòng 1.
- **Overlap Audit:** Overlap `~20%` (`< 30%`, giữ riêng) với `coder` (`coder` là `Pipeline` dựng bài học đầu-cuối, còn `remotion-best-practices` là module `Knowledge` kỹ thuật Remotion dùng chung cho cả `coder` và `code-implementer`). Overlap `0%` với `director`, `builder`, `rigger`.
- **Agent Contract:**
  - `Input`: Nhu cầu viết/sửa/review component Remotion TSX (`custom_scenes/*.tsx` hoặc `apps/intro/src/*.tsx`) + loại tác vụ (motion, layout/text, hoặc media/sequencing).
  - `Output`: Quy tắc kỹ thuật và mẫu mã Remotion TSX tất định, tương thích `custom-kit` và `izumi gate coder` (không sinh lệnh CLI Remotion ngoài pipeline).
  - `Required Tools`: `get_skill_resources` (nạp tuần tự 1–3 file trong `references/`).
  - `Cost`: `$0` (chỉ tốn token đọc tài liệu nội bộ, đã cắt bỏ toàn bộ phần thừa để tiết kiệm ngữ cảnh).
  - `Execution Time`: `< 30 giây` (nạp tri thức trực tiếp trước khi viết TSX).
- **Dependency Risk:** **Thấp (3/10)** — phụ thuộc API của `remotion` (`@remotion/layout-utils`, `@remotion/media`, `@remotion/transitions`) và module nội bộ `custom-kit` trong `apps/intro/package.json`.
  - *Fallback:* Khi làm việc trên Cloud không đọc được `apps/intro/package.json`, chỉ import bộ lõi chắc chắn có (`react`, `remotion`, `custom-kit`) và tránh các gói phụ trợ chưa xác minh.
- **Nguồn tham khảo (`Sources`):**
  - [remotion-dev/skills — Official Remotion Agent Skills (`remotion-best-practices`, `remotion-markup`)](https://github.com/remotion-dev/skills) — No explicit SPDX license on repo (**CHỈ tham khảo nguyên tắc/API clean-room, CẤM copy nguyên văn toàn bộ file**).
  - [Remotion Official Documentation — Animating properties](https://www.remotion.dev/docs/animating-properties) & [Supporting multiple frame rates](https://www.remotion.dev/docs/multiple-fps) — chuẩn animation phụ thuộc `useCurrentFrame()` + `fps`, cấm CSS animation/transition.
  - [vargHQ/awesome-ai-video-agents — `remotion-best-practices.md` (MIT)](https://github.com/vargHQ/awesome-ai-video-agents/blob/main/skills/guide/remotion-best-practices.md) — mô hình router phân tách quy chuẩn Remotion theo tác vụ.
  - SSOT nội bộ đối chiếu trên repo: `izumi-studio-rust/apps/opencut/apps/intro/src/lesson/custom-kit.ts`, `izumi-studio-rust/crates/izumi-gate/src/tsx_ast.rs`.
- **Khi nào dùng:** Khi viết hoặc sửa `custom_scenes/*.tsx` (được `coder` gọi tự động khi bài có `custom_scene`) hoặc chỉnh sửa/refactor component Remotion trong `apps/intro/src/` (cùng `code-implementer`).
- **Khi nào KHÔNG dùng:** Không dùng cho bài thuần `visuals.toml` (0 file `.tsx`), không dùng để soạn kịch bản/storyboard (dùng `director`), không dùng để sinh ảnh/SFX/Blender/Build Local (dùng `builder`), không dùng để thiết lập dự án Remotion SaaS/Lambda/CLI độc lập.
- **Ví dụ Input:** `Nạp quy chuẩn timing-and-motion và layout-and-text để thiết kế custom_scenes/GrammarCompare.tsx khổ 16:9 có stagger 4 frame và chữ tiếng Nhật gắn furigana.`
- **Ví dụ Output:** Mẫu TSX dùng `useCurrentFrame()` + `spring()` + `interpolate(..., { extrapolateRight: "clamp" })`, vùng an toàn `paddingRight: 540`, chữ Nhật bọc `<RubyText />` từ `custom-kit` và `export default GrammarCompare;`.

## Quy tắc cốt lõi & ranh giới dự án
- **Thuần markup & xác định (deterministic):** Mọi chuyển động bắt buộc tính từ `useCurrentFrame()` và `fps` từ `useVideoConfig()`. **CẤM** CSS `transition`, CSS `animation`, Tailwind `animate-*`, `Math.random()`, `Date.now()`, `setTimeout`, `requestAnimationFrame`.
- **Cô lập re-render:** Đặt `useCurrentFrame()` ở component con nhỏ nhất cần chuyển động thay vì bọc toàn bộ cây lớn nếu phần còn lại tĩnh.
- **Không dùng lệnh CLI Remotion & không dùng Studio-only API:** **CẤM** sinh lệnh `npx remotion studio`, `npx remotion render`, `bunx remotion bundle`, `npx remotion add`, và **KHÔNG** dùng `<Interactive.*>` trong `custom_scenes/*.tsx`. Mọi preview, DOM audit và render đều đi qua `izumi pipeline build`.
- **Bảo toàn code người dùng:** Không tự ý ghi đè thay đổi thủ công của người dùng trong repo khi chưa xác nhận.
- **Rào chắn import khi code trên Cloud:** Với `custom_scenes/*.tsx` (khi không đọc được `apps/intro/package.json`), mặc định chỉ import từ `react`, `remotion`, `custom-kit` (và `./sketch-kit` nếu bật); chỉ import `@remotion/layout-utils`, `@remotion/media`, `@remotion/transitions` khi đã xác minh có trong `apps/intro/package.json`. Mọi chuỗi tiếng Nhật có `{furigana}` phải bọc bằng `<RubyText />` từ `custom-kit`.
- **Chống `TEXT_CLIPPED` từ lớp trang trí:** Mọi lớp hiệu ứng `sheen`/`glow`/gradient dùng `position: 'absolute'` vượt biên (`top < 0`, `left < 0`, hoặc rộng hơn thẻ) bắt buộc bọc trong `<div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none' }}>` để không làm tăng `scrollWidth` khi DOM audit.

## Nạp tài liệu chuyên sâu theo nhu cầu (`get_skill_resources`)
Chỉ gọi `get_skill_resources` tuần tự sau khi đọc file này:
- **`references/timing-and-motion.md`**: `interpolate()`, `spring()`, `Easing.bezier()` / `Easing.out(Easing.exp)`, khóa biên `clamp`, vào cảnh 3 thuộc tính, nhịp stagger 3–6 frame và Ken Burns.
- **`references/layout-and-text.md`**: Khung an toàn 16:9 & 9:16 Shorts (đồng bộ với `coder/references/tsx-motion-and-safety.md`), chống tràn chữ, chống đáp án mồ côi (grid 2×2), đo/co chữ bằng `@remotion/layout-utils`, và bảng màu `Izumi Style` + 7 trường hợp biên chống lỗi nền cam chữ đỏ.
- **`references/media-and-sequencing.md`**: `<Img>` + `staticFile()`, video nền Blender (`<OffthreadVideo>` / `<Video>`), `<Sequence layout="none">` và `<TransitionSeries>` (dùng trong `apps/intro`).
