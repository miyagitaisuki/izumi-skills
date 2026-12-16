---
name: brainstorm-phan-mem
description: "Biến một ý tưởng phần mềm còn mơ hồ thành nhiều phương án phát triển rõ ràng, có chiều sâu kỹ thuật, bao quát trường hợp biên (edge cases) và xuất ra tài liệu Markdown (.md) hoàn chỉnh để sẵn sàng triển khai. Sử dụng khi người dùng muốn brainstorm ý tưởng làm app, web, CLI tool, extension, bot, API, pipeline tự động hóa hoặc tính năng mới, cần hỏi đào sâu yêu cầu (iterative discovery), phản biện kiến trúc/rủi ro, hoặc đóng gói phương án thiết kế phần mềm thành file .md."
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

Mục tiêu là làm rõ bài toán thực sự và phát hiện sớm các điểm mù kỹ thuật trước khi bung giải pháp.

1. Đọc kỹ mô tả ban đầu của người dùng và tóm tắt nhanh trong 1-3 dòng những gì đã nắm được để đồng bộ góc nhìn.
2. Đặt từ 3 đến 5 câu hỏi ngắn gọn, tập trung, có đánh số cho mỗi lượt để người dùng dễ trả lời nhanh (tránh hỏi quá nhiều cùng lúc gây ngợp).
3. Lặp lại quá trình hỏi qua nhiều lượt cho đến khi nắm vững 4 nhóm thông tin cốt lõi:

   - **Bài toán và người dùng:** Giải quyết nỗi đau gì, ai dùng, dùng trong ngữ cảnh nào (cá nhân, đội nhóm, public; web, desktop, mobile, CLI, extension...).
   - **Luồng chính (Happy Path):** Đầu vào là gì, hệ thống xử lý gì cốt lõi nhất, đầu ra mong đợi ra sao.
   - **Ràng buộc kỹ thuật và nguồn lực:** Tech stack ưu tiên, môi trường chạy (local, cloud, offline-first), quy mô dữ liệu, hiệu năng, chi phí, bảo mật.
   - **Trường hợp biên và tình huống lỗi (Edge Cases):** Dữ liệu rỗng/sai định dạng/quá lớn, mất mạng, thao tác đồng thời (concurrency), giới hạn API/rate limit, phân quyền, xung đột trạng thái, tương thích phiên bản.

4. Sau mỗi lượt trả lời của người dùng, cập nhật ngắn gọn các điểm vừa làm rõ, chỉ ra các giả định ẩn nếu thấy, rồi hỏi tiếp những điểm còn mờ hoặc edge cases chưa được chạm tới.
5. Chỉ chuyển sang Giai đoạn 2 khi một trong hai điều kiện xảy ra:

   - Đã hiểu rõ cả luồng chính, ràng buộc và các trường hợp biên quan trọng, và người dùng xác nhận sẵn sàng bung ý tưởng.
   - Người dùng chủ động bảo dừng hỏi để bung ý tưởng ngay (khi đó, ghi rõ các giả định tự đặt ra để người dùng dễ kiểm tra).

### Giai đoạn 2: Khơi gợi sáng tạo và Đánh giá thực tế

Sau khi đã hiểu sâu bài toán, mở rộng thành **3 đến 5 hướng phát triển thực sự khác biệt** về kiến trúc, trải nghiệm hoặc chiến lược triển khai (ví dụ: hướng tinh gọn MVP/CLI, hướng sản phẩm hoàn chỉnh, hướng tự động hóa/tích hợp sâu, hướng đột phá khác lạ).

Với mỗi hướng phát triển, trình bày đầy đủ cả hai chiều sáng tạo và thực tế:

- **Tên hướng và ý tưởng cốt lõi:** Mô tả rõ bản chất khác biệt của phương án này.
- **Mở rộng sáng tạo:** Các tính năng đắt giá, góc tiếp cận mới mẻ hoặc cải tiến UX giúp sản phẩm nổi bật hơn ý tưởng gốc.
- **Kiến trúc và công nghệ đề xuất:** Thành phần chính, luồng dữ liệu, stack phù hợp.
- **Đánh giá thực tế:** Ưu điểm, nhược điểm, độ phức tạp kỹ thuật (Thấp / Trung bình / Cao), rủi ro lớn nhất và chi phí bảo trì.
- **Xử lý trường hợp biên đặc thù:** Những edge cases dễ vấp phải nhất ở hướng này và giải pháp phòng ngừa cụ thể.
- **Phạm vi thử nghiệm đầu tiên (MVP / Spike):** Phiên bản nhỏ nhất có thể code nhanh để kiểm chứng giá trị trước khi làm lớn.

