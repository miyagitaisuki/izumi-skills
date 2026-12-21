---
name: cmp
description: >-
  Commit, push, canh CI xanh rồi merge PR, dọn rác repo 2 lớp (gồm cả file biên dịch trung gian Cargo/Rust) và ghi Sổ Cái Tổng.
  Kích hoạt khi người dùng gõ `/cmp` (có thể kèm commit message, ví dụ `/cmp fix typo`)
  hoặc yêu cầu "commit push merge", "commit push, canh ci xanh rồi merge, dọn rác repo rồi ghi sổ cái".
---

# Quick Git Commit, Push, Watch CI, Merge & Cleanup (`/cmp`)

Quy trình trọn gói và an toàn cho repository hiện tại: kiểm tra trạng thái, dọn rác lớp 1, commit/push, canh CI xanh rồi merge, dọn rác lớp 2 (gồm file biên dịch trung gian Cargo/Rust) và ghi Sổ Cái Tổng.

## Các bước thực hiện

1. **Kiểm tra trạng thái repo**
   Chạy `git branch --show-current`, `git status -sb` và `git remote -v`.
   - Nếu thư mục hiện tại không phải Git repo → báo lỗi ngắn gọn và dừng.
   - Nếu không có file thay đổi (`working tree clean`) và đã đồng bộ hoàn toàn với remote (không có PR mở cần merge) → báo repo không có gì mới để ship và dừng.
   - Nếu đang `ahead` so với remote → chỉ chạy `git push` (hoặc `git push -u origin <branch>` nếu chưa có upstream) rồi sang Bước 4.

2. **Kiểm tra an toàn & dọn rác lớp 1 (trước commit)**
   - Nếu phát hiện file nhạy cảm chưa ignore (`.env`, `*.pem`, `*.key`, `credentials*.json`, token plaintext) → dừng lại cảnh báo người dùng trước khi `git add`.
   - Kiểm tra file tạm AI, xung đột hoặc backup thừa chưa ignore (`scratch/`, `*.tmp` 0 byte cũ >24h, `*.bak`, `*(1)*`, `*-MYAGI-*`). Chỉ dọn hoặc thêm vào `.gitignore` những file rác đã xác nhận.
   - **Tuyệt đối cấm `git clean -fdx`** và luôn giữ nguyên `*.db-wal`, `*.db-shm`, `.env*`, cũng như các file untracked không thuộc phạm vi (ví dụ bản nháp `contracts/`, kết quả `evals/`).

3. **Stage, commit và push**
   - Nếu có file untracked ngoài phạm vi → stage đúng đường dẫn cần commit. Ngược lại mặc định `git add -A`.
   - Nếu người dùng truyền message kèm lệnh (ví dụ `/cmp cap nhat de N5`) → dùng đúng message đó. Không truyền → xem `git diff --cached --stat` để tạo message Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).
   - Chạy `git commit -m "<message>"` trần (không pipe qua `head`/`tail` để pre-commit hook luôn fail-closed).
   - Chạy `git push` (thêm `-u origin <branch>` nếu chưa có upstream). **Tuyệt đối không dùng `--force` / `--force-with-lease` tự ý.** Nếu bị reject do remote mới hơn → báo rõ lỗi và gợi ý chạy `/plll` trước.

4. **Canh CI xanh rồi merge**
   - Nếu đang trên feature branch chưa có PR → mở PR về nhánh mặc định (`main`) bằng `gh pr create` hoặc `gh api repos/<owner>/<repo>/pulls`. Nếu repo đẩy thẳng vào `main` không có luồng PR → bỏ qua bước tạo PR và canh thẳng CI run của nhánh.
   - Canh toàn bộ check bắt buộc đến khi kết thúc (`gh pr checks`, `gh run watch --exit-status`, hoặc `gh api .../check-runs`). **Không merge khi còn check pending hoặc fail.**
   - Nếu CI đỏ → dừng, lấy log job lỗi (`--log-failed`), báo rõ nguyên nhân và **không merge**.
   - Khi toàn bộ check bắt buộc xanh → merge gọn (mặc định **squash merge** cho PR từ feature branch), xác nhận commit merge trên nhánh mặc định và canh CI hậu merge nếu có.

5. **Dọn rác lớp 2 (sau merge)**
   - Chạy `git fetch --prune origin` để dọn remote ref cũ.
   - Xóa các file scratch tạm sinh ra riêng trong lượt chạy này.
   - **Dọn file biên dịch trung gian Cargo/Rust**: Nếu repo có `Cargo.toml` (ở thư mục gốc hoặc crate con như `src-tauri/Cargo.toml`) và tồn tại thư mục `target/` (hoặc `CARGO_TARGET_DIR` tùy chỉnh):
     - Chỉ thực hiện **sau khi** commit, push, CI xanh và merge đã hoàn tất.
     - Mặc định dọn các thư mục trung gian (`target/debug/`, `target/tmp/`, `target/release/build/`, `target/release/deps/`, `target/release/incremental/`, `target/release/.fingerprint/`), hoặc chạy `cargo clean` (kèm `--manifest-path <path>/Cargo.toml` cho crate con) khi không cần giữ binary release cục bộ.
     - Nếu người dùng cần giữ lại file thực thi release (`target/release/*.exe` hoặc binary) thì giữ nguyên binary đích và chỉ xóa các thư mục trung gian nêu trên.
     - Tuyệt đối không xóa `Cargo.toml`, `Cargo.lock` hay mã nguồn; báo gọn phần đã dọn (và dung lượng giải phóng ước tính nếu đo được).
   - Với nhánh local đã squash-merge: chỉ dùng `git branch -d`; nếu git từ chối thì để nguyên và hỏi người dùng trước khi dùng `git branch -D`. Tuyệt đối không chạy `git clean -fdx`.

6. **Ghi Sổ Cái Tổng & báo cáo gọn**
   - Lấy tên tab đúng theo tên repo trên `git remote` (không lấy tên thư mục local) và ghi nhận dòng đại diện (`MERGE` / `PUSH` / `BLOCKED`) vào **Sổ Cái Tổng — Quản Lý Toàn Bộ Repo** (`1whr-l8_6BiIA8eW82e7cqYSfnxyqIBW5kG4oZjKoaYk`, 12 cột RAW: `Timestamp (+07) | Agent | Action | Branch | Commit SHA | PR # | Tóm tắt | File chính | CI / QC | Trạng thái | Next Step / Blocker | Link`).
   - Nếu thiếu connector Sổ Cái → in `[LEDGER_SYNC_PENDING] Tab: <repo_tab> | <12 cột>`.
   - Báo ngắn gọn: nhánh, short SHA 7 ký tự (`git rev-parse --short=7 HEAD`), PR/trạng thái merge, kết quả CI, tình trạng dọn rác (gồm dọn build Cargo/Rust nếu áp dụng) và ghi Sổ Cái.

## Lưu ý môi trường Windows

- Khi wrapper `gh` bị lỗi git WindowsApps (`fork/exec Access denied`), gọi thẳng `gh api repos/<owner>/<repo>/...`.
- Nếu `cargo clean` hoặc xóa `target/` bị lỗi file-in-use / Access Denied (do `rust-analyzer` hoặc binary đang chạy), báo rõ đường dẫn bị khóa thay vì tự ý kill tiến trình khi chưa xin phép.
- Trong bash/MSYS, không truyền `$TEMP` kiểu Unix trực tiếp cho Python native; dùng đường dẫn forward-slash từ `%TEMP%` (ví dụ `$(cygpath -m "$TEMP")`).
