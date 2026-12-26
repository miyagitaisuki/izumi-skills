---
name: kho-asset
description: "Quản lý kho asset dùng chung: thêm sprite, ảnh nền, prop .glb; đăng ký catalog/assets.manifest.json; so, đẩy, kéo với Google Drive bằng izumi sync assets. Dùng khi người dùng nhờ tạo asset còn thiếu, đẩy asset lên Drive, xử lý lệch giữa máy và kho. KHÔNG dùng để sao lưu video thành phẩm (izumi sync backup) hay đăng YouTube."
---

# kho-asset

Asset lớn không vào git. Git giữ `catalog/assets.manifest.json` (tên, SHA-256); Drive giữ file.

**Đã chốt:** sprite trên máy là bản chuẩn. Kho lệch với máy thì cập nhật kho, không kéo đè lên máy.

## Quy trình

1. **Tìm trước khi tạo:** `izumi catalog brief` và manifest. Asset nhiều bài dùng thì vào kho chung, không để trong thư mục bài.
2. **Tạo và xem từng ảnh** ở cỡ thật. Lỗi đã gặp ở sprite: nền trắng sót giữa các lọn tóc; cùng một thư mục lẫn hai kiểu trang phục; lẫn ảnh nửa người với toàn thân.
3. Sao bản gốc vào `workspace/backups/` trước khi sửa một sprite đang dùng.
4. **Đăng ký:** `izumi catalog sync` (có cả file git bỏ qua). Lệnh kiểm trên CI là `izumi catalog sync --check --tracked-only`.
5. **So:** `izumi sync assets status` (không cần mạng).
6. **Đẩy:** `izumi sync assets push --dry-run`, đọc danh sách, rồi mới bỏ `--dry-run`. Chỉ đẩy khi người dùng đã yêu cầu.
7. Máy khác lấy về: `izumi sync assets pull`; lệnh này không ghi đè file đã sửa.
8. Kiểm lại sau khi đẩy: `push --dry-run` lần nữa phải còn 0 file.

## Lưu ý

- Thư mục kho: `--drive-folder` hoặc `IZUMI_ASSET_STORE_ID`. Token lấy từ `GDRIVE_ACCESS_TOKEN` hoặc token đã lưu; không in token ra chat hay log.
- Thư mục mới trên Drive đặt tên theo quy ước các thư mục cạnh nó.
- Ảnh ComfyUI/Imeji: xem CLAUDE.md mục 8, 12 về GPU trước khi chạy.
- Không tạo biểu cảm giận cho podcast.
