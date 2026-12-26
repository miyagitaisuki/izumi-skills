# Nguồn đã lọc (2026-12-24)

Lọc từ bản nghiên cứu người dùng gửi. Đã mở đọc tận file các repo dưới đây; ý được viết lại, không chép mã.

| Nguồn | Giấy phép | Lấy | Không lấy, vì sao |
|---|---|---|---|
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | MIT | **Nền chạy Blender và QA**: chạy ngầm, trả JSON, đúng Blender 5.3 | `toon_setup`, `groom`, `rigify_build`: đã có shader, tóc và khung xương riêng |
| [elithril/blender-kiln](https://github.com/elithril/blender-kiln) | MIT | Người soi độc lập, lỗi chặn/nhỏ, ảnh xám kèm ảnh màu, công thức lọn tóc | Tự gắn xương và dựng bằng AI: có phần cấm thương mại, và mình đã có xương |
| [Somiona/OpenVibeModel](https://github.com/Somiona/OpenVibeModel) | MIT; mẫu `Snow` CC BY-NC-SA | Khối xám trước màu, không nới mặt cho đầy tóc, khớp đầu nâng cao, thử tay chạm má, cúi đầu | Không cài: 19 skill tiếng Trung, thao tác trên Blender đang mở qua hai cổng MCP, trong khi mình dựng ngầm bằng mã. Không dùng `Snow` |
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills) | MIT | – | Skill chibi chỉ có vài dòng ("2–4 đầu, tay mập"), không có số đo hay công cụ |

Các mục sau lấy theo bản tóm tắt trong nghiên cứu, **chưa mở bài gốc**:

| Mục | Quyết định |
|---|---|
| Năm thế thử của npaka | Lấy: thêm dang chân và xoay cổ tay |
| Chống xuyên váy của 霧島みけ (chuỗi xương váy, lưới trung gian truyền trọng số) | Để dành cho lúc gấu váy vẫn nhọn; đọc bài gốc trước khi làm |
| Chuẩn VRM, MToon | Không cần: mình hiển thị bằng Three.js trong Remotion. Bộ biểu cảm VRM có mặt giận, trái luật của kênh |
| Ngưỡng VRChat | Không dùng: ngưỡng của mình là 8.500–20.000 tam giác theo file yêu cầu |
| Tỉ lệ chibi 1:2 đến 1:3 | Không đủ chặt: v1 (2,29) và v3 (2,96) đều nằm trong khoảng này mà vẫn rớt |
