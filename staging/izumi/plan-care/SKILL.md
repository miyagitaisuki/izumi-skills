---
name: plan-care
description: >-
  Use when the user invokes plan-care (/plan-care) or wants the agent to ask
  thorough, structured multiple-choice questions (with recommended options)
  covering all scenarios and edge cases before starting work. Optionally reads
  the project HANDOFF file if requested, locks the plan (R1, R2, ...), and
  hands off to the can-than skill once confirmed.
---

# plan-care — Hỏi đầy đủ trước khi làm

**Mục tiêu:** Làm rõ TOÀN BỘ yêu cầu của người dùng bằng câu hỏi dạng lựa chọn, xét mọi trường hợp (kể cả trường hợp biên), để khi bắt đầu làm không phải đoán và không phải làm lại.

## Nguyên tắc

1. Luôn dùng tool `ask_question` (tối đa 4 câu/lần gọi, gọi nhiều vòng nếu cần; dùng `is_multi_select: true` nếu câu hỏi cho phép chọn nhiều phương án). Nếu môi trường không hỗ trợ tool, hỏi bằng văn bản theo cùng định dạng. (Không dùng `ask_question` cho câu hỏi Có/Không quá đơn giản — hỏi trực tiếp bằng văn bản).
2. Mỗi câu hỏi có 2–4 option, **không tự đánh số thứ tự** (UI tự đánh số). Option đầu tiên là phương án đề xuất, gắn nhãn `(Đề xuất)` (hoặc `(Recommended)`). Kèm mô tả 1 dòng ngắn nêu lý do/hệ quả.
3. UI của `ask_question` luôn tự thêm lựa chọn `"Other"` để người dùng nhập tự do — **không tự thêm option `"Khác"`**.
4. Không hỏi lại điều đã có trong yêu cầu, file đính kèm, file `HANDOFF`, quy chuẩn dự án (`GEMINI.md` / rules), hoặc ngữ cảnh hội thoại; chỉ hỏi phần còn mơ hồ hoặc có nhiều hướng.
5. Câu hỏi ngắn gọn, tiếng Việt, mỗi option là một hướng thật sự khác nhau (không trùng lặp).
6. Không bắt đầu thực thi cho đến khi người dùng xác nhận **Bản chốt (Plan Lock)** cuối cùng.

## Quy trình

### Bước 0 — HANDOFF (tùy chọn)
Không bắt buộc. Chỉ đọc file `HANDOFF_<ten-project>.md` khi người dùng đã đính kèm, nhắc tới, hoặc dự án có dấu hiệu tiếp nối phiên trước. Nếu có, tóm tắt trạng thái trong 2–3 dòng và hỏi có muốn tiếp tục từ Bản chốt cũ không (option đề xuất đứng đầu). Nếu không có hoặc người dùng không muốn, bỏ qua và bắt đầu từ Bước 1.

### Bước 1 — Đọc yêu cầu và rà soát
Xác định nội dung người dùng muốn làm, kiểm tra file đính kèm, rule dự án (`GEMINI.md`) và ngữ cảnh có sẵn. Liệt kê nội bộ các điểm chưa rõ theo checklist ở Bước 2.

### Bước 2 — Hỏi theo từng vòng (nhóm câu hỏi)
Gom theo nhóm, mỗi vòng ≤ 4 câu qua `ask_question`, ưu tiên các câu quyết định hướng đi trước:

