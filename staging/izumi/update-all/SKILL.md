---
name: update-all
description: >-
  Use when the user invokes update-all (/update-all) or after adding, changing,
  or removing a feature, API route, MCP tool, database column, PTC function, or
  rule in any project (such as QBank or textts), to propagate and synchronize
  that update across all related MCP servers, PTC clients, skills, global/project
  rules (GEMINI.md), and background automations (sidecars & project permissions)
  so every application and automation knows and can use the new capability.
---

# update-all — Đồng bộ tính năng mới tới toàn bộ ứng dụng, MCP, Skills và Automations

**Mục tiêu:** Giải quyết triệt để tình trạng *"trong kho có dụng cụ mới nhưng người dùng/automation không biết để dùng"*. Mỗi khi một chức năng, API, MCP tool, hàm PTC hoặc quy chuẩn mới được thêm/sửa ở một nơi, skill này sẽ quét toàn bộ chuỗi phụ thuộc từ **Backend ➔ MCP Server ➔ PTC Client ➔ Bản Sync/Build ➔ Rules & Skills ➔ Automations (Sidecars & Permissions)** và cập nhật đồng bộ tất cả các mắt xích liên quan.

---

## Bản đồ 6 tầng phụ thuộc cần đồng bộ (Propagation Chain)

Khi một tính năng thay đổi, phải kiểm tra dọc theo 6 tầng sau:

1. **Tầng 1 — Core App & CSDL (`app.py`, `server.py`, `core/*`):**
   - Route API mới (`/api/...`), cột bảng CSDL mới, hoặc cú pháp parser mới.
2. **Tầng 2 — MCP Server & Schema (`mcp_server.py`, `mcp_manifest.json`):**
   - Tool MCP mới hoặc tham số mới tương ứng với API/cú pháp ở Tầng 1, kèm docstring/instructions để AI hiểu cách gọi.
3. **Tầng 3 — Programmatic Tool Calling (`ptc_client.py` và các module PTC):**
   - Hàm wrapper trong `ptc_client.py` (của QBank tại `D:\AI\qbank\qbank\ptc_client.py` và/hoặc của textts tại `d:\AI\ttts\textts\ai_tools\ptc_client.py`), cùng các module vệ tinh (`ptc_listening_bridge.py`, `ptc_scope_ingest.py`, `quality_score.py`, `exam_psychometrics.py`, `assessment_analytics.py`, `semantic_dedup.py`).
4. **Tầng 4 — Đồng bộ Runtime & Bản Build (OneDrive / `.exe`):**
   - Đồng bộ file PTC từ Git repo sang thư mục chạy thật trên OneDrive (`C:\Users\miyag\OneDrive - qnu.edu.vn\ADM\1 Nhật Bản học\QBank`) và build lại `QBank.exe` / `QBankMCP.exe` nếu sửa core/MCP.
