---
name: dep-loan
description: >-
  Use when the user invokes dep-loan (/dep-loan), or when con-do hands over
  after a review round, to save full project state (Plan Lock R1..Rn, review
  results, decisions, progress, next steps) into a HANDOFF_<project>.md file,
  or to read that HANDOFF file when resuming in a new session.
---

# dep-loan — Lưu trạng thái project để session sau làm tiếp

**Mục tiêu:** Cuối phiên làm việc, chụp lại đầy đủ những gì session sau cần để tiếp tục mà không phải hỏi lại hay làm lại. File `HANDOFF` là nơi lưu **DUY NHẤT**; không ghi thêm vào bộ nhớ ngoài.

## Quy trình lưu trạng thái

### 1. Xác định project
Lấy tên project từ ngữ cảnh hội thoại. Nếu mơ hồ hoặc có nhiều project, hỏi bằng `ask_question` (đặt option đề xuất lên đầu, gắn `(Đề xuất)`).
- Nếu đã có file `HANDOFF_<ten-project>.md` trong workspace, dùng `read_file` đọc trước để cập nhật thay vì ghi đè mất dữ liệu cũ.

### 2. Thu thập toàn bộ trạng thái từ phiên hiện tại
Rà lại cả cuộc hội thoại, file đã tạo/sửa, artifact, kết quả tool. Ghi đủ các mục:
- **Mục tiêu & phạm vi của project** (làm gì, không làm gì).
- **Bản chốt (`R1`…`Rn`) nguyên văn** từ `plan-care`, nếu có.
- **Kết quả kiểm từ `con-do`**, nếu có: số `R` đạt/tổng, lỗi đã sửa, lỗi còn tồn (nêu rõ, không che giấu).
- **Quyết định đã chốt và lý do ngắn** (kể cả option người dùng đã chọn/loại).
- **Yêu cầu & quy tắc bắt buộc:** định dạng, font, mẫu, phong cách, quy chuẩn (`GEMINI.md`), điều người dùng đã dặn.
- **Đã làm xong:** danh sách sản phẩm, tên file, đường dẫn `file:///...` hoặc link artifact, phiên bản, vị trí lưu.
- **Đang làm dở:** phần nào, dừng ở đâu, còn thiếu gì.
- **Việc cần làm tiếp:** danh sách có thứ tự ưu tiên; **bước đầu tiên session sau nên làm**.
- **Câu hỏi / điểm chưa chốt** cần người dùng quyết định.
- **Lỗi đã gặp & cách sửa**, bẫy cần tránh.
- **Nguồn/tài liệu tham chiếu** (không bịa nguồn; thiếu thì ghi `[CẦN NGUỒN]`).
- **Thông tin kỹ thuật** (nếu là code/app): stack, cấu trúc file, tên biến môi trường cần có (**KHÔNG** lưu mật khẩu, khóa API), lệnh chạy/deploy.

*Chỉ ghi điều có thật trong phiên; không suy đoán, không bịa. Điều chưa chắc ghi rõ là `"chưa xác nhận"`.*

### 3. Lưu vào file HANDOFF (nơi lưu duy nhất)
- Tạo hoặc cập nhật `HANDOFF_<ten-project>.md` bằng `write_file` / `edit_file` theo cấu trúc ở bước 2; đầu file ghi ngày giờ và số phiên bản.
- Khi cập nhật file có sẵn: **đọc trước**, bồi thêm nội dung mới và đánh dấu mục đã lỗi thời, **không xóa nội dung cũ**.
- Trả link clickable `[HANDOFF_<ten-project>.md](file:///...)` cho người dùng. Nếu người dùng muốn, tạo thêm Google Doc (qua skill `gdocs`) thay vì chỉ lưu file.
- **Tuyệt đối không lưu:** mật khẩu, khóa API, số tài khoản/thẻ, giấy tờ tùy thân.

### 4. Xác nhận ngắn
Báo 1–2 câu: đã lưu gì, ở đâu (tên file + link), và bước đầu tiên của session sau.

---

## Chế độ tiếp tục (khi bắt đầu session mới)

Nếu người dùng nói `"tiếp tục project X"` hoặc gọi `dep-loan` ở đầu phiên:
1. Dùng `read_file` đọc file `HANDOFF_<ten-project>.md` của project.
2. Tóm tắt trạng thái trong 2–3 dòng.
3. Nếu có **Bản chốt** trong `HANDOFF`, nói rõ đó là Bản chốt đã duyệt.
4. Dùng `ask_question` đề xuất làm ngay bước tiếp theo trong danh sách (option đề xuất đứng đầu).

## Lưu ý
- Trả lời ngắn gọn; phần chi tiết nằm trong file `HANDOFF`, không in lại toàn bộ trong chat.
- Không xóa/ghi đè nội dung cũ khi chưa đọc; cập nhật theo kiểu bồi thêm và đánh dấu mục đã lỗi thời.
