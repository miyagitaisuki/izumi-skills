---
name: qbank-ra-de
description: Quy trình chuẩn bắt buộc cho mọi automation hoặc tác vụ AI khi tạo câu hỏi, nạp phạm vi giáo trình, kiểm định ngân hàng và lắp ráp/xuất đề thi JLPT bằng QBank MCP.
---

# QBank Ra đề & Tạo Ngân hàng Câu hỏi (MCP Automation Workflow)

Khi bất kỳ automation hoặc phiên làm việc nào cần tạo câu hỏi, nạp phạm vi bài học, kiểm định ngân hàng, hoặc lắp ráp/xuất đề thi trên QBank, **bắt buộc** tuân thủ trình tự MCP dưới đây.

## 1. Quy tắc an toàn bắt buộc
1. **Đọc trước khi ghi:** Luôn gọi `list_tree`, `list_tasks`, `list_templates` để lấy đúng `id`, `task`, `template`; tuyệt đối không đoán.
2. **Bảo vệ dữ liệu (`dry_run=true`):** Mọi thao tác ghi hàng loạt (`import_chapters`, `import_chapter_scopes`, `import_questions`, `update_question`, `set_status`, `attach_audio`, `remove_audio`, `attach_image`, `remove_image`, `merge_duplicates`, `restore_from_trash`) và xuất đề thật (`create_exam`, `export_exam`) mặc định chạy `dry_run=true` trước; chỉ đặt `dry_run=false` (và `confirm=true` nếu có) sau khi kiểm tra kết quả xem trước hoặc được xác nhận.
3. **Giọng đọc tiếng Nhật:** Mọi câu nghe tạo bằng TTS qua QBank/textts luôn dùng `audio_engine="aivis"` (chỉ dùng AivisSpeech, không dùng `voicevox` hay `edge`).
4. **Trạng thái mặc định:** Câu hỏi AI mới tạo luôn để `status="nhap"` để giảng viên duyệt qua **Duyệt nhanh Nháp (Quick Triage)**; không tự ý đặt `da_duyet` hàng loạt.

## 2. Bốn Workflow chuẩn trên MCP

### Workflow A — Khởi tạo Cấu trúc & Nạp Phạm vi Giáo trình (Scope Ingestion)
1. `list_tree(include_scope=true)` → kiểm tra học phần, giáo trình, chương và `scope` hiện có.
2. Nếu thiếu cấu trúc: `create_course` / `create_textbook` / `link_textbook` / `create_chapter` (hoặc `import_chapters` với `dry_run=true → false`).
3. Trích xuất từ giáo trình từng bài: `jlpt_level`, `grammar_points`, `vocab_whitelist`, `kanji_list`, `forbidden_patterns`, `notes`.
4. Gọi `import_chapter_scopes(textbook_id, items, dry_run=true)` kiểm tra khớp mã bài, sau đó `dry_run=false` (hoặc dùng `set_chapter_scope` cho từng bài lẻ).

### Workflow B — Sinh Ngân hàng Câu hỏi Chuẩn JLPT
1. **Lấy ngữ cảnh bắt buộc:** Gọi `get_chapter_context(chapter_id, sample_limit=5)` (đọc `scope`, `cumulative_scope` lũy tiến, câu mẫu `samples`) và `list_tasks()`.
2. **Soạn câu đúng chuẩn:** Không dùng thuật ngữ ngôn ngữ học (`主語`, `目的語`, `反対語`...), không dùng đại từ mơ hồ (`私`, `彼`, `彼女`, `筆者`...), câu `DT` dùng đúng 1 cụm `___`, Kanji ngoài `cumulative_scope` phải gắn furigana `{漢字|かな}` hoặc viết hiragana; **tuyệt đối không dùng dấu cách tách từ (`　` full-width hay space thường) giữa các chữ tiếng Nhật** để tránh TTS đọc khựng và lỗi ô vuông Word.
3. **Kiểm tra trước khi ghi:** Gọi `check_duplicates(items)` cho cả lô → đảm bảo `status == "mới"`, `violations == []`, xử lý hết `warnings`.
4. **Ghi vào ngân hàng:**
   - Tạo từng câu / câu có ảnh: `create_question(..., status="nhap")`.
   - **Với câu nghe (`nghe-*`):** KHÔNG truyền `audio_script` vào `create_question`; phải dùng `textts_create_audio` với `engine="aivis"` và cấu hình đầy đủ `roles` (bắt buộc có `[0]` `ぎんが` `38453056` dẫn tình huống/câu hỏi; nhân vật luân phiên theo vai: nữ trẻ/mặc định `まい` `1431611904` hoặc `花音` `1325133120`, nữ trưởng thành/vai mẹ `かなえ` `1238228481`, nam `にせ` `1937616896` hoặc `阿井田 茂` `1310138976`) + `level`, sau đó dùng `attach_audio` gắn file `.mp3` vào câu hỏi (dùng `target="passage"` nếu nhiều câu chung đoạn văn).
   - Nhập hàng loạt từ file/CSV: `import_questions(textbook_id, file_path|content, dry_run=true → false)`.

