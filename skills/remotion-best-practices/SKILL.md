---
name: remotion-best-practices
description: "Quy chuẩn viết Remotion React/TSX tinh gọn riêng cho dự án IZUMI_STUDIO_RUST (custom_scenes/*.tsx và component trong apps/intro): timing, spring/interpolate, bố cục 16:9 & 9:16, ảnh/video nền, sequencing và đo chữ chống tràn. Đã loại bỏ toàn bộ phần thừa (Maps, SaaS, Studio CLI, FFmpeg, 3D Three.js, License). Dùng khi cần kỹ thuật Remotion markup/motion/layout cho bài giảng hoặc sửa component trong apps/intro."
---
# Remotion Best Practices (IZUMI_STUDIO_RUST Edition)

Hướng dẫn kỹ thuật Remotion React/TSX tinh gọn dành riêng cho `custom_scenes/*.tsx` và các component dựng cảnh trong `apps/intro`. Toàn bộ nội dung không phục vụ dự án (Maps/Cesium, SaaS/Lambda, Studio CLI, Render CLI, FFmpeg, Three.js, Arabic, Lottie, License/Upgrade) đã được lược bỏ.

## Quy tắc cốt lõi & ranh giới dự án
- **Thuần markup & xác định (deterministic):** Mọi chuyển động bắt buộc tính từ `useCurrentFrame()` và `fps` từ `useVideoConfig()`. **CẤM** CSS `transition`, CSS `animation`, Tailwind `animate-*`, `Math.random()`, `Date.now()`, `setTimeout`, `requestAnimationFrame`.
- **Cô lập re-render:** Đặt `useCurrentFrame()` ở component con nhỏ nhất cần chuyển động thay vì bọc toàn bộ cây lớn nếu phần còn lại tĩnh.
- **Không dùng lệnh CLI Remotion & không dùng Studio-only API:** **CẤM** sinh lệnh `npx remotion studio`, `npx remotion render`, `bunx remotion bundle`, `npx remotion add`, và **KHÔNG** dùng `<Interactive.*>` trong `custom_scenes/*.tsx`. Mọi preview, DOM audit và render đều đi qua `izumi pipeline build`.
- **Bảo toàn code người dùng:** Không tự ý ghi đè thay đổi thủ công của người dùng trong repo khi chưa xác nhận.
- **Rào chắn import khi code trên Cloud:** Với `custom_scenes/*.tsx` (khi không đọc được `apps/intro/package.json`), mặc định chỉ import từ `react`, `remotion`, `custom-kit` (và `./sketch-kit` nếu bật); chỉ import `@remotion/layout-utils`, `@remotion/media`, `@remotion/transitions` khi đã xác minh có trong `apps/intro/package.json`. Mọi chuỗi tiếng Nhật có `{furigana}` phải bọc bằng `<RubyText />` từ `custom-kit`.

## Nạp tài liệu chuyên sâu theo nhu cầu (`get_skill_resources`)
Chỉ gọi `get_skill_resources` tuần tự sau khi đọc file này:
- **`references/timing-and-motion.md`**: `interpolate()`, `spring()`, `Easing.bezier()` / `Easing.out(Easing.exp)`, khóa biên `clamp`, vào cảnh 3 thuộc tính, nhịp stagger 3–6 frame và Ken Burns.
- **`references/layout-and-text.md`**: Khung an toàn 16:9 & 9:16 Shorts (đồng bộ với `coder/references/tsx-motion-and-safety.md`), chống tràn chữ, chống đáp án mồ côi (grid 2×2), đo/co chữ bằng `@remotion/layout-utils`, và bảng màu `Izumi Style` + 7 trường hợp biên chống lỗi nền cam chữ đỏ.
- **`references/media-and-sequencing.md`**: `<Img>` + `staticFile()`, video nền Blender (`<OffthreadVideo>` / `<Video>`), `<Sequence layout="none">` và `<TransitionSeries>` (dùng trong `apps/intro`).
