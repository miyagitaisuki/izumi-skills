---
name: plll
description: >-
  Pull nhanh code mới nhất từ remote Git về máy local.
  Kích hoạt khi người dùng gõ `/plll` (có thể kèm tên nhánh, ví dụ `/plll main`)
  hoặc yêu cầu pull code về máy nhanh.
---

# Quick Git Pull (`/plll`)

Quy trình pull code mới nhất từ remote về máy nhanh và an toàn (không làm mất thay đổi local).

## Các bước thực hiện

1. **Kiểm tra trạng thái repo**
   Chạy `git branch --show-current` và `git status -sb`.
   - Nếu thư mục hiện tại không phải Git repo → báo lỗi ngắn gọn và dừng.
   - Ghi lại hash trước khi pull (`git rev-parse --short HEAD`) để so sánh sau khi kéo về.

2. **Thực hiện Pull**
   - Nếu người dùng không chỉ định nhánh: chạy `git pull --rebase --autostash`.
   - Nếu người dùng chỉ định nhánh (ví dụ `/plll main`): chạy `git pull --rebase --autostash origin <branch>`.
   - Cơ chế `--autostash` giúp tự động cất thay đổi local chưa commit trước khi pull và khôi phục lại ngay sau đó.

3. **Xử lý lỗi (nếu có)**
   - **Chưa có upstream**: báo rõ và hỏi người dùng có muốn pull từ `origin/<current-branch>` không.
   - **Xung đột (conflict)**: tuyệt đối không tự ý hủy/ghi đè code của người dùng. Liệt kê danh sách file bị conflict (`git diff --name-only --diff-filter=U`) và đề xuất hướng xử lý.
   - **Lỗi mạng / xác thực**: báo nguyên văn lỗi ngắn gọn.

4. **Báo cáo kết quả (ngắn gọn 1–3 dòng)**
   - Nếu không có commit mới → báo nhánh `<branch>` đã ở bản mới nhất.
   - Nếu có commit mới → nêu nhánh, khoảng commit mới kéo về (tóm tắt `git log --oneline <old_head>..HEAD`), và tình trạng working tree hiện tại.
