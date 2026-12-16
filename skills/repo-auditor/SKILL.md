---
name: repo-auditor
description: "Kiểm toán toàn diện mã nguồn và kiến trúc repository (codebase audit) để phát hiện điểm nghẽn, nợ kỹ thuật, rủi ro bảo mật, hiệu năng và khả năng bảo trì, kèm chiến lược khoanh vùng cho repo lớn, phân loại ưu tiên P0/P1/P2 và xuất báo cáo Markdown (.md). Sử dụng khi người dùng yêu cầu audit repo, scan codebase, đánh giá kiến trúc hệ thống, tìm điểm cần cải thiện, rà soát nợ kỹ thuật, kiểm tra chất lượng dự án phần mềm hoặc chuẩn bị đầu vào cho lộ trình nâng cấp."
---
# Repo Auditor

Kỹ năng kiểm toán mã nguồn và kiến trúc phần mềm có hệ thống, giúp phát hiện các điểm nghẽn thực sự trong repository kèm bằng chứng cụ thể, bảng ưu tiên cải thiện và báo cáo Markdown (`.md`) sẵn sàng nối sang bước lập lộ trình nâng cấp.

## Khi nào sử dụng

- Người dùng yêu cầu audit repo, scan codebase, đánh giá kiến trúc hoặc tìm điểm cần cải thiện cho một dự án phần mềm.
- Người dùng muốn rà soát nợ kỹ thuật (tech debt), điểm nghẽn hiệu năng, rủi ro bảo mật hoặc cấu trúc phụ thuộc trước khi mở rộng hệ thống.
- Cần tạo báo cáo chẩn đoán hiện trạng làm đầu vào cho bước thiết kế giải pháp và lập lộ trình nâng cấp.

## Quy trình thực hiện

### Bước 1: Xác minh nguồn mã nguồn, khoanh vùng và chốt kế hoạch

1. Kiểm tra nguồn đầu vào ngay đầu phiên: thư mục cục bộ, file nén/upload, hoặc URL GitHub có thể truy cập. Nếu không đọc được nguồn (ví dụ repo private chưa chia sẻ) hoặc chỉ có bản chụp một phần (partial snapshot), báo rõ giới hạn truy cập trước khi phân tích và không suy đoán các phần chưa đọc.
2. Đọc cấu trúc thư mục và các file định nghĩa dự án (`README.md`, `package.json`, `pyproject.toml`, `Cargo.toml`, tài liệu quy ước hoặc file rules trong repo) để nắm tech stack, điểm vào (entry points) và các ràng buộc bất biến (thư mục đóng băng legacy/frozen, giới hạn thư viện chuẩn, phần cứng/môi trường chạy).
3. **Chiến lược khoanh vùng cho repo lớn hoặc monorepo:** Khi dự án có nhiều phân hệ hoặc quy mô lớn, không quét dàn trải; chia audit theo subsystem trọng điểm, lập kế hoạch theo từng mốc rõ ràng và đọc từ cây thư mục, entry points đến các module phụ thuộc cao trước khi đào sâu từng file.
4. Nếu người dùng nêu trọng tâm cụ thể (ví dụ hiệu năng hoặc bảo mật), ưu tiên đào sâu trục đó; nếu không nêu, thực hiện đánh giá tổng thể theo 5 trục ở Bước 2.

### Bước 2: Đánh giá mã nguồn theo 5 trục cốt lõi

Đọc trực tiếp các file lõi, điểm vào (entry points) và module có mức độ phụ thuộc cao trong phạm vi đã khoanh vùng để đánh giá theo 5 trục sau:

- **Kiến trúc và phụ thuộc (Architecture & Coupling):** Ranh giới giữa các module, phụ thuộc vòng, file/hàm quá lớn khó tách (god-file), logic bị lặp lại ở nhiều nơi, độ khó khi thêm tính năng mới.
- **Độ tin cậy và xử lý lỗi (Reliability & Error Handling):** Ngoại lệ bị nuốt âm thầm, thiếu timeout/retry, xung đột đồng thời (race condition), rò rỉ tài nguyên (file, kết nối DB, RAM/VRAM), lỗ hổng ở trường hợp biên.
- **Hiệu năng và tài nguyên (Performance & Resource Usage):** Nút thắt I/O, truy vấn lặp (N+1), tải lại dữ liệu nặng không cần thiết, thiếu cơ chế cache hoặc cache không cập nhật đúng.
- **Bảo mật và an toàn dữ liệu (Security & Safety):** Nguy cơ lộ secret/token, command/SQL injection, kiểm soát đường dẫn lỏng lẻo (path traversal), thiếu kiểm tra đầu vào, phụ thuộc có rủi ro.
- **Khả năng bảo trì và kiểm thử (Maintainability & Testability):** Độ phủ kiểm thử ở luồng cốt lõi, tính nhất quán của kiểu dữ liệu/hợp đồng (contracts), tài liệu lệch với mã nguồn thật, quy trình build/deploy dễ gãy.

