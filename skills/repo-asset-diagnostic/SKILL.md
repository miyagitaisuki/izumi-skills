---
name: repo-asset-diagnostic
description: "Chẩn đoán chỉ đọc tài sản ảnh và dịch vụ trong kho."
version: "1.0.0"
author: Aoi
license: MIT
metadata:
  hermes:
    tags: ["asset", "diagnostic", "sprite", "alpha", "venv", "read-only"]
    related_skills: ["repo-auditor", "izumi-sprite-generator", "codebase-inspection"]
---
# Repo Asset Diagnostic

Chẩn đoán chỉ đọc tài sản ảnh và dịch vụ trong kho. Các khâu: tìm ảnh gốc chưa cắt (nền trắng, raw output, backup), phân tích kênh alpha mềm (1..254) vs cứng nhị phân (0/255), kiểm tra .venv cho gói xử lý ảnh (rembg, pymatting, birefnet, vitmatte, onnxruntime...), xác định loader sprite dùng .png hay .webp và xem đường dẫn cũ `_cut.png`/`_clean.png` còn tồn tại không.

## Khi nào dùng

- Người dùng yêu cầu kiểm tra chỉ đọc tài sản ảnh (sprite, nền, avatar), phân tích kênh alpha, xác định gói xử lý ảnh đã cài trong .venv, hoặc xác định loader sprite dùng định dạng nào và đường dẫn cũ còn trỏ không.
- Dùng khi chuẩn bị quyết định cài đặt gói xử lý nền (rembg/onnxruntime), khi muốn biết sprite hiện hành có mép anti-aliased hay cắt cứng, hoặc khi cần xác minh loader đang tải .png hay .webp.
- Không dùng để sinh sprite mới (dùng `izumi-sprite-generator`) và không dùng để audit mã nguồn/kiến trúc (dùng `repo-auditor`).

## Luôn luôn tuân theo

1. **Chỉ đọc.** Không sửa, xóa, di chuyển file nào. Chỉ dùng thao tác đọc (read_file, search_files, terminal chỉ lệnh đọc).
2. **Đọc AGENTS.md trước.** Trước khi làm trong thư mục repo, đọc AGENTS.md gốc (và AGENTS.md/CLAUDE.md cấp thư mục nếu có) để nắm quy tắc repo, danh sách bỏ qua, quy ước công cụ.
3. **Ghi đầu ra tạm vào scratch dir.** Dùng `$TMPDIR` / scratch dir của Hermes (`C:\Users\miyag\AppData\Local\hermes\cache\scratch`), không ghi vào temp hệ thống và không ghi vào trong repo.
4. **Bỏ qua thư mục rác.** Khi đi cây tệp, bỏ qua `.git`, `node_modules`, `.venv`, `.venv-audio`, `__pycache__`, `target`, `dist`, `.next`, `.pytest_cache`.
5. **Gộp lệnh độc lập.** Gộp các đọc/tìm kiếm độc lập vào cùng một khối gọi công cụ để tiết kiệm lượt và quota model.
6. **Báo số thật.** Số lượng, kích thước, histogram alpha phải từ kiểm tra thực bằng PIL, không ước tính.

## Thủ tục thực hiện

### Bước 1 — Khám phá thư mục ảnh/sprite
- Liệt kê gốc `public/` và `assets/`; liệt kê thư mục con có chứa ảnh.
- Lọc phần mở rộng: `.png`, `.jpg`, `.jpeg`, `.webp`.
- Gom theo thư mục và đếm theo từng thư mục.

### Bước 2 — Tìm ảnh gốc chưa cắt (raw / source / backup)
- Đi cây tệp trừ các thư mục đã nêu ở trên.
- Với mỗi ảnh, kiểm tra bốn góc (và mẫu 2px từ góc) có gần trắng (≥248 RGB) không — ứng viên đầu ra gốc nền trắng.
- Cũng cờ tên thư mục: `source`, `raw`, `backup`, `original`, `uncut`, `orig`.
- Báo cáo: đường dẫn, kích thước, mode, giá trị góc, thống kê alpha nếu RGBA.

