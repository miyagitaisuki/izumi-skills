---
name: len-video
description: >-
  Backup video bài giảng (Long 16:9 + Short 9:16) lên Google Drive, truy vấn mốc video đã lên lịch
  xa nhất trên YouTube, tính lịch đăng xen kẽ (video dài cách video dài 1 ngày trống, video ngắn cách
  video ngắn 1 ngày trống, giữ nguyên khung giờ của video xa nhất), tạo/kiểm mô tả chuẩn và lên lịch
  đăng bằng `izumi publish`. Kích hoạt khi người dùng gõ `/len-video` hoặc yêu cầu "upload drive và
  lên lịch đăng", "lên video", "lên lịch YouTube bài X".
---

# Lên Video & Lên Lịch Đăng YouTube (`/len-video`)

Quy trình trọn gói để backup video bài giảng (`<lesson>.final.mp4` & `<lesson>.short.final.mp4`) lên Google Drive và lên lịch đăng YouTube an toàn, **fail-closed** (chỉ chạy upload thật khi thầy đã duyệt rõ).

## Quy tắc cốt lõi

1. **Bắt buộc duyệt trước khi đăng thật:** Chỉ chạy upload/schedule thật (`izumi publish` không `--dry-run`) sau khi thầy đã duyệt rõ bài đó. Chưa duyệt → dừng ở `--dry-run`.
2. **Quy tắc lịch đăng chuẩn kênh:**
   - Truy vấn toàn bộ video đang ở trạng thái **scheduled** (`status.publishAt != null`) trên kênh YouTube.
   - Tách riêng **video dài xa nhất** (`max_long`) và **video ngắn xa nhất** (`max_short`, `PT <= 60S` hoặc chứa `Short`/`(Short)`).
   - **Cách nhau 1 ngày trống (cùng loại):**
     - `next_long = max_long + 2 ngày` (cùng khung giờ UTC/`+07:00` của `max_long`, mặc định `17:00:00+07:00` = `10:00:00Z`).
     - `next_short = max_short + 2 ngày` (cùng khung giờ UTC/`+07:00` của `max_short`, mặc định `17:00:00+07:00` = `10:00:00Z`).
     - Nếu chưa có video scheduled cùng loại → lùi về video **public** gần nhất cùng loại `+ 2 ngày` (nếu đã quá khứ thì lấy ngày mai `17:00:00+07:00`).
     - Kiểm tra không đụng ngày giữa Long và Short (mặc định xen kẽ `Long (D) → Short (D+1) → Long (D+2) → Short (D+3)`).
3. **Short không đặt thumbnail riêng:** Tuyệt đối **không** truyền `--thumbnail` cho video Short.
4. **Bảo mật:** Không in nội dung `client_secret.json`, `youtube_token.json`, access token hay refresh token ra log/chat.

## Các bước thực hiện

### 1. Kiểm tra đầu ra & QC pass
Trong `apps/opencut/lessons/<lesson>/`, xác nhận đủ:
- `<lesson>.final.mp4` + `<lesson>.final.qc-video.json` (`PASSED`) + `<lesson>.thumb.png` + `<lesson>.srt` (phụ đề song ngữ Nhật–Việt do `izumi pipeline build` sinh)
- `<lesson>.short.final.mp4` + `<lesson>.short.final.qc-video.json` (`PASSED`)
- `<lesson>.description.txt` (video dài) và `<lesson>.short.description.txt` (Short)
- Chưa có file mô tả → tạo theo mẫu bài trước cùng series (`AGENTS.md` quy tắc 18):
  - **Video dài:** tiêu đề chuẩn vidIQ (`<điều học được> | <Tên giáo trình> Bài X`, ≤100 ký tự), đủ 3 mục `Cách học hiệu quả:`, `Những việc không nên làm`, `Giấy phép và ghi công`, chapters lấy từ `<lesson>.markers.json`.
  - **Short:** giới thiệu mẫu câu + ví dụ đúng với audio/hình thực tế, dòng `Dự án: dạy tiếng Nhật bằng tiếng Nhật cho người Việt (OpenCut IMEJI).`, mục `Giấy phép và ghi công`, và dòng chờ `▶ Xem bài đầy đủ: https://youtu.be/<LONG_ID>`.

