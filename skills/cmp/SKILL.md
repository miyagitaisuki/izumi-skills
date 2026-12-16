---
name: cmp
description: >-
  Commit và push nhanh mọi thay đổi hiện tại lên remote Git.
  Kích hoạt khi người dùng gõ `/cmp` (có thể kèm commit message, ví dụ `/cmp fix typo`)
  hoặc yêu cầu commit và push nhanh lên Git.
---

# Quick Git Commit & Push (`/cmp`)

Quy trình commit và push nhanh, an toàn cho repository hiện tại.

## Các bước thực hiện

1. **Kiểm tra trạng thái repo**
   Chạy `git branch --show-current` và `git status -sb`.
   - Nếu thư mục hiện tại không phải Git repo → báo lỗi ngắn gọn và dừng.
   - Nếu không có file thay đổi nào (`working tree clean`):
     - Nếu đang `ahead` so với remote → chỉ chạy `git push` (hoặc `git push -u origin <branch>` nếu chưa có upstream) rồi sang Bước 6.
     - Nếu đã đồng bộ hoàn toàn → báo repo không có gì mới để commit/push và dừng.

2. **Kiểm tra an toàn nhanh**
   - Nếu phát hiện file nhạy cảm chưa được ignore (như `.env`, `*.pem`, `*.key`, `credentials*.json`, file chứa secret rõ ràng) → dừng lại cảnh báo người dùng và hỏi xác nhận trước khi `git add`.
   - Nếu phát hiện file tạm AI, file xung đột hoặc backup thừa chưa được ignore (như `scratch/`, `*.tmp` 0 byte cũ >24h, `*.bak`, `*(1)*`, `*-MYAGI-*`) → kiểm tra `git status` và dọn/ignore trước khi `git add -A` (tuyệt đối giữ nguyên `*.db-wal`, `*.db-shm`, `.env*`).

3. **Stage thay đổi**
   - Mặc định chạy `git add -A` (trừ khi người dùng chỉ định cụ thể file/thư mục).

4. **Xác định commit message**
   - Nếu người dùng truyền message kèm lệnh (ví dụ `/cmp cap nhat de N5`) → dùng đúng message đó.
   - Nếu không truyền message → xem nhanh `git diff --cached --stat` (và diff ngắn nếu cần) để tự tạo commit message ngắn gọn, chính xác theo dạng Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).

5. **Commit và Push**
   - Chạy `git commit -m "<message>"`.
   - Chạy `git push`. Nếu nhánh chưa có upstream, tự động chạy `git push -u origin <branch>`.
   - **Tuyệt đối không dùng `--force` / `--force-with-lease` tự ý.** Nếu push bị reject do remote có commit mới hơn → báo rõ lỗi và gợi ý chạy `/plll` trước rồi push lại.

6. **Ghi sổ cái & Báo cáo kết quả (ngắn gọn 1–3 dòng)**
   - Nếu repo (`git remote`) nằm trong danh sách theo dõi của **Global Repo Ledger Policy — v2** (trong rules hệ thống của agent; tên tab = tên repo trên remote, không lấy tên thư mục local), ghi nhận **1 dòng `PUSH` đại diện** vào **Sổ Cái Tổng — Quản Lý Toàn Bộ Repo** (`1whr-l8_6BiIA8eW82e7cqYSfnxyqIBW5kG4oZjKoaYk`) ngay trước khi kết thúc lượt (nếu repo có CI và chờ `gh run watch` trong lượt thì ghi kết quả `PASS`/`FAIL`, chưa chờ thì ghi `PENDING`; nếu commit xong nhưng `push` bị reject thì ghi `BLOCKED`; nếu thiếu connector thì in `[LEDGER_SYNC_PENDING] Tab: <repo_tab> | <12 cột>`).
   - Ghi rõ: nhánh, mã commit rút gọn 7 ký tự (`git rev-parse --short=7 HEAD`), commit message và trạng thái push.
