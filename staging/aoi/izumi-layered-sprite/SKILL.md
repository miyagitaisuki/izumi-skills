---
name: izumi-layered-sprite
description: Tách sprite Izumi thành base trống mặt + lớp biểu cảm (mắt, lông mày, miệng) chồng lên slot cố định, đổi biểu cảm không sinh lại cả nhân vật.
version: 1.0.0
metadata:
  hermes:
    tags: ["izumi", "sprite", "layers", "expression", "visual-novel"]
    related_skills: ["izumi-sprite-generator", "coder"]
---

# Izumi Layered Sprite — base + lớp biểu cảm

Mỗi nhân vật có **một base** (không có mắt/lông mày/miệng) và các lớp biểu cảm đặt đúng slot. Đổi cảm xúc không sinh lại cả người.

## Quy trình
1. **Sinh base trống mặt** với `7.png` làm anchor: không mắt, không lông mày, không miệng, không mũi. Kiểm tra: mặt trống hoàn toàn.
2. **Đo slot** trên base đã duyệt (tâm + kích thước mắt/lông mày/miệng) → ghi `slots.json`. Không điền số đoán.
3. **Sinh mỗi biểu cảm = 3 lớp nhỏ** (`brow_L/R`, `eye_L/R`, `mouth`) cùng canvas 1024×1024, nền trắng, không cắt riêng; đặt tên `E04_brow_L.png`.
4. **Tách nền** bằng loang từ mép (không dùng ngưỡng màu, vì môi/răng sáng), lưu RGBA, giữ offset để ghép đúng vị trí.
5. **Ghép** theo thứ tự: `base_body` → `base_hair_back` → `base_face` → brow → eye → mouth → `base_hair_front` (tóc mái phủ lông mày).
6. **QA**: lớp khớp slot, tóc mái che đúng, viền/màu khớp base, miệng đóng/mở cùng vị trí cằm.

## Giới hạn
- Không khớp hoàn hảo lần đầu; chỉnh slot hoặc vẽ lại lông mày cho cảm xúc mạnh.
- Lip-sync: đổi `expr_mouth` theo nguyên âm ở hậu kỳ (xem mục 9 của brief).

Chi tiết prompt, bảng E01–E10 và cấu trúc `slots.json`: `references/brief-base-va-bieu-cam.md`.
