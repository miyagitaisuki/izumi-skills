# Timing & Motion trong Remotion (`IZUMI_STUDIO_RUST`)

## 1. Neo mọi mốc thời gian theo `frame` và `fps`
Luôn lấy `fps` và `durationInFrames` từ `useVideoConfig()`, bảo vệ `safeDuration = Math.max(1, durationInFrames)` để tránh chia 0 hoặc khoảng `[0, 0]`:

```tsx
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const frame = useCurrentFrame();
const { fps, durationInFrames } = useVideoConfig();
const safeDuration = Math.max(1, durationInFrames);
```

## 2. Luôn khóa `extrapolateLeft` & `extrapolateRight`
Mặc định `interpolate()` không chặn biên, dễ làm `opacity < 0` hoặc `scale` vọt quá cỡ. Luôn truyền đủ cả hai:

```tsx
const progress = interpolate(frame, [start, start + Math.round(0.35 * fps)], [0, 1], {
  easing: Easing.bezier(0.16, 1, 0.3, 1),
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
```

## 3. Spring mượt không nảy quá đà (chống "AI Slop")
- **UI card / bảng ngữ pháp:** `spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 200, stiffness: 180, mass: 0.9 } })` hoặc `Easing.out(Easing.exp)`.
- **Vào cảnh 3 thuộc tính (`fade + rise + scale`):** Kết hợp `opacity: 0 -> 1`, `translateY: 12–24px -> 0px`, `scale: 0.96 -> 1`.
- **Lệch nhịp (Stagger):** Các thẻ/dòng liên tiếp trễ nhau `3–6` frame (công thức an toàn mọi `fps`: `const step = Math.min(6, Math.max(3, Math.round(fps * 0.13))); const delay = idx * step;`).

## 4. Fade vào – giữ – ra an toàn mọi bản Remotion 4.x & Ken Burns
- **Ảnh nền tĩnh (`custom_scene`):** Dùng Ken Burns nhẹ `~3–6%` (ví dụ `scale: 1.0 -> 1.05` trên `[0, safeDuration]`). **Tắt Ken Burns** khi cảnh là shadowing có `allow_static = true`.
- **Fade vào – giữ – ra (tách 2 pha, tương thích mọi bản Remotion 4.x và chống crash cảnh ngắn):**

```tsx
const fadeDur = Math.max(1, Math.min(Math.round(0.3 * fps), Math.floor(safeDuration / 3)));
const fadeIn = interpolate(frame, [0, fadeDur], [0, 1], {
  easing: Easing.bezier(0.16, 1, 0.3, 1),
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
const fadeOut = interpolate(frame, [safeDuration - fadeDur, safeDuration], [1, 0], {
  easing: Easing.out(Easing.quad),
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
const opacity = safeDuration <= 2 ? 1 : fadeIn * fadeOut;
```
