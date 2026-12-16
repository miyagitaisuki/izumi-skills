---
name: code-implementer
description: 'Triển khai viết và sửa mã nguồn phần mềm (backend, frontend, CLI, API, thư viện, pipeline) có kỷ luật theo đúng lộ trình nâng cấp hoặc đặc tả kỹ thuật: giữ thay đổi gọn sạch (clean diff), bảo toàn tương thích ngược, hỗ trợ cả sửa trực tiếp trên repo lẫn xuất gói bàn giao local, viết kèm kiểm thử (unit/smoke test), tự chạy xác minh và tự động gọi con-do soi & vá lỗi trước khi bàn giao. Sử dụng khi người dùng yêu cầu viết code theo plan hoặc roadmap, refactor module, vá lỗi từ báo cáo audit, hoặc hoàn thiện tính năng dự án. Không dùng cho việc dựng mã bài giảng (hãy dùng kỹ năng coder).'
version: 1.0.0
metadata:
  hermes:
    tags: ["implementation", "coding", "workflow", "testing", "verification", "refactoring"]
    related_skills: ["con-do", "rust-skills", "izumi-talk-rules", "requesting-code-review"]
---
# Code Implementer

Kỹ năng triển khai và chỉnh sửa mã nguồn phần mềm có kỷ luật theo lộ trình hoặc đặc tả đã chốt, đảm bảo thay đổi gọn sạch, không gây lỗi hồi quy và luôn có kiểm thử, xác minh thực tế cùng vòng tự kiểm `con-do` trước khi bàn giao.

## Quy trình thực hiện

### Bước 1: Xác minh môi trường, đọc ngữ cảnh và chốt kế hoạch
1. Xác định chế độ làm việc: trực tiếp trên repo local hoặc xuất gói bàn giao/patch.
2. Đọc kỹ đặc tả cùng toàn bộ file liên quan và callers trước khi sửa bất kỳ dòng code nào.
3. Liệt kê rõ: Phạm vi file sẽ thay đổi; Hợp đồng cần bảo toàn (API, schema, CLI); Vùng cấm chạm.
4. Chia bước sửa nhỏ, độc lập (atomic steps) nếu chạm >= 3 file/module.

### Bước 2: Triển khai mã nguồn gọn sạch và an toàn
- **Minimal Clean Diff:** Chỉ sửa đúng phần phục vụ mục tiêu, không format lại toàn bộ file cũ.
- **Đồng nhất quy ước dự án** (naming, types, logging, error handling).
- **Xử lý trường hợp biên chủ động:** đầu vào rỗng/sai định dạng, timeout, giải phóng tài nguyên.
- **Xác nhận thao tác không đảo ngược trong chat trước khi chạy:** DB `--apply`, merge, xóa dữ liệu — trình bảng dry-run/kết quả kiểm tra rồi đưa lựa chọn chữ rõ ràng (A/B/C) bằng prose và chờ trả lời; thẻ clarify có thể timeout nên không bao giờ chỉ hỏi bằng clarify mà không restate lại bằng văn bản.
- **Pipeline ingest/apply (đọc corpus → QC → ghi DB/kho):** chạy end-to-end bằng dữ liệu giả trong thư mục scratch trước (corpus tạm + DB tạm, không chạm dữ liệu thật), assert số lượng rows/accepted/review qua CLI, rồi mới dry-run trên dữ liệu thật và chỉ `--apply` khi đã có bảng dry-run trình duyệt — vì `--apply` ghi dữ liệu không đảo ngược được.
- **Luồng `--apply` phải early-return khi tập đạt rỗng:** không backup, không tạo bản ghi/chương mới, không mở PR cho lượt chạy no-op — vì mỗi lần apply đều để lại di chứng (file backup, dòng log, bản ghi mồ côi) dù không nạp gì.
- **Khóa chống trùng phải bất biến với mọi phép biến đổi sau QC:** nếu pipeline xáo trộn/sắp xếp/cân bằng items sau khi QC (vd đảo thứ tự đáp án), khóa dedup phải chuẩn hóa trước (cắt phần nhúng thứ tự, sort tập con) — khóa nhạy thứ tự khiến lần chạy lại lọt trùng mà kiểm tra tương tự ngưỡng cao không bắt hết.
- **Sau `--apply`, chạy lại dry-run trên dữ liệu thật để chứng minh idempotent:** kỳ vọng 0 accepted mới; còn lọt là lỗi dedup, vá trước khi mở PR.
- **Hoàn thiện trọn vẹn:** không để lại hàm rỗng, `TODO` ở luồng chính hoặc đường dẫn cứng cục bộ.

