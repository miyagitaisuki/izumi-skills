---
name: code-implementer
description: "Triển khai viết và sửa mã nguồn phần mềm (backend, frontend, CLI, API, thư viện, pipeline) có kỷ luật theo đúng lộ trình nâng cấp hoặc đặc tả kỹ thuật: giữ thay đổi gọn sạch (clean diff), bảo toàn tương thích ngược, hỗ trợ cả sửa trực tiếp trên repo lẫn xuất gói bàn giao local, tự động bật chế độ Orchestrator (tối đa 4 subagent) khi gặp sửa lớn, viết kèm kiểm thử (unit/smoke test), tự chạy xác minh và tự động gọi con-do soi & vá lỗi trước khi bàn giao. Sử dụng khi người dùng yêu cầu viết code theo plan hoặc roadmap, refactor module, vá lỗi từ báo cáo audit, hoặc hoàn thiện tính năng dự án. Không dùng cho việc dựng mã bài giảng (hãy dùng kỹ năng coder)."
---
# Code Implementer

Kỹ năng triển khai và chỉnh sửa mã nguồn phần mềm có kỷ luật theo lộ trình hoặc đặc tả đã chốt, đảm bảo thay đổi gọn sạch, không gây lỗi hồi quy và luôn có kiểm thử, xác minh thực tế cùng vòng tự kiểm `con-do` trước khi bàn giao.

## Khi nào sử dụng

- Người dùng yêu cầu triển khai mã nguồn dựa trên báo cáo audit, tài liệu thiết kế hoặc lộ trình nâng cấp đã duyệt.
- Người dùng cần thêm tính năng mới, refactor module, hoặc vá lỗi trong một repository phần mềm (backend, frontend, CLI, API, pipeline, thư viện).
- Không dùng khi người dùng yêu cầu code/dựng scene bài giảng (chuyển sang kỹ năng `coder`).

## Quy trình thực hiện

### Bước 1: Xác minh môi trường, đọc ngữ cảnh và chốt kế hoạch

1. Xác định chế độ làm việc ngay từ đầu:

   - **Chế độ trực tiếp (Local/Sandbox có repo):** Đọc, sửa file trực tiếp và chạy kiểm thử ngay trong môi trường.
   - **Chế độ bàn giao (Cloud/thiếu quyền ghi local):** Tạo các file mã nguồn hoàn chỉnh hoặc bản vá (patch/diff) gọn sạch kèm hướng dẫn áp dụng và lệnh kiểm chứng trên máy cục bộ.

2. Đọc kỹ đặc tả/lộ trình nâng cấp cùng toàn bộ file mã nguồn liên quan và các nơi gọi hàm (callers) trước khi sửa bất kỳ dòng code nào.
   - **Nạp skill chuyên môn khi chạm đúng ngôn ngữ/framework:** Chạm `.rs` hoặc `Cargo.toml` → gọi `lookup_skills` cho **`rust-skills`**; chạm component Remotion TSX trong `apps/intro` → gọi `lookup_skills` cho **`remotion-best-practices`**; chạm stage Three.js 2.5D hoặc shader GLSL trong `apps/opencut/apps/intro/src/stage/**` hay `PodcastStage25D.tsx` → gọi `lookup_skills` cho **`threejs`**.
3. Liệt kê rõ 3 yếu tố trước khi viết code:

   - **Phạm vi file sẽ thay đổi:** Chính xác các file cần thêm hoặc sửa.
   - **Hợp đồng cần bảo toàn:** Public API, schema cơ sở dữ liệu, tham số CLI, định dạng đầu vào/đầu ra.
   - **Vùng cấm chạm:** Các thư mục đóng băng (frozen/legacy) hoặc ràng buộc đặc thù của dự án (như module chỉ dùng thư viện chuẩn).

4. Khi thay đổi chạm từ 3 file/module trở lên hoặc có rủi ro tương thích ngược, lập kế hoạch chia thành các bước sửa nhỏ, độc lập (atomic steps) trước khi triển khai để dễ theo dõi tiến độ và dễ rollback.

### Chế độ Orchestrator (tự bật khi gặp sửa lớn, tối đa 4 subagent)

- **Khi nào bật:** Khi tác vụ chạm **≥ 4 file/module độc lập**, refactor xuyên nhiều crate/service, hoặc triển khai theo lộ trình nhiều hạng mục tách biệt. Với sửa nhỏ (1–3 file liên kết chặt), giữ nguyên **1 luồng tuần tự** để tránh trễ và nhiễu ngữ cảnh.
- **Tự động điều chỉnh số lượng subagent (`2` đến tối đa `4`):**
  - **2 subagent:** Chia 2 cụm module/crate tách biệt, hoặc 1 nhánh phân tích callers/edge-case + 1 nhánh chuẩn bị test.
  - **3 subagent:** Chia 3 cụm module độc lập, hoặc 2 nhánh soạn code/patch + 1 nhánh viết kiểm thử/đối chiếu hợp đồng API.
  - **4 subagent (trần tối đa):** Khi có ≥ 4 cụm module/hạng mục độc lập; gom nhóm sao cho mỗi subagent phụ trách một tập file **không giao nhau**.
