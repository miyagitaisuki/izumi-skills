---
name: visual-render-qc
description: Nghiệm thu thị giác & số học End-to-End (3 tầng: Cấu trúc -> Dịch chuyển Pixel/ROI -> Render cận cảnh bằng Vision) cho mọi đầu ra đồ họa, avatar 2.5D (.p2lrt/.moc3), lip-sync, và video Remotion/Blender trong IZUMI_RIG và IZUMI_STUDIO_RUST. Luôn dùng trước khi báo PASS/DONE cho tác vụ render, rig hoặc nâng cấp hình ảnh.
---

# Visual & Numeric Render QC (3-Tier Verification)

> **Nguyên tắc sắt (Clean-room từ bài học `IZUMI_RIG` & `live2d-from-art`/`Rev2D`):** Test cấu trúc (`cargo test`, `load OK`, `estimator > 0.9`) **KHÔNG BAO GIỜ** thay thế được kiểm tra biến dạng pixel và nhìn hình thật. Cấm báo `PASS` khi chưa qua đủ 3 tầng dưới đây.

## Tầng 1 — Kiểm tra cấu trúc & tên định danh (Structure Gate)
1. **Đủ thành phần giải phẫu bắt buộc (không thiếu lỗ tối/biểu cảm):**
   - Miệng nói: phải có **`oral-cavity` (khoang miệng tối) + `teeth` + `tongue`** (hoặc lớp tương đương). Nếu chỉ có da + viền môi, mở hàm chỉ kéo giãn mảng da sáng màu mà không tạo lỗ miệng tối.
   - Biểu cảm cười (`E02`): kiểm tra file `.exp3.json` / chunk `EXPR` phải có **`ParamMouth*`** (khóe miệng), không chỉ có param mắt/má (`eyes-only`).
2. **Khớp tên runtime:**
   - Clip lõi phải khớp đủ 15/15 tên `CoreClip::ALL` (`idle_breath`, `EyeBlink`, `head_nod`, `head_shake`, `look_at`, `body_*`, `hand_*`, `head_tilt_*`). Nếu `.p2lrt` giữ tên generic (`Idle`, `Blink`, `Nod`, `Shake`) hoặc `EXPR` giữ tên chữ (`smile` thay vì `E02`), `AvatarController` sẽ rơi `SkippedNoOp`!
   - Kiểm tra chunk `PHYS` > 0 và `POSE` (nếu dùng `hand_variants` swap).

## Tầng 2 — Đo dịch chuyển số học & Rasterizer ROI (Numeric Pixel-Delta Gate)
Không tin vào `load OK` hay `estimator` đơn lẻ — phải đo trên **pipeline chạy thật**:
1. **Đo dịch chuyển đỉnh/Bounding-Box:** Kéo từng parameter chính (`ParamMouthOpenY: 0 -> 1`, `ParamAngleX: 0 -> 30`) và đo tọa độ mesh thật (ví dụ: `ArtMeshMouth` bbox height phải mở từ `~2 px` lên `>= 8–13 px`; tâm mặt dịch đúng hướng mà không trôi nền).
2. **Đo Rasterizer ROI theo đúng thứ tự `update()`:**
   - Bắt buộc gọi `update(dt)` **SAU** `set_parameter_override(...)` rồi mới gọi `render()` (gọi `render()` ngay sau override mà chưa `update()` sẽ cho diff = `0` giả).
   - Chạy **full-chain** (`apply_lipsync` -> `tick/update` -> `render`) trên audio thật và khẳng định vùng ROI miệng/mắt có pixel đổi thật (`changed_pixels > 0`, `max_diff` rõ rệt).

## Tầng 3 — Render cận cảnh & Soi Vision thật (Close-Up Visual Gate)
1. **Framing chuẩn kiểm định:** Render clip/ảnh test **góc bán thân / cận mặt (bust-up, `>= 720×720` hoặc `1024×1024`)** trên nền sáng nhẹ (hoặc nền sân khấu thật). **Cấm** dùng khung hình toàn thân `512×512` để nghiệm thu mặt/miệng (mặt chỉ còn ~50 px, không thể soi).
2. **Soi trực tiếp các frame cao trào:**
   - Chọn đúng frame đang phát âm nguyên âm (`あ/い/う/え/お`), frame chớp mắt và frame đổi biểu cảm/tay.
   - Kiểm tra bằng vision thật: thấy rõ **lỗ miệng tối + răng/lưỡi**, khóe miệng cười `E02`, mắt chớp không lộ tròng, tóc đung đưa theo đầu, và không bị viền tối/rách mesh.
3. **Hòa sắc & Staging (nếu ghép nền):** Kiểm tra góc quay, độ sáng mặt, và light-wrap/rim-light hòa vào `LivingStageBackdrop` (tránh cảm giác sticker cắt dán).
