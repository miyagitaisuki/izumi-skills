---
name: 3d-npr
description: "Shader NPR kiểu anime/HoYoverse trong Blender cho nhân vật 3D: tô bóng hai tông, bóng mặt SDF, vệt sáng tóc, viền sáng, nét viền 5 lớp. Dùng khi làm hoặc sửa vật liệu, nét viền, bóng mặt, màu của nhân vật 3D. KHÔNG dùng cho Three.js/GLSL (dùng `threejs`), cũng không dùng cho hình khối tóc (dùng `3d-toc`)."
---

# 3d-npr

Mã mẫu: `scripts/npr.py` trong bản sao Nagi mới nhất (skill `nagi-3d`).

## 7 luật người dùng đã đặt

Đầu ra cuối không dùng Principled BSDF.

1. View Transform = `Standard`.
2. Bóng mặt luôn sạch: bản đồ ngưỡng SDF, sạch ở mọi hướng đèn.
3. `Shader to RGB` → `ColorRamp`, mép hơi mềm, dải ấm mỏng (giả SSS) cho da và tóc. Bóng không xám, không đen. Bóng cố định để trong AO.
4. Vệt sáng tóc vòng quanh đầu, chỉ ở phần được chiếu, giảm ở rìa. Kim loại dùng MatCap; mắt có mặt nạ phát sáng riêng.
5. Viền sáng mỏng và sắc: lệch độ sâu trong Compositor, không dùng Fresnel rộng.
6. Nét viền là vỏ lật mặt, màu theo vật liệu, không đen thuần, giảm ở mặt.
7. Xem bằng mắt ít nhất 4 hướng đèn: chính diện, trái 45°, phải 45°, ngược sáng.

## 5 lớp nét viền

Độ dày theo đỉnh; pháp tuyến mượt nướng riêng cho vỏ; dày theo khoảng cách máy quay; màu theo vật liệu; đẩy lùi ở mặt, mắt, mũi, mái.

## Một kiểu vẽ cho mọi góc

Người dùng chốt ngày 2026-12-24: **chỉ một kiểu tóc**, chấp nhận không trùng hẳn hình 2D. Không làm lại hai kiểu "trùng hình vẽ khi nhìn thẳng" và "kiểu xoay":

- Đổi ngay ở 3°: tóc giật một khung.
- Trượt dần theo góc: nét vụn ở 4–8°.
- Co lưới về mép nét vẽ: tóc vón thành mảng.
- Hoà hai ảnh: có bóng mờ, và người xem vẫn thấy hai kiểu tóc.

## Tìm lỗi bóng

Nối từng thành phần (N·L, mặt nạ, AO, `Backfacing`) thẳng vào Emission rồi render riêng từng ảnh (`kiem/go_nut.py`). Mảng tối vô lý thường là mặt trong của lưới bị lộ, không phải do đèn.

- Vệt sáng tóc cộng đè lên nét nâu thì nét hóa xanh nhạt: tắt vệt sáng ở chỗ có nét.
- Bản đồ tọa độ theo mặt (`mat_sdf`) phải tính lại sau lần sửa hình cuối cùng.
- Driver và vật liệu gốc nằm trong file nền: sửa `npr.py` thì chạy lại cả chuỗi dựng, không chỉ bước cuối.