- **Vòng 1 – Mục tiêu & phạm vi:** mục đích cuối cùng; đối tượng dùng/đọc; phạm vi (làm gì, KHÔNG làm gì); mức độ hoàn thiện (bản nháp / bản dùng ngay / bản chuẩn nộp).
- **Vòng 2 – Đầu vào & đầu ra:** nguồn dữ liệu/tài liệu gốc (có sẵn, cần tìm, cần tạo); định dạng đầu ra (`docx`, `pptx`, `xlsx`, web, code, artifact, trả lời trong chat…); nơi lưu/giao nhận; ngôn ngữ; quy mô (số lượng, độ dài).
- **Vòng 3 – Phương pháp & công cụ:** các hướng giải quyết khả dĩ (nêu rõ ưu/nhược trong mô tả); công nghệ/công cụ/nền tảng; dùng lại mẫu/template có sẵn hay làm mới; tự động hóa hay làm thủ công.
- **Vòng 4 – Chất lượng & ràng buộc:** tiêu chí đạt (rubric, quy chuẩn, mẫu bắt buộc); phong cách/giọng văn/thiết kế; ràng buộc (thời hạn, chi phí/miễn phí, quyền riêng tư, tương thích Windows/Mac, offline…); nguồn/trích dẫn (không bịa nguồn).
- **Vòng 5 – Trường hợp biên & rủi ro:** dữ liệu thiếu/sai/ngoại lệ thì xử lý thế nào; lỗi có thể xảy ra và cách phản ứng; phiên bản/hậu quả khi sửa đổi; nhiều đối tượng/nhiều biến thể cần hỗ trợ; điều gì không thể hoàn tác (cần xác nhận trước).
- **Vòng 6 – Kiểm tra & bàn giao:** cách kiểm thử/QC; có cần checkpoint giữa chừng không; cách người dùng nhận kết quả (xem trước, từng phần, toàn bộ); bước tiếp theo sau khi xong (bảo trì, cập nhật, mở rộng).

*Lưu ý:* Bỏ qua nhóm/câu không liên quan tới yêu cầu cụ thể; thêm câu riêng của lĩnh vực nếu cần (ví dụ: ra đề → CLO, ma trận, mẫu M1/M2/M3; code → stack, deploy, bảo mật; nghiên cứu → phương pháp, nguồn, chuẩn trích dẫn).

### Bước 3 — Rà soát lỗ hổng
Sau các vòng, tự kiểm tra: còn điểm mơ hồ, mâu thuẫn giữa các lựa chọn, hoặc trường hợp chưa xét? Nếu có, hỏi thêm một vòng ngắn. Nếu người dùng chọn các option xung đột nhau, chỉ ra chỗ xung đột và hỏi lại.

### Bước 4 — Tổng hợp kế hoạch & xin xác nhận
Trình bày **Bản chốt (Plan Lock)** gọn, gồm:
- Mục tiêu
- Phạm vi (Làm / KHÔNG làm)
- Đầu vào / Đầu ra
- Phương pháp đã chọn
- Ràng buộc & quy tắc bắt buộc
- Cách xử lý trường hợp biên
- **Tiêu chí nghiệm thu đánh số (`R1`, `R2`, …):** mỗi dòng là một yêu cầu kiểm được đạt/không đạt, để `can-than` dùng làm checklist QC.

Sau đó hỏi xác nhận bằng `ask_question` với 3 lựa chọn:
- `Bắt đầu làm (Đề xuất)`
- `Chỉnh lại một số điểm`
- `Hỏi thêm`

### Bước 5 — Chuyển sang `can-than`
- Khi người dùng chọn **"Bắt đầu làm"**: kiểm tra và đọc file `SKILL.md` của skill `can-than` (nếu có trong hệ thống/workspace) rồi thực hiện đúng theo Bản chốt (`R1`, `R2`, …) và quy trình QC của `can-than`. Không tự ý bỏ qua bước kiểm tra sau khi làm. (Nếu skill `can-than` chưa được cài đặt, vẫn phải thực hiện từng bước thận trọng và đối chiếu đủ từng tiêu chí `R1`, `R2`, … trước khi báo cáo).
- Khi người dùng chọn **"Chỉnh lại một số điểm"** hoặc **"Hỏi thêm"**: quay lại Bước 2–4 cho đến khi có Bản chốt được xác nhận.

## Lưu ý
- Nếu yêu cầu rất nhỏ và rõ, rút gọn còn 1 vòng hỏi nhanh thay vì đủ 6 vòng.
- Không giải thích dài dòng; mô tả option tối đa 1 dòng.
