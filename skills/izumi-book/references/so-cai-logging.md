# Ghi Sổ Cái Tổng (tab `IZUMI_BOOK`) qua Composio Google Drive

Dùng mỗi khi PR/branch có sự kiện cần lưu: `COMMIT`, `PUSH`, `PR_OPEN`, `CI_CHECK`, `MERGE`, `NOTE`, `QC`, `BLOCKED`.

## 1. Tìm spreadsheet (không hardcode id)
- `tool_search` nếu chưa thấy connector: `googledrive find file spreadsheet`.
- Gọi `connectors__googledrive__FIND_FILE` với `q: mimeType = 'application/vnd.google-apps.spreadsheet' and name contains 'Sổ Cái' and trashed = false`, `fields: files(id,name,modifiedTime,webViewLink)` → lấy `id` của "Sổ Cái Tổng — Quản Lý Toàn Bộ Repo".

## 2. Tìm hàng cuối thực (không đoán)
- Gọi `connectors__googledrive__GET_SPREADSHEET_VALUES` range `IZUMI_BOOK!A65:L75` (hoặc lùi/cộng thêm nếu cần) — người/agent khác (Izumi, Nagi, Claude) cũng ghi nên số hàng cuối thay đổi giữa các phiên.
- Hàng cuối có dữ liệu = N → append bắt đầu từ `N+1`.

## 3. Cột A..L (theo header hàng 1)
`Timestamp (+07) | Agent | Action | Branch | Commit SHA | PR # | Tóm tắt thay đổi | File chính | CI / QC | Trạng thái | Next Step / Blocker | Link`

- Timestamp: chạy `date "+%Y-%m-%d %H:%M"` (giờ máy là +07), không tự đoán giờ.
- Mỗi sự kiện một hàng; PR # chỉ điền số trần (ví dụ `31`), không điền `#31`. Ô không dùng điền `-`.
- Agent = tên người thực hiện thật (`Aoi`, `Izumi`, `Nagi`, `Claude`) — không ghi hộ để thay phê duyệt.

## 4. Ghi
Gọi `connectors__googledrive__UPDATE_SPREADSHEET_VALUES`:
- `spreadsheet_id`: id ở bước 1
- `range`: `IZUMI_BOOK!A{N+1}:L{N+count}` (range liền một khối, đúng 12 cột mỗi hàng)
- `value_input_option`: `RAW`
- `values`: list các hàng 12 phần tử
- Nếu trả `PROVIDER_ERROR`: rút gọn các ô (mô tả ≤ ~300–400 ký tự), giữ `RAW`, ghi từng hàng một (`range` 1 hàng) rồi `GET` đọc lại xác nhận; payload nhiều hàng/chữ dài dễ bị connector từ chối.

## 5. Xác minh
Gọi lại `GET_SPREADSHEET_VALUES` đúng range vừa ghi (`A{N+1}:F{N+count}` đủ để đối chiếu timestamp/agent/action/branch/sha/PR) và so khớp trước khi báo đã ghi.
