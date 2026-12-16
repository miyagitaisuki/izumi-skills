---
name: kich-ban
description: Soạn file kịch bản bài giảng tiếng Nhật (.script.vi.txt hoặc .script.txt) chuẩn sư phạm cho hệ sinh thái IZUMI_STUDIO_RUST (izumi build & AivisSpeech/TextTS) với 3 vai chính thức Izumi (いずみ先生), Fumi, Hana kèm furigana 漢字{かな} và giải nghĩa tiếng Việt.
version: 1.0.0
metadata:
  hermes:
    tags: ["izumi", "script", "japanese", "aivis", "furigana"]
    related_skills: ["director", "coder"]
---
# kich-ban

Soạn kịch bản bài giảng tiếng Nhật dạng `.script.vi.txt` (UTF-8 không BOM, LF) cho `izumi build` (`IZUMI_STUDIO_RUST`) và AivisSpeech / TextTS.

## Nhân vật & Cú pháp
- `[1]` Giáo viên **Izumi (`いずみ先生`)**; `[2]` **Fumi (`ふみ`)**; `[3]` **Hana (`はな`)**.
- Mỗi câu thoại trên một dòng bắt đầu bằng `[1] `, `[2] `, hoặc `[3] `. Không để dòng thẻ vai trống.
- `## ` đánh dấu chương; `# ` là chú thích nội bộ.
- `[pause=5000]` sau câu hỏi luyện tập; `[pause=1500]` nghỉ ngắn.
- Tiếng Việt chỉ đặt sau dấu `//` trên dòng lời thoại tiếng Nhật, không đứng riêng thành dòng.

## Quy tắc Furigana
- Gắn furigana `漢字{かな}` chuẩn ngữ cảnh (N5/N4 mọi kanji; N2/thương mại kanji hiếm). Không dùng ký tự `|` (chỉ dùng cho QBank). Viết `第4課`, không viết `四課`.

## Cue numbering — ràng buộc với storyboard
- Mỗi dòng thoại là một cue, đánh số 0-based theo thứ tự file: dòng thoại đầu tiên là `u00`.
- Dòng `## ` (chương), `# ` (chú thích) và `[pause=...]` không tiêu thụ cue.
- Danh sách chuẩn là output của `python pipeline/1_get_brief.py lessons/<bai>` (mục "Nguồn Thoại / Audio-First Anchors"), kể cả khi chưa có file audio manifest. Dùng nó để điền `anchor` trong `storyboard.json`.
- Thêm hoặc xoá một dòng thoại giữa chừng làm lệch mọi cảnh sau nó mà gate không báo lỗi; nếu sửa script thì phải chạy lại `1_get_brief` và cập nhật toàn bộ `anchor` tương ứng.

## Kiểm tra bằng CLI
```bash
izumi gate director lessons/<ma-bai>
izumi build lessons/<ma-bai> --dry-run
```
