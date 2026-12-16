---
name: repo-auditor
description: Kiểm toán toàn diện mã nguồn và kiến trúc repository (codebase audit) để phát hiện điểm nghẽn, nợ kỹ thuật, rủi ro bảo mật, hiệu năng và khả năng bảo trì, kèm chiến lược khoanh vùng cho repo lớn, phân loại ưu tiên P0/P1/P2 và xuất báo cáo Markdown (.md). Sử dụng khi người dùng yêu cầu audit repo, scan codebase, đánh giá kiến trúc hệ thống, tìm điểm cần cải thiện, rà soát nợ kỹ thuật, kiểm tra chất lượng dự án phần mềm hoặc chuẩn bị đầu vào cho lộ trình nâng cấp.
version: 1.0.0
metadata:
  hermes:
    tags: ["audit", "architecture", "codebase", "security", "technical-debt"]
    related_skills: ["codebase-inspection", "ci-red-triage", "code-implementer", "brainstorm-phan-mem"]
---
# Repo Auditor

Kỹ năng kiểm toán mã nguồn và kiến trúc phần mềm có hệ thống, phát hiện điểm nghẽn thực sự kèm bằng chứng cụ thể, phân loại ưu tiên P0/P1/P2 và xuất báo cáo Markdown (`.md`).

## Khi nào dùng

- Người dùng yêu cầu audit/scan repository, đánh giá kiến trúc, nợ kỹ thuật, bảo mật, hiệu năng hoặc khả năng bảo trì.
- Cần chuẩn bị đầu vào cho một lộ trình nâng cấp hoặc cho `brainstorm-phan-mem`.
- Không dùng để sửa code; đây là phase đọc/đánh giá. Với chỉ LOC/ngôn ngữ, dùng `codebase-inspection`; với CI đang đỏ, dùng `ci-red-triage`.

## Quy trình thực hiện

### Bước 1: Xác minh nguồn, khoanh vùng và chốt phạm vi
1. **Tách "repo" khỏi "working tree".** Ghi rõ branch/HEAD và trạng thái dirty/untracked. Audit trên WIP không phải kết luận về `main`; nêu điều này ngay đầu báo cáo.
2. **Đếm source thật, không đếm artifact.** Dùng `git ls-files` cho tracked; loại `target/`, `node_modules/`, model caches, `data/`, video/audio/JSON fixture khi tính LOC code; tách riêng "code LOC" và "data/fixture lines". Không đánh giá repo bằng `du`: working tree có thể nặng do model cache/render, không phải lịch sử.
3. **Đọc định nghĩa và vùng đóng băng:** `README`, manifest (`Cargo.toml`/`package.json`/`pyproject.toml`), workflow CI, `AGENTS.md`/`CLAUDE.md`/rules, config deny/lint. Ghi lại lệnh gate chính thức và quy tắc bắt buộc; phân biệt rule bắt buộc với tài liệu mô tả.
4. **Inventory nhanh:** số file theo ngôn ngữ; LOC code; số test attribute; module/file lớn nhất; dependency; công cụ test/coverage có sẵn. Repo lớn thì khoanh vùng theo subsystem gắn với câu hỏi của người dùng và ghi rõ phần ngoài phạm vi.
5. **Chốt kế hoạch:** 5 trục, mức sâu (surface hay deep audit), điều kiện dừng, và những gì sẽ không chạy (full test/profiling) vì sao.

