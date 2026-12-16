# Ghi Sổ Cái Tổng qua Composio (Google Sheets)

Dùng khi được giao ghi Sổ Cái (Sổ Cái Tổng — Quản Lý Toàn Bộ Repo) và tài khoản Composio đã nối `googlesheets`.
Quy tắc ghi dòng nào (PUSH / PR_OPEN / CI_CHECK / MERGE / NOTE, NOTE khi phiên khác merge) vẫn theo SKILL.md §9 — file này chỉ là đường viết.

## Kiểm tra kết nối trước khi hứa

```bash
~/.composio/composio.exe connections list   # cần thấy googlesheets ACTIVE
```

- Chỉ `googlesheets` là đủ để đọc/ghi theo ID sheet đã biết; toolkit `googledrive` (FIND_FILE) có thể chưa nối —
  khi đó không tìm file bằng tên được, dùng ID sheet đã biết từ các phiên trước, không đoán ID mới.
- Viết sheet là hành động thay đổi trạng thái: chỉ ghi khi người dùng yêu cầu rõ ("viết sổ", "ghi sổ" ...).
  Đọc trước/ghi sau không cần xin phép riêng từng dòng khi đã có lệnh ghi sổ.

## Quy trình (theo thứ tự)

1. **Đọc đuôi tab trước để khỏi ghi trùng:** `GOOGLESHEETS_VALUES_GET` với `range: "<TAB>!A1:L500"`,
   in các dòng cuối (Timestamp, Agent, Action, Branch, SHA, PR). Dòng nào đã có thì bỏ qua, chỉ ghi dòng thiếu.
2. **Soạn payload §9** (số liệu đã kiểm chứng thật: `created_at`/`merged_at`/`merged_by` từ `gh api .../pulls/<n>`,
   trạng thái từng job từ `gh pr checks`). Timestamp cột đầu theo giờ +07 (`YYYY-MM-DD H:MM`).
   Cột theo đúng thứ tự 12 cột: Timestamp (+07) | Agent | Action | Branch | Commit SHA | PR # | Tóm tắt thay đổi | File chính | CI / QC | Trạng thái | Next Step / Blocker | Link.
   `Agent` là người thực hiện hành động (phiên khác mở PR thì giữ tên phiên đó; mình ghi hộ thì summary nói rõ).
3. **Ghi bằng APPEND, không UPDATE ô cố định:** `GOOGLESHEETS_SPREADSHEETS_VALUES_APPEND` với
   `range: "<TAB>!A:L"`, `valueInputOption: "USER_ENTERED"`, `values` là mảng các dòng.
   Viết body JSON ra file scratch rồi truyền `-d @file` — không nhúng JSON dài vào lệnh trần.
4. **Đọc lại để xác minh:** GET lại vùng vừa ghi, đối chiếu đủ số dòng và đúng 6 cột đầu trước khi báo xong.
   Báo cáo chỉ nêu những gì GET trả về, không nêu nội dung mình đã gửi đi.

## Pitfall

- APPEND trả `successful: true` vẫn phải đọc lại: xác minh hiệu lực bằng dữ liệu đọc về, không bằng kết quả lệnh ghi.
- `merged_by` lấy từ API pull (người bấm merge), `merge_commit.sha` có thể null trên API pulls — lấy merge commit
  từ `gh pr view --json mergeCommit` thay vì đoán từ head SHA.