5. **Tầng 5 — Sổ tay tri thức của AI (Rules & Skills):**
   - Global rule: `C:\Users\miyag\.gemini\config\GEMINI.md`
   - Project rules & QC guidelines: `C:\Users\miyag\OneDrive - qnu.edu.vn\ADM\1 Nhật Bản học\QBank\GEMINI.md`, `data\AI_QC_GUIDELINES.md`, `WORKFLOW_MCP_AUTOMATION.md`
   - Skills liên quan: `C:\Users\miyag\.gemini\config\skills\qbank-ra-de\SKILL.md` (và các skill khác trong `C:\Users\miyag\.gemini\config\skills\`).
6. **Tầng 6 — Automations chạy ngầm (Sidecars & Project Permissions):**
   - Prompt, `INSTRUCTIONS.md` và danh sách quyền `agent_permissions.access_grants` trong `C:\Users\miyag\.gemini\config\sidecars\*\sidecar.json`
   - Quyền tương ứng `permissionGrants.permissionGrants.allow` trong `C:\Users\miyag\.gemini\config\projects\*.json` gắn với từng sidecar (nếu thiếu quyền `mcp(<server>/<new_tool>)` ở đây, automation dù biết tên tool cũng sẽ bị chặn không gọi được!).

---

## Quy trình thực thi 5 bước

### Bước 1 — Phát hiện thay đổi (Detect What Changed)
1. Nếu thầy đã nêu rõ tính năng vừa thêm/sửa: ghi nhận danh sách tính năng, hàm, tool hoặc quy tắc mới.
2. Nếu thầy chỉ gọi `/update-all` sau khi code xong: tự động chạy `git status` và `git diff` (qua `run_command`) tại các repo chính (`D:\AI\qbank\qbank`, `d:\AI\ttts\textts`) hoặc kiểm tra các file vừa sửa trong phiên hội thoại để lập danh sách chính xác những gì vừa thay đổi.

### Bước 2 — Quét độ lệch liên tầng (Cross-System Drift Audit)
Thực hiện kiểm tra từng tầng để tìm những nơi chưa được cập nhật:
1. **Kiểm tra CSDL & MCP Sync (nếu liên quan QBank):**
   - Chạy `python tools/check_db_sync.py` và `python tools/check_mcp_sync.py` tại `D:\AI\qbank\qbank`.
2. **Kiểm tra MCP ↔ PTC Client:**
   - Đối chiếu các tool/route mới trong `mcp_server.py` (của `qbank` và `textts`) với các phương thức trong `ptc_client.py` và các module PTC. Nếu có tool/API mới mà `ptc_client.py` chưa có hàm gọi (hoặc thiếu tham số mới), đánh dấu cần bổ sung.
3. **Kiểm tra Skills & Rules (`GEMINI.md`, `SKILL.md`):**
   - Quét `C:\Users\miyag\.gemini\config\GEMINI.md`, `C:\Users\miyag\.gemini\config\skills\qbank-ra-de\SKILL.md`, và `GEMINI.md` / `AI_QC_GUIDELINES.md` của project xem đã liệt kê hàm PTC, MCP tool hoặc quy tắc mới chưa.
4. **Kiểm tra toàn bộ Sidecars (Automations) & Permissions:**
   - Quét tất cả thư mục trong `C:\Users\miyag\.gemini\config\sidecars\` (ví dụ: `jlpt-listening-qbank-daily`, `qbank-daily-question-generator`, `qbank-n5-quality-audit`, và bất kỳ sidecar mới nào):
     - Đọc `sidecar.json` và `INSTRUCTIONS.md` (nếu có).
     - Kiểm tra xem **nội dung prompt / hướng dẫn** của automation có cần áp dụng hàm PTC, MCP tool hoặc quy chuẩn mới không.
     - Kiểm tra xem **`access_grants`** trong `sidecar.json` VÀ **`permissionGrants.allow`** trong file `C:\Users\miyag\.gemini\config\projects\<id>.json` liên kết với sidecar đó đã cấp quyền cho MCP tool / đường dẫn / lệnh mới chưa.

### Bước 3 — Lập Bảng đối chiếu & Thực thi Cập nhật
1. Trình bày ngắn gọn **Bảng phát hiện độ lệch (Drift Report)** gồm các mục đang thiếu/lệch ở từng tầng.
   - Nếu các cập nhật là rõ ràng, an toàn (bổ sung hàm PTC khớp MCP, thêm hướng dẫn vào `SKILL.md`/`GEMINI.md`/`sidecar`, cấp thêm quyền `mcp(...)` cho automation, chạy `sync_ptc.py`): **tiến hành cập nhật ngay**.
   - Nếu có thay đổi làm đổi hẳn logic nghiệp vụ của một automation hoặc xóa tính năng cũ: dùng `ask_question` (đặt phương án `(Đề xuất)` lên đầu) để thầy xác nhận trước khi ghi.
2. Khi cập nhật các file cấu hình và tài liệu:
   - Giữ nguyên cấu trúc và các quy tắc an toàn hiện có (`dry_run=True`, `status="nhap"`, `engine="aivis"`).
   - Cập nhật đồng bộ cả `sidecar.json` lẫn file `projects/<id>.json` có `"sidecarId"` tương ứng khi thêm quyền `mcp(...)` hoặc `read_file(...)` / `write_file(...)`.

### Bước 4 — Chạy Script Đồng bộ & Kiểm thử (Sync & Verify)
Sau khi sửa xong code và cấu hình:
1. Nếu có sửa code QBank / PTC:
   - Chạy `python D:\AI\qbank\qbank\tools\check_mcp_sync.py --update` (nếu có route mới đã thêm vào MCP).
   - Chạy `python D:\AI\qbank\qbank\tools\sync_ptc.py` để đồng bộ toàn bộ file PTC sang OneDrive và chạy bộ `pytest` (`test_ptc_client.py`, `test_assessment_platform.py`).
   - Nếu có sửa `app.py` hoặc `mcp_server.py` của QBank và thầy yêu cầu đóng gói luôn: chạy `python tools\build_exe.py` và copy `dist\QBank.exe`, `dist\QBankMCP.exe` sang thư mục OneDrive QBank.
2. Nếu có sửa code `textts`:
   - Chạy `pytest` trong `d:\AI\ttts\textts` bằng `.venv\Scripts\python.exe -m pytest -q`.

### Bước 5 — Báo cáo Bàn giao
Báo cáo ngắn gọn (1–2 câu mở đầu + bảng tóm tắt):
- **Tính năng vừa đồng bộ:** Tên tool / hàm PTC / quy chuẩn mới.
- **Danh sách các nơi đã được "mở khóa" (cập nhật):** Kèm link clickable `[tên file](file:///...)` cho từng tầng (MCP, PTC, OneDrive, Skill, GEMINI.md, Sidecar prompt & Project permissions).
- **Kết quả chạy test / sync:** Xác nhận mọi bài test và kiểm tra đồng bộ đều `PASS`.
