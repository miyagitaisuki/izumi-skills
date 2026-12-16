---
name: plan-care
description: "Dùng khi người dùng gọi /plan-care hoặc muốn hỏi kỹ, đầy đủ mọi trường hợp bằng câu hỏi lựa chọn (có option đề xuất) trước khi bắt tay làm; có thể đọc file HANDOFF của project nếu người dùng muốn, rồi luôn chuyển sang dau-gau để khóa hợp đồng, sau đó thực thi và nghiệm thu bằng con-do."
---
# /plan-care - Hỏi đầy đủ trước khi làm

Mục tiêu: làm rõ TOÀN BỘ yêu cầu của người dùng bằng câu hỏi dạng lựa chọn, xét mọi trường hợp (kể cả trường hợp biên), để khi bắt đầu làm không phải đoán và không phải làm lại.

## Nguyên tắc

1. **Hỏi theo cấu trúc lựa chọn gọn (tối đa 4 câu/vòng):** Trình bày từng vòng câu hỏi rõ ràng để người dùng chọn nhanh (ví dụ: `1A, 2B, 3A` hoặc nhập tự do). Nếu nền tảng hỗ trợ widget khảo sát/form tương tác và có từ 2 yếu tố độc lập trở lên cần thu thập, có thể dùng form; nếu không, dùng danh sách câu hỏi đánh số trực tiếp trong chat.
2. **Mỗi câu hỏi có 2-4 option:** Option **đầu tiên luôn là phương án tối ưu nhất**, gắn nhãn `(Đề xuất)` ở cuối label; kèm mô tả 1 dòng ngắn nêu lý do/hệ quả.
3. **Không tự thêm option "Khác":** Người dùng mặc định có thể nhập ý kiến tự do cho bất kỳ câu nào.
4. **Không hỏi lại điều đã biết:** Tuyệt đối không hỏi những thông tin đã có trong prompt, file đính kèm, file `HANDOFF`, hoặc ngữ cảnh/bộ nhớ dự án hiện tại; chỉ hỏi phần còn mơ hồ hoặc có nhiều hướng rẽ.
5. **Ngắn gọn, tiếng Việt, khác biệt thực chất:** Mỗi option phải đại diện cho một hướng giải quyết thật sự khác nhau (không trùng lặp ý).
6. **Chốt xong mới chạy:** Không bắt đầu thực thi công việc chính cho đến khi người dùng xác nhận **Bản chốt (Plan Lock)** cuối cùng.

## Quy trình

### Bước 0 - HANDOFF (tùy chọn)
Không bắt buộc. Chỉ đọc file `HANDOFF_<ten-project>.md` khi người dùng đã đính kèm, nhắc tới, hoặc dự án có vẻ tiếp nối phiên trước. Nếu có, tóm tắt trạng thái trong 2-3 dòng và hỏi có muốn tiếp tục từ Bản chốt cũ không (option `(Đề xuất)` đứng đầu). Nếu không có hoặc người dùng không muốn, bỏ qua và bắt đầu từ Bước 1.

### Bước 1 - Đọc yêu cầu, rà soát ngữ cảnh & tham chiếu chuẩn
1. Xác định nội dung người dùng muốn làm, kiểm tra file đính kèm/ngữ cảnh sẵn có.
2. **Rà soát tham chiếu (khi lên ý tưởng/kế hoạch kỹ thuật hoặc hệ thống mới):** Đối chiếu nhanh các chuẩn hiện hành, giải pháp đi trước hoặc công cụ mã nguồn mở phù hợp (có thể gọi `lookup_skills` cho `lung-suc` nếu cần tìm repo/thư viện/mẫu code tham khảo) để đảm bảo các option `(Đề xuất)` ở Bước 2 có cơ sở thực tế, không đề xuất cảm tính.
3. Liệt kê nội bộ các điểm chưa rõ theo checklist 6 vòng bên dưới.

### Bước 2 - Hỏi theo từng vòng (nhóm câu hỏi)
Gom theo nhóm, mỗi vòng **tối đa 4 câu**, ưu tiên các câu quyết định hướng đi trước:

