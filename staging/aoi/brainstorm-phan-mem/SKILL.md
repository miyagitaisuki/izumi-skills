---
name: brainstorm-phan-mem
description: Biến một ý tưởng phần mềm còn mơ hồ thành nhiều phương án phát triển rõ ràng, có chiều sâu kỹ thuật, bao quát trường hợp biên (edge cases) và xuất ra tài liệu Markdown (.md) hoàn chỉnh để sẵn sàng triển khai. Sử dụng khi người dùng muốn brainstorm ý tưởng làm app, web, CLI tool, extension, bot, API, pipeline tự động hóa hoặc tính năng mới, cần hỏi đào sâu yêu cầu (iterative discovery), phản biện kiến trúc/rủi ro, hoặc đóng gói phương án thiết kế phần mềm thành file .md.
version: 1.0.0
metadata:
  hermes:
    tags: ["brainstorm", "product", "ideation", "planning", "edge-cases"]
    related_skills: ["code-implementer", "spike"]
---
# Brainstorm Phần Mềm

Kỹ năng hỗ trợ biến một ý tưởng phần mềm còn mơ hồ thành nhiều phương án phát triển rõ ràng, có chiều sâu kỹ thuật, bao quát trường hợp biên và xuất ra tài liệu Markdown (`.md`) hoàn chỉnh để sẵn sàng triển khai.

## Khi nào sử dụng

- Người dùng có ý tưởng làm app, web, CLI tool, extension, bot, API, hoặc tính năng mới nhưng chưa rõ cách đi.
- Người dùng muốn brainstorm nhiều hướng phát triển khác nhau kèm đánh giá thực tế về kỹ thuật, rủi ro và độ khả thi.
- Người dùng cần người phản biện để đào sâu yêu cầu, lật ra các giả định ẩn và trường hợp biên (edge cases) trước khi bắt tay vào code.
- Người dùng muốn đóng gói kết quả brainstorm thành file `.md` để lưu trữ hoặc làm đầu vào cho bước thiết kế và lập trình.

## Quy trình thực hiện

Thực hiện tuần tự theo 3 giai đoạn. Không nhảy cóc sang viết tài liệu cuối cùng khi ý tưởng gốc vẫn còn nhiều điểm mơ hồ, trừ khi người dùng chủ động yêu cầu bỏ qua bước hỏi.

### Giai đoạn 1: Hỏi đào sâu để hiểu rõ ý tưởng (Iterative Discovery)

1. Đọc kỹ mô tả ban đầu của người dùng và tóm tắt nhanh trong 1-3 dòng những gì đã nắm được.
2. Đặt từ 3 đến 5 câu hỏi ngắn gọn, tập trung, có đánh số cho mỗi lượt để người dùng dễ trả lời nhanh.
3. Lặp lại cho đến khi nắm vững 4 nhóm thông tin cốt lõi: Bài toán & người dùng; Luồng chính (Happy Path); Ràng buộc kỹ thuật & nguồn lực; Trường hợp biên & tình huống lỗi.
4. Sau mỗi lượt trả lời, cập nhật ngắn gọn các điểm vừa làm rõ, chỉ ra giả định ẩn nếu thấy, rồi hỏi tiếp điểm còn mờ.
5. Chỉ chuyển sang Giai đoạn 2 khi đã hiểu rõ bài toán hoặc người dùng yêu cầu bung ý tưởng ngay.

### Giai đoạn 2: Khơi gợi sáng tạo và Đánh giá thực tế

Mở rộng thành **3 đến 5 hướng phát triển thực sự khác biệt** về kiến trúc, trải nghiệm hoặc chiến lược triển khai. Với mỗi hướng trình bày:
- **Tên hướng và ý tưởng cốt lõi**
- **Mở rộng sáng tạo**
- **Kiến trúc và công nghệ đề xuất**
- **Đánh giá thực tế** (Ưu/nhược điểm, độ phức tạp Thấp/Trung bình/Cao, rủi ro lớn nhất, chi phí bảo trì)
- **Xử lý trường hợp biên đặc thù**
- **Phạm vi thử nghiệm đầu tiên (MVP / Spike)**

Cuối Giai đoạn 2 luôn bổ sung: **Bảng so sánh nhanh**, **Đề xuất lựa chọn**, và **Điểm dừng tương tác**.

### Giai đoạn 3: Đóng gói và Xuất file Markdown (`.md`)

Xuất file `.md` hoàn chỉnh với 6 mục chuẩn:
1. Tóm tắt bài toán và Mục tiêu
2. Yêu cầu cốt lõi và Ràng buộc kỹ thuật
3. Các hướng phát triển đã Brainstorm (kèm bảng so sánh)
4. Hướng đề xuất / Hướng đã chốt và Kiến trúc sơ bộ
5. Danh sách Trường hợp biên và Rủi ro (Bảng: Nhóm | Trường hợp biên / Rủi ro | Mức độ | Cách xử lý)
6. Lộ trình triển khai tiếp theo (Spike → MVP → Mở rộng)