- **Quy tắc điều phối & chống xung đột ghi (bắt buộc):**
  - Các subagent chỉ chạy song song ở khâu **đọc mã nguồn, truy vết callers, viết test độc lập hoặc soạn patch nháp theo phạm vi file tách biệt** — tuyệt đối không để 2 subagent cùng sửa 1 file hoặc ghi đè song song trên cùng thư mục local.
  - **Luồng chính (Orchestrator)** nhận kết quả từ tất cả subagent, kiểm tra xung đột chữ ký/interface, tự thực hiện bước ghi file tuần tự lên repo (hoặc hợp nhất thành bộ patch sạch), rồi chạy test tổng hợp và `con-do` chung ở Bước 3.

### Bước 2: Triển khai mã nguồn gọn sạch và an toàn

- **Giữ thay đổi tối giản (Minimal Clean Diff):** Chỉ chỉnh sửa đúng phần phục vụ mục tiêu hiện tại; tránh format lại toàn bộ file cũ hoặc đổi tên hàng loạt ngoài phạm vi làm khó review.
- **Đồng nhất với quy ước dự án:** Tuân theo phong cách đặt tên, kiểu dữ liệu (type hints/TypeScript types), cách ghi log, xử lý lỗi và cấu trúc thư mục sẵn có của repo.
- **Xử lý trường hợp biên chủ động:** Kiểm tra đầu vào rỗng/sai định dạng, đặt timeout hợp lý, giải phóng tài nguyên đúng cách (file, DB, bộ nhớ) và trả thông báo lỗi rõ ràng, dễ truy vết.
- **Hoàn thiện trọn vẹn:** Không để lại mã giả, hàm rỗng, `TODO` ở luồng chính hoặc đường dẫn cứng (hardcoded path) phụ thuộc máy cục bộ.

### Bước 3: Viết kiểm thử, xác minh thực tế và tự động chạy `con-do`

1. **Khi repo đã có bộ test:** Viết mới hoặc cập nhật unit test / smoke test bao phủ cả luồng chạy chính (happy path) và các trường hợp biên quan trọng, rồi chạy thực tế test, kiểm tra kiểu dữ liệu (typecheck), linter hoặc lệnh build để đảm bảo không phát sinh lỗi hồi quy.
2. **Khi repo chưa có test framework:** Tạo một smoke test tối thiểu (ví dụ script kiểm tra độc lập bằng thư viện chuẩn) để xác minh logic vừa triển khai thay vì bỏ trống phần kiểm thử.
3. **Khi không thể chạy test trực tiếp** (ở chế độ bàn giao hoặc phụ thuộc dịch vụ/GPU cục bộ như TTS, render, DB cục bộ): Chạy kiểm tra cú pháp tĩnh ở mức tối đa có thể, nêu rõ giới hạn môi trường và cung cấp chính xác chuỗi lệnh để người dùng chạy xác minh trên máy cục bộ.
4. **Tự động chạy `con-do` trước khi bàn giao (bắt buộc):** Ngay sau khi viết xong code/patch, gọi `lookup_skills` cho **`con-do`**, chạy vòng QC độc lập (Verify-First + săn edge cases + kiểm guardrails/CI) và **áp dụng ngay bản vá cho mọi Blocker/Warning** trước khi xuất gói bàn giao cuối hoặc tải lên Drive (chỉ bỏ qua nếu người dùng yêu cầu rõ không chạy).

### Bước 4: Bàn giao thay đổi rõ ràng

Trình bày bản bàn giao ngắn gọn gồm:

- **Chế độ và danh sách thay đổi:** File đã thêm/sửa trực tiếp hoặc gói file/patch bàn giao kèm mục đích cốt lõi của từng thay đổi (nêu rõ số subagent đã điều phối nếu bật chế độ Orchestrator).
- **Kết quả xác minh & `con-do`:** Lệnh đã chạy, số test pass/fail, các lỗi mà vòng `con-do` tự động đã phát hiện và vá sạch, cùng chuỗi lệnh cần chạy thêm trên máy cục bộ (nếu có).
- **Lưu ý triển khai:** Các bước cần làm thêm nếu có (migration dữ liệu, cập nhật biến môi trường, thay đổi cấu hình).

## Lưu ý quan trọng (Gotchas)

- **Không đoán cấu trúc mã nguồn:** Luôn đọc trực tiếp file đích và các nơi gọi hàm (callers) trước khi sửa để tránh lệch chữ ký hàm hoặc làm gãy module khác.
- **Không phá vỡ tương thích ngược ngầm:** Nếu bắt buộc thay đổi interface hoặc schema, phải có lớp chuyển đổi (adapter/migration) hoặc báo rõ để người dùng duyệt trước khi áp dụng.
- **Không che giấu lỗi test:** Khi test hoặc build báo lỗi, phân tích nguyên nhân gốc và sửa triệt để thay vì xóa test, tắt kiểm tra hay nới lỏng điều kiện đạt.
- **Giữ đúng phạm vi:** Nếu trong lúc đọc code phát hiện lỗi khác nằm ngoài yêu cầu hiện tại, ghi chú riêng vào phần lưu ý bàn giao để người dùng quyết định thay vì tự ý sửa lan man.
- **Kỷ luật Git/CI & Windows (`IZUMI_STUDIO_RUST`):** Luôn kiểm `git remote -v` và chỉ đẩy nhánh/mở PR lên `origin` (cấm push sang remote phụ như `imeji`); mọi PR sửa code `IZUMI_STUDIO_RUST` bắt buộc cập nhật `README.md §6 "Lịch sử thay đổi"` trước khi push; nếu shell Windows báo `Access is denied` ở `git`/`gh pr checks`/`tasklist`, chuyển sang `"C:\Program Files\Git\cmd\git.exe"`, `gh api` và PowerShell `Get-Process`.
