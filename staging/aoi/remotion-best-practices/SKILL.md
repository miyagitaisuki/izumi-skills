---
name: remotion-best-practices
description: Thư viện tham chiếu Remotion React Markup (docs v4.0.548) — timing, media, text, hiệu ứng, highlight. Dùng khi viết hoặc tinh chỉnh component TSX của Remotion.
version: 1.0.0
metadata:
  hermes:
    tags: [remotion, video, react, animation]
    related_skills: [coder]
---

# Remotion Best Practices — thư viện tham chiếu

Kho tài liệu chính thức của Remotion, tách theo chủ đề. Đây là **reference library**, không phải quy trình bước bằng bước: đọc đúng file trong `remotion-markup/` trước khi code, rồi áp dụng vào component.

## Khi nào dùng
- Viết/sửa component TSX cho Remotion (`Sequence`, `<Video>`, `<Img>`, `interpolate`...).
- Cần timing/easing, media (video/audio), đo chữ, highlight/annotation, hiệu ứng hình ảnh.
- Debug lỗi render hoặc Studio (timing, transform, overlay).

## Cách đọc
1. Đọc `remotion-markup/REFERENCE.md` — chỉ mục tổng và quy luật chung.
2. Chỉ mở file chủ đề liên quan trong bảng tra nhanh; đừng đọc toàn bộ.
3. Nếu là scene bài giảng IZUMI, đọc kèm `../coder/SKILL.md` (quy ước `visuals.toml` và `custom_scenes`).

## Bảng tra nhanh
| Nhu cầu | File |
|---|---|
| Quy luật chung, animation, assets, effects, 3D, captions | `remotion-markup/REFERENCE.md` |
| Timing `interpolate`, easing, keyframe, posterize | `remotion-markup/timing.md` |
| `Sequence`, delay/trim, `Track`, `TransitionSeries` | `remotion-markup/sequencing.md` |
| Nhúng video: trim, delay, volume, speed, loop, pitch | `remotion-markup/embedding-videos.md` |
| Ảnh: size, path động, kích thước | `remotion-markup/images.md` |
| Đo chữ, fitText, fillTextBox | `remotion-markup/measuring-text.md` |
| Highlight/circle/underline/strike bằng rough-notation | `remotion-markup/text-highlights.md` |

## Quy luật không được phá
- `useCurrentFrame()` chỉ trong component nhỏ nhất cần nó; tách audio/title/overlay ra component riêng nếu không muốn toàn cây re-render mỗi frame.
- Dùng `fps` từ `useVideoConfig()` cho mọi phép giây → frame, kể cả `from`, `trimBefore`, `durationInFrames`.
- Animation bằng `interpolate()`; không dùng CSS `transition`/`animation` hay class Tailwind animation (không render đúng).
- Giữ `interpolate()` inline trong `style`, dùng transform shorthand (`scale`, `translate`, `rotate`); tránh gom giá trị vào một chuỗi `transform` để Studio edit được.
- Clamp 2 đầu (`extrapolateLeft/Right: "clamp"`) mặc định cho mọi animation.
- Asset nằm trong `public/`, tham chiếu bằng `staticFile()`.
- Video/audio: `<Video>`/`<Audio>` từ `@remotion/media`; ảnh: `<Img>`/`<CanvasImage>`.
- Thêm package bằng `npx remotion add <pkg>` (đúng version project), không pin tay.