### Bước 3: Viết kiểm thử, xác minh thực tế và tự động chạy `con-do`
1. Viết/cập nhật unit test hoặc smoke test bao phủ cả happy path và edge cases; chạy thực tế test, typecheck, linter và build.
2. Chạy test đúng như CI chạy: đọc file workflow (`.github/workflows/*.yml`) lấy `working-directory` của từng job trước khi chạy lệnh tương đương local — sai thư mục làm việc gây hàng loạt lỗi giả (thiếu bảng, thiếu fixture) trông y như code hỏng nhưng thực chất chỉ là sai CWD.
3. Khi gate đỏ sau thay đổi của mình, phân biệt lỗi của mình hay lỗi có sẵn: `git stash -u`, chạy lại đúng gate đó trên cây sạch, rồi `git stash pop` khôi phục ngay — fail y hệt thì là lỗi môi trường/có sẵn, báo rõ như vậy, tuyệt đối không nới test hay sửa file ngoài phạm vi để cho xanh.
4. Chạy gate bằng đúng interpreter mà CI dùng (đọc `setup-python`/image trong workflow). Hook local crash vì thiếu dependency trong khi cùng gate đó PASS dưới Python của dự án là lỗi môi trường — báo rõ, không sửa hook/gate khi chưa được duyệt vì đó là quality gate. Nếu commit vẫn đi qua dù hook báo lỗi (fail-closed không chặn được trong môi trường này), không bao giờ coi hook là bằng chứng xanh — chạy lại gate bằng interpreter của dự án và lấy exit code thật.
5. Tự động chạy vòng QC `con-do` và áp dụng ngay bản vá cho mọi Blocker/Warning trước khi bàn giao. **Nếu `con-do` trả `REJECT`, hoặc bản vá chạm điều kiện Chỉ đọc (xóa/hủy không đảo ngược, đổi API/schema công khai, đổi kiến trúc, thêm/bỏ tính năng, thay đổi ý đồ tác giả) → dừng, không tự vá, báo rõ lỗi và đề xuất phương án.**
6. Không bao giờ pipe output của lệnh gate (`git commit`, `pytest`, check script) qua `head/tail` — exit code nhìn thấy là của lệnh cuối pipe nên lỗi bị che, và đã tái hiện gate pre-commit lỗi vẫn cho commit lọt khi pipe. Chạy lệnh trần, đọc output đầy đủ từ file log mà tool đã lưu.
7. Hook/gate phải ghim đúng interpreter của dự án qua biến môi trường (vd `QBANK_PY`) với chuỗi fallback, không bao giờ assume `python3` — vì `python3` trong shell có thể là bản khác thiếu dependency làm gate crash oan. Sửa hook thuộc quality gate nên cần duyệt trước khi chạm.
8. Muốn chứng minh gate chặn thật thì ép lỗi có chủ đích: set biến ép lỗi inline cho một lệnh duy nhất rồi `git commit --allow-empty` trên nhánh dùng một lần — chặn đúng thì exit != 0 và HEAD đứng yên; xong `reset --hard` về ref gốc để không để lại probe. Không bao giờ `export` biến ép lỗi vào shell dùng chung — shell giữ env giữa các lượt, unset ngay sau probe.

### Bước 4: Bàn giao thay đổi rõ ràng
Trình bày: danh sách file thay đổi + mục đích, kết quả lệnh xác minh & `con-do`, và các lưu ý triển khai (nếu có).
- **Landing PR giữ nguyên lịch sử merge-commit:** mở PR draft qua API khi CLI tạo PR trực tiếp lỗi trên máy này, chờ checks xanh (`gh pr checks`), gỡ draft (`gh pr ready` — API merge từ chối draft), merge bằng `merge_method=merge`, rồi `fetch` + xác nhận `origin/main` tiến đúng sha trước khi báo xong.

## Bẫy công cụ & môi trường (áp dụng cho repo này)

- **Typecheck bằng Bun, không npm:** repo dùng Bun; chạy `bunx tsc --noEmit`. `npx tsc` lỗi "not the tsc command" khi `typescript` chưa được npm cài (`node_modules/.bin/tsc` trống).
- **`bun add` chỉ khi thật cần và phải revert:** lệnh này sửa `package.json`/lockfile (bump version, mất newline cuối). Trước khi bàn giao, revert thay đổi không thuộc phạm vi: `git checkout -- package.json bun.lock` để diff gọn.
- **Typecheck có lỗi pre-existing:** khi có module chưa cài (vd `custom-kit`) gây lỗi ở file khác, lọc output theo file đã sửa (`grep <file>`) và báo riêng các lỗi đó; không claim toàn bộ check xanh.
- **CLI xử lý ảnh/pixel nặng:** build & chạy `--release` (debug có thể treo >300s). Tool phải idempotent (skip khi output mtime >= source, có `--force`) và kiểm tra parity: mỗi tier = số master, đúng kích thước, tổng dung lượng; dùng PIL/Pillow kiểm tra alpha mềm (1..254) và lối nhảy 0↔255, góc alpha cứng phải `(0,0,0,0)`.
- **Remotion/React wrapper:** tách `filter: drop-shadow(...)` khỏi `transform` — đặt `filter` trên wrapper `<div>`, giữ `transform` + `transformOrigin` trên element ảnh; không đặt `data-audit-*`/id trùng trên cả wrapper và con (làm hỏng DOM audit).
- **Không commit/push** khi chưa được yêu cầu; để sẵn thay đổi cho review kèm output test đầy đủ.