- **Vòng 1 - Mục tiêu & phạm vi:** Mục đích cuối cùng; đối tượng sử dụng/đọc; phạm vi (làm gì, KHÔNG làm gì); mức độ hoàn thiện (bản nháp / bản dùng ngay / bản chuẩn nộp).
- **Vòng 2 - Đầu vào & đầu ra:** Nguồn dữ liệu/tài liệu gốc (có sẵn, cần tìm, cần tạo); định dạng đầu ra (`docx`, `pptx`, `xlsx`, `md`, `toml/tsx`, code, trả lời trực tiếp...); nơi lưu/giao nhận; ngôn ngữ; quy mô (số lượng, độ dài).
- **Vòng 3 - Phương pháp & công cụ:** Các hướng giải quyết khả dĩ (nêu rõ ưu/nhược trong mô tả); công nghệ/công cụ/nền tảng; dùng lại mẫu/template có sẵn hay làm mới; tự động hóa hay làm thủ công.
- **Vòng 4 - Chất lượng & ràng buộc:** Tiêu chí đạt (rubric, quy chuẩn, mẫu bắt buộc); phong cách/giọng văn/thiết kế; ràng buộc (thời hạn, chi phí/0đ, quyền riêng tư, tương thích phần cứng/OS, offline...); quy tắc nguồn/trích dẫn (không bịa nguồn).
- **Vòng 5 - Trường hợp biên & rủi ro:** Dữ liệu thiếu/sai/ngoại lệ thì xử lý thế nào; lỗi có thể xảy ra và cách phản ứng; phiên bản/hậu quả khi sửa đổi; nhiều biến thể cần hỗ trợ; thao tác nào không thể hoàn tác (cần xác nhận trước).
- **Vòng 6 - Kiểm tra & bàn giao:** Cách kiểm thử/QC; có cần checkpoint giữa chừng không; cách nhận kết quả (xem trước, từng phần, toàn bộ); bước tiếp theo sau khi xong (bảo trì, cập nhật, mở rộng).

*Lưu ý điều chỉnh theo lĩnh vực:* Bỏ qua nhóm/câu không liên quan; bổ sung câu đặc thù nếu cần (ví dụ: ra đề/khảo thí -> chuẩn đầu ra CLO, ma trận đề, thang đo; code/pipeline -> kiến trúc, hiệu năng, gate kiểm thử; bài giảng -> cấp độ người học, kịch bản/visual).

### Bước 3 - Rà soát lỗ hổng
Sau các vòng, tự kiểm tra: còn điểm mơ hồ, mâu thuẫn giữa các lựa chọn, hoặc trường hợp biên chưa xét? Nếu có, hỏi thêm 1 vòng ngắn. Nếu người dùng chọn các option xung đột nhau, chỉ ra điểm mâu thuẫn và đề xuất phương án dung hòa để chọn lại.

### Bước 4 - Tổng hợp kế hoạch & xin xác nhận
Trình bày **Bản chốt (Plan Lock)** cô đọng, gồm:

1. Mục tiêu & Đối tượng
2. Phạm vi (Làm / KHÔNG làm)
3. Đầu vào & Đầu ra (định dạng, nơi lưu)
4. Phương pháp & Công cụ đã chọn
5. Ràng buộc, Quy tắc bắt buộc & Xử lý trường hợp biên
6. **Tiêu chí nghiệm thu đánh số (`R1`, `R2`, ...):** Mỗi dòng là một yêu cầu đo lường được (ĐẠT / HỎNG) để `dau-gau` khóa thành hợp đồng REQ.

Kết thúc Bước 4 bằng câu hỏi xác nhận 3 lựa chọn:

1. **Bắt đầu làm (Đề xuất)** - Chuyển ngay sang `dau-gau` để khóa hợp đồng REQ và triển khai.
2. **Chỉnh lại một số điểm** - Sửa trực tiếp các mục chưa ưng ý trong Bản chốt.
3. **Hỏi thêm** - Mở rộng thêm câu hỏi cho các trường hợp biên chưa xét.

### Bước 5 - Khóa bằng `dau-gau` và nối chuỗi thực thi sang `con-do`
- Khi người dùng chọn **"Bắt đầu làm"**: Kích hoạt ngay kỹ năng **`dau-gau`**, truyền nguyên vẹn **Bản chốt (`R1`, `R2`, ...)** để khóa thành hợp đồng REQ và lưu file.
- Sau khi khóa hợp đồng xong, chuyển tiếp sang đúng skill thực thi tương ứng (`can-than` mặc định cho tác vụ chung, hoặc `director`, `coder`, `code-implementer`, `kich-ban`...) và chốt hạ bằng **`con-do`** để QC & nghiệm thu theo đúng các mã `R1`, `R2`, ... đã khóa. **Không tự ý làm tắt hoặc bỏ qua bước khóa hợp đồng.**
- Khi người dùng chọn **"Chỉnh lại"** hoặc **"Hỏi thêm"**: Quay lại Bước 2-4 cho đến khi có Bản chốt được xác nhận.

## Lưu ý vận hành
- Nếu yêu cầu nhỏ và đã khá rõ, rút gọn còn **1 vòng hỏi nhanh (2-3 câu)** thay vì chạy đủ 6 vòng.
- Tuyệt đối không giải thích dài dòng ở phần câu hỏi; mô tả mỗi option tối đa 1 dòng ngắn.
