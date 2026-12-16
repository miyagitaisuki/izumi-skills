---
name: compositing-and-staging
description: Quy chuẩn Framing Camera (bust-up), ánh sáng viền (rim-light / light-wrap), Premultiplied Alpha và hòa sắc nhân vật 2.5D (.p2lrt) với sân khấu LivingStageBackdrop trong IZUMI_STUDIO_RUST và IZUMI_TALK_RUST. Dùng khi ghép nhân vật lên nền, thiết lập PodcastScene/TalkshowStageScene, hoặc render clip nghiệm thu.
---

# Compositing & Staging (Nhân vật 2.5D ↔ Sân khấu)

Mục tiêu: Xóa bỏ cảm giác "sticker cắt dán" khi đặt nhân vật `p2l_render` lên nền `LivingStageBackdrop`, đạt độ hòa quyện ánh sáng ngang tầm các demo VTuber chuyên nghiệp.

## 1. Camera & Framing chuẩn VTuber / Bài giảng
- **Khung hình mặc định (`bust-up` / bán thân):** Cắt từ ngang thắt lưng hoặc ngực lên đỉnh đầu. Khuôn mặt phải chiếm **25–35% chiều cao khung hình** để nhìn rõ chớp mắt, khẩu hình `あいうえお` và vi biểu cảm.
- **Cấm dùng góc `full-body` cho thoại/nghiệm thu mặt:** Toàn thân trong khung nhỏ (`512×512`) làm mặt chỉ còn ~50–60 px, triệt tiêu toàn bộ công sức rig.
- **Khoảng thở đỉnh đầu (Headroom):** Chừa **8–12%** lề trên để không cắt mất ngọn tóc hoặc `ahoge` khi nhân vật nảy (`body_bounce`) hay nghiêng đầu (`head_tilt_*`).
- **Tư thế bất đối xứng nhẹ:** Tránh giữ nhân vật đứng thẳng đối xứng T/A-pose trên sân khấu; luôn kích hoạt `head_tilt` nhẹ hoặc góc xoay thân/tay giảng bài (`body_turn_board_L`, `hand_open`).

## 2. Hòa sắc & Ánh sáng Nhân vật–Sân khấu
- **Đồng bộ `ambientTint` theo `stage_preset`:** Lấy màu chủ đạo của sân khấu (`sunny_city_park` ấm sáng, phòng tối lạnh...) áp tint nhẹ (`5–12%`) lên nhân vật để khớp nhiệt độ màu môi trường.
- **Light-Wrap / Rim-Light viền ngoài:** Phủ nhẹ ánh sáng viền theo hướng nguồn sáng chính của Blender stage lên rìa tóc và vai (giúp nhân vật "lọt" vào không gian thay vì tách lớp phẳng).
- **Premultiplied Alpha bắt buộc:** Upload/composite texture dùng `Premultiplied Alpha` (`ONE, ONE_MINUS_SRC_ALPHA`) hoặc khử halo rìa trước khi ghép nền sáng/tối, tuyệt đối không để viền đen quanh tóc mảnh.

## 3. Ánh sáng trên mặt & Chiều sâu 2.5D
- **Giữ rõ biểu cảm qua tóc mái:** Khi nhân vật có tóc mái dày, ưu tiên giữ độ tương phản lông mày/mi mắt (tránh bóng tóc mái che tối hoàn toàn vùng mắt).
- **Chân thực hóa vùng cổ & má:** Bảo đảm `neck_shadow` (bóng cằm đổ lên cổ) và `cheek_blush` (má hồng chuyển sắc mềm) không bị bệt trắng khi ghép trên nền sáng.
- **Tương tác nền:** Kết hợp với `TactileOverlay` / hạt không khí nhẹ phía trước (layer foreground mờ) để tăng chiều sâu không gian 3 lớp (`Nền → Nhân vật → Không khí`).

## 4. Nghiệm thu ghép cảnh
Chạy kết hợp với skill `visual-render-qc`: xuất ít nhất 1 frame/clip ghép hoàn chỉnh trên `LivingStageBackdrop` thật (không chỉ nền đen tuyệt đối) và soi bằng vision để xác nhận không bị viền đen, không cháy sáng và mặt đủ độ nổi.
