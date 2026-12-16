---
name: can-than
description: >-
  Use when the user invokes can-than (/can-than) or after plan-care has locked
  a plan, to execute strictly according to the approved Plan Lock (R1, R2, ...)
  without adding out-of-scope work or skipping steps, followed by a mandatory
  final QC pass before delivery.
---

# can-than — Làm đúng kế hoạch đã chốt, rồi QC

**Mục tiêu:** Thực thi ĐÚNG những gì đã chốt ở `plan-care` (không tự thêm, không bỏ sót), sau đó kiểm thử lại kết quả so với yêu cầu trước khi bàn giao.

## Bước 0 — Lấy Bản chốt & Hợp đồng `dau-gau`

Tìm **Hợp đồng `contracts/HD-*.md`** từ `dau-gau` và **Bản chốt (Plan Lock)** từ `plan-care` trong hội thoại (hoặc trong file `HANDOFF` nếu đang tiếp nối phiên).
- Nếu chưa có hoặc thiếu thông tin quan trọng (mục tiêu, đầu ra, tiêu chí nghiệm thu `R1, R2, ...` / `REQ-01, ...`), **dừng lại** và dùng `ask_question` hỏi người dùng có muốn chạy `plan-care` → `dau-gau` trước không (option đầu tiên là đề xuất: `Chạy plan-care để chốt yêu cầu (Đề xuất)`).
- **Tuyệt đối không tự đoán yêu cầu.**

## Bước 1 — Lập checklist yêu cầu

Tách Bản chốt thành checklist đánh số (`R1`, `R2`, …), mỗi dòng gồm: **yêu cầu + cách kiểm đạt/không đạt**.
- Bao gồm cả: phạm vi **KHÔNG làm**, quy tắc bắt buộc (ví dụ `GEMINI.md` / rules), định dạng/mẫu chuẩn, và trường hợp biên đã chốt.
- Với tác vụ lớn hoặc nhiều bước, ghi checklist này thành một file artifact hoặc note theo dõi để đối chiếu xuyên suốt quá trình làm.

## Bước 2 — Thực thi thận trọng

- Làm theo đúng thứ tự và phương pháp đã chốt; nội dung cần nguồn thì dùng nguồn thật (đọc file, tìm kiếm thực tế), **không bịa** (thiếu thì ghi rõ `[CẦN NGUỒN]`).
- Việc lớn: làm theo từng giai đoạn, có checkpoint báo cáo giữa chừng nếu Bản chốt yêu cầu.
- File người dùng gửi là bản gốc: làm trên bản sao hoặc cẩn trọng không ghi đè phá hỏng bản gốc khi chưa được phép.
- Gặp tình huống nhỏ chưa được chốt: dùng phương án đề xuất hợp lý nhất và ghi chú lại để báo cuối; nếu là việc **không thể hoàn tác** (xóa dữ liệu, sửa hàng loạt, đẩy lên hệ thống ngoài) hoặc **đổi hướng đáng kể** thì dừng lại và hỏi bằng `ask_question` (đặt phương án đề xuất lên đầu).
- **Không làm thêm ngoài phạm vi.** Muốn thêm điều gì hay ho thì chỉ đề xuất ở cuối báo cáo, không tự ý làm.

## Bước 3 — QC cuối cùng (bắt buộc)

Trước khi giao, kiểm thử lại toàn bộ kết quả so với lệnh và Bản chốt:

1. **Đối chiếu từng yêu cầu (`R1`, `R2`, …):** Đánh dấu `ĐẠT` / `CHƯA ĐẠT` / `LỆCH`, kèm **bằng chứng cụ thể** (đã mở file xem dòng nào, đã chạy lệnh/test gì, đếm được bao nhiêu mục, đối chiếu mẫu nào). Không đánh dấu `ĐẠT` khi chưa thực sự kiểm tra.
2. **Quét thiếu & thừa:** Có yêu cầu nào bị bỏ sót? Có nội dung nào làm dư ngoài phạm vi?
3. **Kiểm tra trường hợp biên** đã chốt ở `plan-care`.
4. **Kiểm chứng sự thật:** Số liệu, trích dẫn, nguồn, tên riêng; chính tả, định dạng, font/encoding (Unicode, furigana/ruby...) theo quy định.
5. **Nghiệm thu độc lập bằng `con-do`:** Với việc quan trọng, chạm code hoặc có hợp đồng `contracts/HD-*.md`, **BẮT BUỘC gọi `lookup_skills` cho `con-do`** để kiểm tra độc lập kết quả theo hợp đồng `HD-*` / checklist `R1, R2, ...`, tránh tự chấm bài mình.

- Nếu có mục `CHƯA ĐẠT` / `LỆCH` → sửa rồi QC lại đúng mục đó (tối đa 2 vòng). Nếu vẫn còn tồn đọng sau 2 vòng, báo rõ cho người dùng, **không che giấu**.

## Bước 4 — Bàn giao

Báo cáo ngắn gọn, súc tích:
- **Kết quả:** Kèm link clickable `file:///...` tới các file đã tạo/sửa hoặc link Artifact.
- **Bảng QC tóm tắt:** Số yêu cầu đạt / tổng số (kèm bảng `R1, R2, ...` ngắn gọn).
- **Các điểm đã tự chọn theo phương án đề xuất** (nếu có).
- **Điều còn tồn đọng / đề xuất mở rộng** (nếu có).
- **1 bước tiếp theo đề xuất:** Nếu project còn tiếp tục ở phiên sau, gợi ý thầy chạy skill `dep-loan` (hoặc tạo file `HANDOFF`).

## Lưu ý
- Trả lời ngắn gọn; chi tiết dài đưa vào file/artifact hoặc bảng QC.
- Không đánh dấu `ĐẠT` khi chưa thực sự kiểm chứng.