### Workflow C — Kiểm định & Làm sạch Ngân hàng
1. `bank_stats()` + `difficulty_report()` để xem phân bổ và độ khó thực tế.
2. `backup_bank(out_dir=..., dry_run=true → false)` trước khi gộp/sửa lớn.
3. `find_duplicates()` + `find_similar()` → `merge_duplicates(..., dry_run=true → false, confirm=true)`.
4. `classify_tasks(dry_run=true → false)` / `add_task_type` / `update_question(..., dry_run=true → false, confirm=true)`.

### Workflow D — Lắp ráp & Xuất Đề thi Đa phần
1. `list_tree()`, `list_tasks()`, `list_templates()`, `bank_stats()`.
2. Gọi `create_exam(exam_name, course, duration, blueprint=[...], prefer_unused=true, dry_run=true)` (mỗi phần trong `blueprint` có `title`, `qtype`, `tasks`, `chapter_ids`, `num_questions` và/hoặc `num_passages`). Hoặc dùng `preview_exam(sections)` để tùy biến sâu.
3. Sau khi thầy xác nhận bản xem trước, gọi `create_exam` / `export_exam` với `dry_run=false, confirm=true, out_dir=...` để xuất `.zip`.
4. **Tự động xử lý trường hợp biên & Đóng gói đi in sau QC (làm trước rồi báo cáo):**
   - **Kanji vượt cấp / thiếu furigana:** Nếu phát hiện kanji chưa đúng trình độ hoặc thiếu furigana (theo `cumulative_scope` / `require_ruby_sync=True`, trừ phần từ đang được hỏi), chủ động gắn `{漢字|かな}` hoặc chuyển về hiragana phù hợp, kiểm tra lại và báo cáo danh sách câu đã sửa.
   - **Thiếu điểm từng câu:** Nếu câu hỏi hoặc phần thi chưa có điểm từng câu, tự động phân bổ điểm hợp lý theo cấu trúc phần thi/thang điểm chuẩn và báo cáo bảng điểm đã gán.
   - **Hậu kiểm & đóng gói đi in sau QC:** Khi QC xong bộ đề, tự động gom toàn bộ tài liệu in ấn (đề, đáp án, phiếu trả lời, file nghe nếu có) vào **1 file `.zip` duy nhất** sẵn sàng mang đi in, đồng thời xuất **file PDF tem dán bì thư** phân chia theo từng học phần (tem cho **Đề thi** và tem cho **Đáp án**) để thầy in tem, rồi báo cáo đường dẫn các file kết quả.

### Workflow E — Tạo & Quản lý Đề nghe / Bài nghe JLPT trực tiếp bằng `textts` MCP (`v2.0.0`)
1. **Kiểm tra & tự bật AivisSpeech:** Gọi `textts_status()` (tự khởi động textts API và AivisSpeech Engine nếu đã cài trên máy).
2. **Chọn & quản lý giọng / nhân vật:**
   - Tìm giọng hợp vai: `textts_find_voices(query)` hoặc `textts_list_voices()`. Cập nhật ghi chú/gắn sao `★`: `textts_update_voice_note(...)`.
   - Nhân vật cố định giáo trình: `textts_list_characters()`, `textts_save_character(...)`, `textts_delete_character(name)`.
3. **Kiểm định kịch bản trước khi tạo audio (JLPT Quality Gate):**
   - Kịch bản hỗ trợ cả hai cú pháp furigana `漢字{かな}` và `{漢字|かな}` (chuẩn QBank).
   - Luôn gọi `textts_check_script(script, level="N5"|"N4"|...)` để kiểm tra cú pháp, lọc thuật ngữ ngôn ngữ học cấm (`主語`, `目的語`, `反対語`…), kiểm tra nhất quán cách đọc và độ dài câu theo trình độ trước khi tổng hợp.
4. **Tạo đề nghe / bài nghe (kèm hậu kiểm `auto_qc`):**
   - **Đề thi nghe JLPT hoàn chỉnh:** dùng `textts_create_exam(title, mondai=[...], level, roles, bell=true, auto_qc=true)` — tự đánh số câu (`1番`, `2番`...), chèn chuông báo đầu/cuối, đọc hướng dẫn Mondai, hội thoại, lặp câu hỏi, khoảng lặng suy nghĩ và xuất MP3 + SRT + timeline + phiếu đề & đáp án HTML có furigana. *(Lưu ý: nếu phiên MCP chưa reload đủ 21 tools mới và thiếu `textts_create_exam`, có thể reload `textts` MCP hoặc gọi trực tiếp `POST http://127.0.0.1:8000/api/v1/exam`.)*
   - **Bài học / Hội thoại đơn:** dùng `textts_create_lesson(...)`, `textts_create_audio(..., auto_qc=true)`, hoặc `textts_assemble(...)` để ghép tự do.