### 2. Kiểm tra quota YouTube & truy vấn lịch xa nhất
1. Chạy `izumi sync quota` (cần tối thiểu ~`3250` units cho 1 cặp Long + Short).
2. Truy vấn kênh (`channels?part=contentDetails,snippet&mine=true` → `uploads` playlist → `videos?part=snippet,status,contentDetails`) bằng OAuth token tại `~/.opencut/client_secret.json` + `~/.opencut/youtube_token.json` (refresh in-memory, không ghi/in secret).
3. In ra:
   - Mốc video **dài** xa nhất (`publishAt`, ID, tiêu đề) → `next_long`
   - Mốc video **ngắn** xa nhất (`publishAt`, ID, tiêu đề) → `next_short`

### 3. Backup lên Google Drive
Thư mục gốc `youtube`: `1J9YwznWigSZeSr0MB71R_JxvvTrGSyKl` (con: `MINNA/`, `THUONG-MAI/`, `tryn2/`, `KHAC/` → mỗi folder có `Long/` và `Short/`).
- Có `GDRIVE_ACCESS_TOKEN` → chạy `izumi sync backup apps/opencut/lessons/<lesson>`.
- Chưa có `GDRIVE_ACCESS_TOKEN` → dùng plugin CLI `gdrive mutate upload`:
  - Video dài → `<COURSE>/Long`
  - Video ngắn → `<COURSE>/Short`
  - Nếu gặp `403 RATE_LIMIT_EXCEEDED` (`defaultPerMinutePerProject`) → chờ 30–60s rồi retry (tối đa 3 lần). Vẫn bị chặn → báo rõ thầy retry sau.

### 4. Lên lịch đăng video **Dài** trước
1. Chạy kiểm tra:
   ```powershell
   izumi publish "apps/opencut/lessons/<lesson>/<lesson>.final.mp4" `
     --title "<tiêu đề dài>" `
     --description-file "apps/opencut/lessons/<lesson>/<lesson>.description.txt" `
     --thumbnail "apps/opencut/lessons/<lesson>/<lesson>.thumb.png" `
     --tags "日本語,JLPT,..." `
     --publish-at "<next_long>" `
     --qc-passed --approved-by thay --dry-run --json
   ```
2. Khi `gate_ready: true` (và đã có duyệt của thầy) → bỏ `--dry-run` để upload & lên lịch.
3. Lấy `video_id` trả về (`https://youtu.be/<LONG_ID>`).
4. **Tải phụ đề `<lesson>.srt` lên video dài:** hiện `izumi publish` chưa có cờ `--captions`, nên phải gọi YouTube Data API v3 `captions.insert` (`uploadType=multipart`, `language="ja"`, `name="日本語・Tiếng Việt"`) bằng token `~/.opencut/youtube_token.json` (scope `youtube.force-ssl`, quota `400` units) và kiểm lại bằng `captions.list` để thấy track không phải `asr`.

### 5. Cập nhật link video dài & lên lịch đăng **Short**
1. Thay `<LONG_ID>` thật vào dòng `▶ Xem bài đầy đủ: https://youtu.be/<LONG_ID>` trong `<lesson>.short.description.txt`.
2. Chạy `--dry-run` rồi upload thật (thêm `--short`, **không** truyền `--thumbnail`):
   ```powershell
   izumi publish "apps/opencut/lessons/<lesson>/<lesson>.short.final.mp4" `
     --title "<tiêu đề ngắn>" `
     --description-file "apps/opencut/lessons/<lesson>/<lesson>.short.description.txt" `
     --tags "日本語,JLPT,...,Shorts" `
     --publish-at "<next_short>" `
     --short --qc-passed --approved-by thay --json
   ```

### 6. Báo cáo gọn
Trình bày bảng tóm tắt gồm:
- Link Google Drive (`Long` & `Short`) hoặc trạng thái nếu Drive rate-limit
- Link YouTube (`Long` & `Short`) + lịch đăng theo cả **`+07:00`** và **`UTC`**
- Mốc video xa nhất cũ đã dùng làm gốc
- Quota YouTube đã dùng / còn lại (`izumi sync quota`)