### Bước 2: Đánh giá 5 trục, mỗi trục có bằng chứng
1. **Kiến trúc & phụ thuộc:** đồ thị workspace/crate/package, hướng phụ thuộc, vòng phụ thuộc, ranh giới app/core; chạy script kiến trúc/guardrail của repo nếu có. Bằng chứng: lệnh + output PASS/FAIL + `file:line` của module lớn/vòng phụ thuộc.
2. **Độ tin cậy:** tách production khỏi test (`/tests/`, `#[cfg(test)] mod tests`); đếm `unwrap/expect/panic!/todo!/unimplemented!/unsafe` trong production; kiểm loại lỗi, timeout gọi ngoài, giải phóng tài nguyên, đường đi fail-closed. Chạy test/unit nếu được; nếu không, ghi rõ chưa chạy. `expect` có thể là invariant hợp lệ — đọc ngữ cảnh và quy tắc repo trước khi gọi là lỗi.
3. **Hiệu năng & tài nguyên:** không profiling thì chỉ đánh giá cấu trúc, không đo. Tìm module/file lớn, công việc lặp, I/O chặn trong async, collection unbounded, N+1, clone/alloc đáng ngờ. Ghi "chưa đo" thay vì bịa nút thắt.
4. **Bảo mật & an toàn dữ liệu:** scan tên file secret/private key (không in giá trị); `.gitignore` cho DB/log/artifact runtime; dependency audit và lý do ignore; sink shell/subprocess/path traversal — **đọc code trước khi kết luận**, allowlist/checkpoint có thể làm nó an toàn; phân loại dữ liệu và ai đọc được.
5. **Khả năng bảo trì & kiểm thử:** số test so với công cụ coverage; module size/duplication; tài liệu/rules có lệch code; package có khai báo đúng dependency hay dựa vào hoisting; EOL/line-ending; artifact tracked vs generated.

### Bước 3: Phân loại P0/P1/P2 — và phát hiện "luật không được enforce"
- **Bằng chứng trước, nhãn sau:** mỗi phát hiện có `file:line` hoặc output lệnh. Không có bằng chứng → `[CHƯA XÁC MINH]`, không gán P.
- **Phân biệt ba chuyện khác nhau:** (a) code vi phạm rule; (b) rule có trong tài liệu nhưng CI/script không enforce; (c) gate không chạy được ở môi trường này. (b) là finding về kiểm soát, không phải bug code; (c) không phải finding repo.
- **P0** = sập/mất dữ liệu/lỗ hổng bảo mật active; **P1** = nợ lớn/điểm nghẽn/thiếu test luồng lõi có khả năng gây sự cố sớm; **P2** = nợ có thật nhưng giới hạn; **P3** = hygiene. `0 P0/P1` là kết quả hợp lệ — không thổi phồng để báo cáo "có phát hiện".
- **Policy-vs-enforcement:** nếu `AGENTS.md`/README nói "CI đỏ nếu thiếu" nhưng script chỉ warning hoặc CI không truyền cờ strict, đó là finding riêng, kèm đúng dòng/cờ khác nhau. Không claim code sai nếu rule chỉ là mong muốn; không claim CI ổn nếu rule nói blocking.
- Đừng gộp "working tree dirty" vào P; đó là điều kiện của lần chạy, không phải lỗi repo.

### Bước 4: Xuất báo cáo
File `.md` (mặc định **ngoài repo** để không làm rác `git status`; nếu người dùng muốn trong repo thì hỏi/xác nhận), gồm:
0. Header: repo, branch, HEAD, ngày, phạm vi, trạng thái working tree.
1. **Tóm tắt hiện trạng:** bảng quy mô (tracked vs working tree, code LOC vs data/fixture), điểm mạnh, rủi ro chính, kết luận nhanh; nêu rõ đã chạy/không chạy gì.
2. **Bản đồ kiến trúc & ràng buộc:** sơ đồ crate/package, dòng chảy chính, vùng frozen, quy tắc/CI.
3. **Bảng phát hiện:** ID | mức | phát hiện | bằng chứng (`file:line`/output) | tác động | khắc phục. Kèm "Làm thừa" và danh sách `[CHƯA XÁC MINH]`.
4. **Quick Wins & đầu vào `brainstorm-phan-mem`:** mỗi quick win có effort, finding ID, "done when"; sau đó 5–7 câu hỏi mở theo nhóm (độ tin cậy, modularization, policy automation, dữ liệu/artifact, đóng gói, hiệu năng, test) để brainstorm tiếp.
- Luôn có mục **Phạm vi & giới hạn**: đã chạy gì (kèm exit code), chưa chạy gì vì sao, lỗi môi trường nào khác lỗi repo. Không để người đọc tưởng full CI/profiling đã chạy.
- Không chép log dài; tóm tắt và trỏ evidence.
- Chi tiết command matrix, checklist policy-vs-enforcement và khung báo cáo: `references/audit-playbook.md`.