5. **Kiểm tra phát âm & Từ điển đọc chữ Hán:**
   - Khi bật `auto_qc=true` (hoặc gọi riêng `textts_check_audio(script, roles)`), nếu phát hiện câu đọc lệch (`score < 0.9`), thêm chú âm `漢字{かな}` / `{漢字|かな}` hoặc lưu cố định bằng `textts_add_reading(word, reading, accent?)` rồi tạo lại.
   - Xem từ điển hiện có: `textts_list_readings()`.
6. **Quản lý thư viện bài nghe đã tạo (`output/`):**
   - `textts_list_outputs(query?)` → xem danh sách bài nghe/đề thi đã xuất.
   - `textts_get_output(name)` → xem chi tiết file và timeline.
   - `textts_rename_output(name, new_name)` / `textts_delete_output(name)` → đổi tên hoặc xóa bài nghe cũ.

## 3. Programmatic Tool Calling (PTC) trên Antigravity (Bắt buộc)

Mọi tác vụ ra đề, tạo câu hỏi, tạo bài nghe/đề nghe, nạp scope, kiểm định ngân hàng hoặc xuất đề trên QBank và `textts` **bắt buộc dùng PTC** (viết script Python chạy qua `run_command`, hoặc kết hợp `run_workflow` để fan-out kiểm định song song) thay vì gọi lặp lại từng MCP tool rời rạc:

1. **Import client & Assessment Platform dùng chung** (ưu tiên đường dẫn ngân hàng chính OneDrive `C:\Users\miyag\OneDrive - qnu.edu.vn\ADM\1 Nhật Bản học\QBank`, hoặc `D:\AI\qbank\qbank` và `d:\AI\ttts\textts\ai_tools`; không gọi trực tiếp `qbank.db` gốc):
   - **Tạo câu & ghi lô (`ptc_client` + `semantic_dedup`):** trước khi ghi, chạy `auto_fix_safe()` → `audit_question_rules()` → `balance_batch_answers()` → `check_duplicates()` / `SemanticDedupStore.find_duplicates(threshold=0.92)` → `create_questions_batch(..., status="nhap")`.
   - **Kiểm định ngân hàng (`audit_bank_delta` + `quality_score` + `exam_psychometrics`):** dùng `audit_bank_delta(qb, snapshot_path)` (bỏ qua câu `da_duyet` không đổi), `audit_bank(qb, only_score_below=75)` / `score_question()` (có Hard Gating Veto `<= 55`), và **Blind-Solve Audit** (`prepare_blind_solve_batch` + `evaluate_blind_solve_results` trong `exam_psychometrics.py`); kết hợp `AssessmentAnalytics` (`ingest_qr_session` từ phòng thi QR) và `precheck_qr_session`.
   - **Lắp ráp đề chuẩn khảo thí (`exam_psychometrics`):** dùng `detect_enemy_items()` (chặn lộ chữ Hán/cách đọc chéo giữa các câu trong đề) và `assemble_exam_blueprint()` (lắp ráp theo ma trận độ khó Rasch/Bloom, độ phủ chương, giới hạn `used_count`).
   - **Bài nghe & Đề nghe (`ptc_listening_bridge` + `TexttsClient`):** dùng `validate_listening_item()`, `create_listening_batch(..., check_duplicates=True, auto_qc=True, auto_heal=True)` (tự chuyển `{漢字|かな}` ↔ `漢字{かな}`, `engine="aivis"`, kiểm tra pre-flight & kiểm trùng trước khi tổng hợp MP3, tự động `auto_heal_readings` khi phát hiện từ đọc lệch), `export_listening_exam()` và `auto_heal_readings()`.
   - **Nạp phạm vi từ PDF (`ptc_scope_ingest`):** dùng `extract_pdf_pages()` + `ingest_chapter_scopes(dry_run=True → false)`.
   - **Đồng bộ OneDrive:** sửa code PTC ở Git repo xong chạy `python D:\AI\qbank\qbank\tools\sync_ptc.py`.
2. **Tuân thủ tuyệt đối chốt an toàn:** Mọi script PTC vẫn giữ `dry_run=True` mặc định khi ghi/cập nhật/xuất đề hàng loạt, câu mới tạo luôn ở `status="nhap"`, và TTS luôn dùng `engine="aivis"`.

- **Lưu ý PTC (cập nhật):** `infer_course_code(textbook_code, chapter_code)` suy luận chính xác học phần `TN1..TN5` theo lộ trình cho từng chương; `audit_question_rules(q, require_ruby_sync=True)` (bắt buộc với TN1–TN3) quét toàn bộ kanji chưa gắn furigana ở `content`/`passage`/`options` (miễn từ đang hỏi trong `<u>...</u>`, `「...」`, `【...】` của `kanji-doc`/`kanji-viet`) và chặn cả 21 cụm cấm (`なぜですか`, `違いは何ですか`, `説明しなさい`...); dùng `balance_batch_answers(items, lock_tasks=("np-sapxep",))` nếu lời giải ghi theo chữ cái; mỗi kết quả trong `created` và `errors` của `create_questions_batch` đều có trường `index` (đúng thứ tự đầu vào) — luôn ghép theo `index`, không ghép theo vị trí.

