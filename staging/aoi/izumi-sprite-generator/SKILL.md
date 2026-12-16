---
name: izumi-sprite-generator
description: Sinh bộ sprite PNG nửa thân cho nhân vật Izumi (biểu cảm x cử chỉ x trang phục), tách lớp outfit/body, đặt tên mã O/E/G và QA trước khi dùng trong video visual novel.
version: 1.0.0
metadata:
  hermes:
    tags: ["izumi", "sprite", "image-generation", "visual-novel", "character"]
    related_skills: ["izumi-layered-sprite", "coder"]
---

# Izumi Sprite Generator — bộ sprite nửa thân

Sinh ảnh người mẫu Izumi cho khung visual novel: mỗi ảnh là tổ hợp **biểu cảm (E) × cử chỉ tay (G) × trang phục (O)**, xuất PNG 1024×1024, nền trắng, cắt ở y=700.

## Quy trình
1. **Anchor**: đính kèm `images/7.png` cho mọi lần sinh. Không sinh từ prompt chữ thuần.
2. **Chọn mã** theo bảng E (E01–E10), G (G01–G11), O (O01–O03) trong `references/brief-goc.md` mục 5–7.
3. **Sinh** bằng prompt mẫu mục 8: canvas 1024×1024, nền `#FFFFFF`, upper body, cắt waist.
4. **Làm sạch**: xóa nền trắng, giữ RGBA; chuẩn hóa crop y=700; căn đầu cùng vị trí.
5. **Tách lớp** (khi cần đổi outfit): sinh đủ tổ hợp với outfit navy, tách `outfit` bằng ngưỡng màu, phần còn lại là `body`; kiểm tra mép vai/tay.
6. **Đặt tên** `O01_E04_G02.png`, lưu `manifest.json` (mã → ý nghĩa + prompt đã dùng).
7. **QA** theo checklist mục 10: mặt/tóc/tỉ lệ giống anchor, không chân/chữ/watermark, tay đủ ngón, biểu cảm đọc được ở 300px, không lẫn nền.

## Giới hạn
- Không lip-sync; làm sau bằng lớp miệng riêng.
- Không đảm bảo nhất quán tuyệt đối giữa các lần sinh — phải kiểm và loại ảnh lệch.
- Chỉ dùng ảnh mình tạo hoặc có quyền dùng.

Chi tiết prompt mẫu, bảng mã và quy tắc tách lớp: `references/brief-goc.md`.