### Bước 3 — Phân tích độ mềm của kênh alpha
- Mở mỗi PNG/WebP bằng PIL.
- Nếu mode là RGBA: tính histogram kênh alpha.
  - `a0` = tỷ lệ pixel bằng 0
  - `a255` = tỷ lệ pixel bằng 255
  - `soft` = số pixel alpha trong khoảng 1..254
- Phân loại: cứng nhị phân (soft = 0) vs cạnh anti-aliased mềm (soft > 0).
- Báo cáo kích thước và số/tỷ lệ pixel mềm mỗi file.

### Bước 4 — Kiểm tra .venv dịch vụ cho gói xử lý ảnh
- Kiểm tra `<dịch_vu>/.venv/Lib/site-packages` (Windows) hoặc `<dịch_vu>/.venv/lib/python*/site-packages` (Unix).
- Tìm trong dist-info và thư mục gói: `rembg`, `pymatting`, `birefnet`, `vitmatte`, `onnxruntime`, `u2net`, `transparent`, `removebg`.
- Cũng grep nguồn dịch vụ (`*.py`, `*.toml`, `*.txt`, `*.md`, `*.cfg`, `.ini`, `.json`, `.yaml`, `.yml`) cho các từ trên.
- Báo cáo cái nào đã khai báo (pyproject/requirements) vs đã cài vs đang được tham chiếu trong mã.

### Bước 5 — Kiểm tra định dạng loader sprite và đường dẫn cũ
- Grep nguồn (`src/`) cho tham chiếu đường dẫn sprite (`izumi-vn/`, `O01_`, tên thư mục nhân vật).
- Xác định phần mở rộng được hardcode: `.png` hay `.webp`.
- Grep đường dẫn cũ: `*_cut.png`, `*_clean.png`, `assets/base/*`, `cutout/*`.
- Kiểm tra loader dùng `staticFile()` hay helper tương tự, và xem có giải quyết fallback `.webp` không.
- Báo cáo: định dạng đang dùng, sự hiện diện của đường dẫn cũ, hàm helper sử dụng.

## Bẫy cần tránh

- **Đừng lầm góc trắng RGBA thành ảnh gốc chưa cắt.** `*_cut.png` có thể có góc trắng nếu objeto cắt giữa với góc trong suốt. Phải kiểm tra histogram alpha: ảnh gốc thực thường không có alpha (mode RGB) hoặc góc mờ đầy opacity với nền trắng; sprite đã cắt là RGBA với `a0` > 0 ở góc.
- **Alpha WebP có thể giống PNG bit-by-bit.** Không giả định WebP loại alpha thành nhị phân. Luôn histogram cả `.png` và `.webp` cùng tên sprite; chúng có thể giống hệt nhau về alpha.
- **`.venv` có sẵn ≠ có thể chạy được.** `rembg` có thể được khai báo trong `pyproject.toml` dưới nhóm optional và đã cài trong `.venv`, nhưng vẫn thất bại tại runtime nếu thiếu `onnxruntime` hoặc tệp model (`~/.u2net`). Phải kiểm tra cả ba: khai báo, đã cài, và tệp model.
- **Grep phân biệt hoa thường có thể bỏ sót.** Các từ như `BLEND`, `nearest`, `lanczos` xuất hiện trong ngữ cảnh không phải sprite (tên engine Blender, CSS). Luôn kiểm tra ngữ cảnh xung quanh trước khi kết luận có quy tắc liên quan sprite.
- **Đừng coi thư mục backup như đang hoạt động.** `.local/sprite_audit/_backup/`, `data/backup/`, `workspace/backups/` chứa bản cũ. Luôn báo đường dẫn đang hoạt động riêng biệt khỏi bản sao lưu.

## Tài liệu tham khảo

- `references/alpha-probe.md` — đoạn mã PIL có thể chạy lại để tính histogram độ mềm alpha trên thư mục sprite.

