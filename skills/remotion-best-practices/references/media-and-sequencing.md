# Media & Sequencing trong Remotion (`IZUMI_STUDIO_RUST`)

## 1. Ảnh tĩnh (`<Img>` + `staticFile()`)
- Luôn dùng `<Img>` từ `remotion` (cấm thẻ `<img>` thuần để tránh khung hình bị trắng khi ảnh chưa tải xong).
- Tài nguyên trong `public/` phải bọc bằng `staticFile("đường/dẫn/file.webp")` (trừ URL tuyệt đối).
- Trong `custom_scenes/*.tsx`, chỉ render `<Img>` cho ảnh minh họa/ảnh nền nội bộ của scene; **không** tự vẽ chồng lại lớp nền đã được `visuals.toml` quản lý qua `bg` (hoặc nếu TSX tự vẽ ảnh nền có Ken Burns, giữ đồng nhất đường dẫn với `visuals.toml`).

```tsx
import { AbsoluteFill, Img, staticFile } from "remotion";

<AbsoluteFill>
  <Img
    src={staticFile(bgImage)}
    style={{ width: "100%", height: "100%", objectFit: "cover" }}
  />
</AbsoluteFill>
```

## 2. Video nền (Blender `.mp4`)
- **Trong `custom_scenes/*.tsx`:** **KHÔNG** tự nhúng `<OffthreadVideo>`/`<Video>` cho Blender shot vì `visuals.toml` đã gắn qua `bg = "blender-shots/<ten>/<shot>.mp4"`.
- **Trong `apps/intro`:** Ưu tiên `<OffthreadVideo>` (từ `remotion`, luôn có sẵn) trước `<Video>` (chỉ dùng từ `@remotion/media` khi đã xác minh gói có trong `apps/intro/package.json`), kèm `muted` để render xác định từng frame. Khi dùng `trimBefore` / `durationInFrames` / `from`, luôn nhân theo `fps` từ `useVideoConfig()`.

## 3. `<Sequence>` & `<TransitionSeries>`
- Dùng `<Sequence from={...} durationInFrames={...}>` khi nhiều lớp cần cùng điểm bắt đầu hoặc bị cắt chung thời lượng. Thêm `layout="none"` nếu không muốn `<Sequence>` chèn thêm wrapper `AbsoluteFill`.
- Trong `apps/intro` (khi đã xác minh `@remotion/transitions` có trong `package.json`), khi ghép nhiều cảnh nối tiếp có hiệu ứng chuyển cảnh (fade/slide/wipe), dùng `<TransitionSeries>`:
  - `Transition` rút ngắn tổng thời lượng (`d1 + d2 - dTransition`).
  - `Overlay` chồng lên điểm cắt mà **không** làm đổi tổng thời lượng.
  - Ưu tiên `springTiming({ config: { damping: 200 }, durationInFrames: 18 })` hoặc `linearTiming({ durationInFrames: 15 })`.