### Bước 3: Phân loại phát hiện theo mức độ ưu tiên (P0 / P1 / P2)

Mọi phát hiện phải gắn kèm **bằng chứng cụ thể** (đường dẫn file, tên module/hàm, cơ chế gây vấn đề) và **hướng khắc phục đề xuất**, phân thành 3 mức:

- **P0 (Khẩn cấp - Blocker):** Lỗi có thể làm sập hệ thống, sai/mất dữ liệu, lỗ hổng bảo mật nghiêm trọng hoặc điểm nghẽn làm tắc luồng vận hành chính.
- **P1 (Quan trọng - High):** Nợ kỹ thuật lớn, nút thắt hiệu năng, kiến trúc khó mở rộng hoặc thiếu kiểm thử ở các module xương sống.
- **P2 (Tối ưu - Medium/Low):** Dọn mã thừa, chuẩn hóa cấu trúc/đặt tên, cải thiện tài liệu và trải nghiệm phát triển (DX).

### Bước 4: Xuất báo cáo Audit (.md) và bàn giao nối bước

Mặc định luôn xuất báo cáo dưới dạng file Markdown (`.md`, ví dụ `repo-audit-report.md`) để người dùng lưu trữ và chuyển tiếp sang bước lập lộ trình. Chỉ trình bày ngắn trực tiếp trong khung chat khi người dùng yêu cầu rõ (ví dụ "xem nhanh trong chat").

Cấu trúc chuẩn của file báo cáo:

```markdown
# Báo cáo Audit Repository: [Tên dự án]

## 1. Tóm tắt hiện trạng (Executive Summary)
- Bức tranh tổng thể sức khỏe repo.
- Phạm vi đã quét và các phần chưa quét hoặc bị giới hạn quyền đọc.
- 3 đến 5 điểm nghẽn quan trọng nhất cần ưu tiên xử lý.

## 2. Bản đồ kiến trúc và Ràng buộc đã khóa
- Thành phần chính, luồng dữ liệu cốt lõi.
- Quy ước kỹ thuật và vùng đóng băng không được sửa.

## 3. Danh sách phát hiện theo mức độ ưu tiên
| Mức độ | Trục đánh giá | Vị trí (File/Module) | Vấn đề & Bằng chứng | Tác động | Độ khó sửa | Hướng xử lý đề xuất |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

## 4. Đề xuất nhóm hành động và Đầu vào cho bước Lộ trình
- **Quick Wins (làm ngay, ít rủi ro):** ...
- **Nâng cấp cấu trúc (cần lập lộ trình thiết kế):** ...
- **Giả định và mục tiêu đã chốt:** Tóm tắt ngắn để chuyển thẳng sang bước thiết kế/lập lộ trình (ví dụ `brainstorm-phan-mem`) mà không cần hỏi lại hiện trạng từ đầu.
```

Sau khi hoàn tất báo cáo, gợi ý người dùng bước tiếp theo: dùng `con-do` để phản biện chéo các phát hiện hoặc chuyển sang `brainstorm-phan-mem` (kèm báo cáo vừa xuất) để lập lộ trình nâng cấp chi tiết.

## Lưu ý quan trọng (Gotchas)

- **Chỉ kết luận trên mã nguồn đã đọc:** Không suy đoán kiến trúc, không bịa tên file/hàm và không kết luận "thiếu test/thiếu module" khi chỉ được đọc một phần repo.
- **Tôn trọng vùng đóng băng:** Không đề xuất chỉnh sửa các thư mục legacy/frozen hoặc phá vỡ ràng buộc kỹ thuật đã ghi trong tài liệu dự án.
- **Ưu tiên tác động thực tế:** Tập trung vào các điểm nghẽn ảnh hưởng thật tới độ ổn định, hiệu năng và tốc độ phát triển; tránh liệt kê lan man các lỗi trình bày nhỏ làm loãng báo cáo.
- **Luôn kèm phương án khả thi:** Mỗi điểm yếu chỉ ra phải đi kèm hướng khắc phục thực tế, nêu rõ mức độ đánh đổi nếu thay đổi có rủi ro.