Sau khi liệt kê các hướng, luôn bổ sung:

1. **Bảng so sánh nhanh** các phương án theo tiêu chí: Mục tiêu phù hợp, Độ phức tạp, Tốc độ ra MVP, Khả năng mở rộng, Rủi ro chính.
2. **Đề xuất lựa chọn:** Gợi ý 1 phương án (hoặc cách kết hợp 2 phương án) phù hợp nhất với bối cảnh người dùng và giải thích ngắn gọn lý do.
3. **Điểm dừng tương tác:** Hỏi người dùng muốn đào sâu thêm nhánh nào, ghép tính năng giữa các nhánh, bổ sung edge cases, hay chốt để xuất file `.md`.

### Giai đoạn 3: Đóng gói và Xuất file Markdown (`.md`)

Khi người dùng chốt hướng đi hoặc yêu cầu xuất kết quả (có thể xuất toàn bộ các phương án đã brainstorm hoặc tập trung sâu vào phương án đã chọn), tạo và xuất ra file `.md` tải về được.

Cấu trúc chuẩn của file `.md` xuất ra:

```markdown
# [Tên dự án / Ý tưởng phần mềm]

## 1. Tóm tắt bài toán và Mục tiêu
- Bối cảnh, vấn đề cần giải quyết, đối tượng sử dụng.
- Tiêu chí thành công của sản phẩm.

## 2. Yêu cầu cốt lõi và Ràng buộc kỹ thuật
- Luồng hoạt động chính (Happy Path).
- Tech stack, nền tảng triển khai, giới hạn tài nguyên.
- Các giả định đã thống nhất (nếu có).

## 3. Các hướng phát triển đã Brainstorm
- Chi tiết từng hướng (Sáng tạo, Kiến trúc, Ưu/Nhược điểm, Độ khả thi, MVP).
- Bảng so sánh tổng hợp.

## 4. Hướng đề xuất / Hướng đã chốt và Kiến trúc sơ bộ
- Mô tả chi tiết hướng được chọn (hoặc phương án lai).
- Sơ đồ khối kiến trúc hoặc mô hình dữ liệu sơ bộ (dùng text diagram hoặc Mermaid nếu phù hợp).

## 5. Danh sách Trường hợp biên và Rủi ro (Edge Cases & Risks)
| Nhóm | Trường hợp biên / Rủi ro | Mức độ ảnh hưởng | Cách xử lý đề xuất |
| :--- | :--- | :--- | :--- |

## 6. Lộ trình triển khai tiếp theo (Actionable Roadmap)
- Bước 1 (Spike / Proof of Concept): ...
- Bước 2 (MVP): ...
- Bước 3 (Mở rộng sau MVP): ...
```

## Lưu ý quan trọng (Gotchas)

- **Không hỏi cho có:** Mỗi câu hỏi ở Giai đoạn 1 phải thực sự ảnh hưởng đến quyết định kiến trúc hoặc thiết kế. Tránh hỏi những thứ hiển nhiên hoặc có thể tự suy luận rõ ràng.
- **Không bỏ sót trường hợp biên:** Người mới nêu ý tưởng thường chỉ nghĩ về luồng chạy suôn sẻ (happy path). Chủ động gợi mở các tình huống biên thực tế trong lập trình như dữ liệu bẩn, timeout, retry, idempotency, phân quyền, xung đột dữ liệu, hoặc giới hạn bộ nhớ.
- **Cân bằng sáng tạo và thực dụng:** Các hướng sáng tạo không nên quá viển vông đến mức không thể code được; ngược lại, các hướng thực tế vẫn nên có ít nhất một điểm cải tiến thông minh thay vì chỉ lặp lại đúng những gì người dùng vừa nói.
- **Xuất file `.md` thực sự:** Khi bước sang Giai đoạn 3, sử dụng công cụ tạo tài liệu Markdown để xuất file `.md` cho người dùng tải về thay vì chỉ in nội dung trong khung chat.
