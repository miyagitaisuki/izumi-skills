---
name: kich-ban
description: "Soạn file kịch bản bài giảng tiếng Nhật (.script.vi.txt hoặc .script.txt) chuẩn sư phạm cho hệ sinh thái IZUMI_STUDIO_RUST (izumi build & AivisSpeech/TextTS) với 3 vai chính thức Izumi (いずみ先生), Fumi, Hana kèm furigana 漢字{かな} và giải nghĩa tiếng Việt. Sử dụng khi người dùng yêu cầu viết kịch bản bài học tiếng Nhật, soạn script từ giáo trình (Minna no Nihongo, Try! N2, tiếng Nhật thương mại), tạo file .script.vi.txt, hoặc chuẩn hóa furigana."
---
# kich-ban

Soạn kịch bản bài giảng tiếng Nhật dạng `.script.vi.txt` (hoặc `.script.txt`) từ nguồn giáo trình do người dùng cung cấp để đưa vào quy trình dựng video bằng **`izumi build`** (`IZUMI_STUDIO_RUST`) và đọc tự động bằng **AivisSpeech / TextTS**. Toàn bộ lời thoại TTS đọc bằng tiếng Nhật, phần giải nghĩa trên màn hình viết bằng tiếng Việt sau dấu `//`.

## Khi nào sử dụng

- Người dùng yêu cầu tạo file kịch bản `.script.vi.txt` hoặc `.script.txt` cho bài học tiếng Nhật (Minna no Nihongo, Try! N2, tiếng Nhật thương mại).
- Người dùng gửi danh sách từ vựng, điểm ngữ pháp, hoặc hội thoại từ giáo trình và muốn chuyển thành kịch bản giảng dạy chuẩn sư phạm.
- Người dùng yêu cầu rà soát, chuẩn hóa furigana `漢字{かな}`, hoặc chỉnh sửa cấu trúc kịch bản trước khi chạy `izumi gate` / `izumi build`.

## Quy chuẩn kỹ thuật

### File và mã hóa

- Thư mục đích: `lessons/<ma-bai>/` (ví dụ `lessons/minna-20/`, `lessons/biz-mail-ch4-2/`).
- Tên file: `<ma-bai>.script.vi.txt` (ưu tiên cho bài mới) hoặc `<ma-bai>.script.txt`.
- Mã hóa: UTF-8 (không BOM), xuống dòng kiểu Unix (LF).
- Không đặt văn bản tiếng Việt đứng riêng thành dòng trong file. Tiếng Việt chỉ xuất hiện sau dấu `//` trên các dòng lời thoại.

### Nhân vật và thẻ điều khiển (Dàn giọng chính thức AivisSpeech)

Ba vai chính thức của kênh IZUMI:

- `[1]` Giáo viên **Izumi (`いずみ先生`)** — giảng bài, đọc từ vựng, giải thích ngữ pháp, đặt câu hỏi luyện tập, tổng kết.
- `[2]` Nhân vật giao tiếp nam **Fumi (`ふみ`)** — tham gia hội thoại, đặt câu hỏi học viên.
- `[3]` Nhân vật giao tiếp nữ **Hana (`はな`)** — tham gia hội thoại, đối đáp tình huống.

Quy tắc dòng lệnh trong file:

- Mỗi câu nói nằm trên một dòng riêng, bắt đầu bằng `[1] `, `[2] `, hoặc `[3] `.
- Không bao giờ để dòng có thẻ vai nhưng trống nội dung.
- Dòng bắt đầu bằng `## ` đánh dấu chương/phần bài học.
- Dòng bắt đầu bằng `# ` đơn là chú thích nội bộ, không được TTS đọc.
- Dòng hiệu ứng hoặc nghỉ nhịp dùng đúng cú pháp sau:
  - `[pause=5000]`: dừng 5 giây (dùng ngay sau câu hỏi luyện tập).
  - `[pause=1500]`: dừng ngắn giữa các ý hoặc khi chuyển mục.
  - `[sfx=<ten>]`, `[bgm=<ten>]`: chỉ dùng khi đã biết chính xác tên file/mood trong `01_QUY-TAC/assets.md`.

### Quy tắc furigana (bắt buộc)

- Mọi chữ Hán cần đọc chuẩn đều gắn furigana ngay phía sau theo mẫu `漢字{かな}`, ví dụ `今日{きょう}`, `第{だい}5課{か}`, `図書館{としょかん}` (N5/N4 gắn furigana cho mọi kanji; N2/thương mại gắn cho kanji hiếm hoặc dễ đọc nhầm).
- Cách đọc trong ngoặc nhọn phải khớp đúng ngữ cảnh (ví dụ `行{い}きます`, không viết `行{ゆ}きます`).
- Không dùng ký tự `|` trong file kịch bản (dấu này chỉ dùng cho QBank).
- Mục tiêu là 0 chữ Hán thiếu furigana ở cấp N5/N4 để tránh cảnh báo gate/TTS phải tự đoán cách đọc.
- Chữ số Ả Rập và chữ La-tinh (như `5`, `N5`, `N2`) không cần furigana. Viết `第4課`, không viết `四課`.

### Giải nghĩa tiếng Việt trên màn hình

- Thêm ` // <nghĩa hoặc giải thích tiếng Việt>` ở cuối dòng lời thoại tiếng Nhật để hiển thị trên màn hình mà không bị TTS đọc.
- Chỉ dòng có thẻ vai (`[1]`, `[2]`, `[3]`) mới gắn `//`.
- Mặc định luôn có phần `//` giải nghĩa tiếng Việt theo đúng yêu cầu sư phạm, trừ khi người dùng yêu cầu bản thuần tiếng Nhật.

Ví dụ:

```text
[1] 図書館{としょかん}へ行{い}きます。 // Tôi đi đến thư viện.
```

### Độ dài và nhịp độ (`lane: creative`)

- Linh hoạt số dòng và thời lượng theo mục tiêu bài (không ép cứng `80–120` dòng), nhưng giữ mỗi câu nói súc tích, tự nhiên để TTS ngắt nghỉ mượt và phụ đề không bị tràn khung (nên tách câu giải thích quá dài thành 2 dòng ngắn liên tiếp).
- Mỗi điểm ngữ pháp thường có 3–5 ví dụ sát tình huống thực tế.
- Phần luyện tập thường có 3 câu hỏi, mỗi câu chỉ có đúng một đáp án đúng, kèm `[pause=5000]` trước khi công bố đáp án.

## Quy trình soạn kịch bản

1. Kiểm tra dữ liệu nguồn từ người dùng:
   - Danh sách từ vựng kèm nghĩa tiếng Việt, điểm ngữ pháp, ví dụ mẫu, hội thoại trong giáo trình và trình độ JLPT (N5–N2 hoặc tiếng Nhật thương mại).
   - Nếu thiếu nguồn chi tiết, chủ động soạn bản nháp theo giáo trình chuẩn và ghi chú rõ ở cuối để người dùng đối chiếu.

2. Xây dựng bài giảng mạch lạc (tình huống thực tế trước công thức, lý do cần dùng, câu cầu nối, câu hỏi tu từ, tổng kết):
   1. `## Mở bài`: Izumi (`[1]`) chào học viên, nêu số bài và chủ đề chính.
   2. `## Từ vựng`: Izumi đọc từ mới/ngữ cảnh ngắn kèm nghĩa tiếng Việt sau `//`.
   3. `## Ngữ pháp 1`, `## Ngữ pháp 2`, ...: Nêu mẫu câu, quy tắc dùng và 3–5 ví dụ tự nhiên.
   4. `## Hội thoại`: 2–4 lượt hỏi đáp giao tiếp thực tế do `[2]` Fumi và `[3]` Hana đóng vai.
   5. `## Luyện tập`: Câu hỏi chọn/điền từ theo chu trình: đặt câu hỏi → `[pause=5000]` → đọc đáp án đúng và giải thích ngắn gọn.
   6. `## Tổng kết`: Izumi tóm tắt trọng tâm bài học và chào kết bài.

3. Rà soát kỹ thuật trước khi giao kết quả:
   - Quét toàn bộ văn bản đảm bảo furigana `漢字{かな}` chuẩn ngữ cảnh, không có dấu `|`, không có dòng thẻ vai rỗng, không có câu tiếng Việt đứng ngoài `//`.
   - Kiểm tra câu hỏi luyện tập có `[pause=5000]` và mỗi câu chỉ có 1 đáp án đúng.

4. Xuất kịch bản và hướng dẫn kiểm tra bằng `izumi` CLI:
   - Xuất file `<ma-bai>.script.vi.txt` UTF-8 (LF) và kèm lệnh kiểm tra nhanh trên máy:

```bash
izumi gate director lessons/<ma-bai>
izumi build lessons/<ma-bai> --dry-run
```

## Mẫu cấu trúc nhanh

```text
# Bài mẫu - chuẩn định dạng kich-ban (IZUMI_STUDIO_RUST)
## Mở bài
[1] みなさん、こんにちは。いずみです。 // Xin chào mọi người. Cô là Izumi.
[1] 今日{きょう}は第{だい}13課{か}を勉強{べんきょう}しましょう。 // Hôm nay chúng ta cùng học Bài 13 nhé.
[pause=1500]

## Từ vựng
[1] 遊{あそ}びます。 // Chơi, đi chơi.

## Ngữ pháp 1
[1] 「名詞{めいし}がほしいです」を勉強{べんきょう}します。 // Chúng ta học mẫu câu "Danh từ + が ほしいです" (Muốn có thứ gì đó).
[1] 新{あたら}しい車{くるま}がほしいです。 // Tôi muốn có một chiếc ô tô mới.

## Hội thoại
[2] はなさん、今{いま}何{なに}が一番{いちばん}ほしいですか。 // Hana ơi, bây giờ bạn muốn có gì nhất?
[3] 新{あたら}しいカメラがほしいです。 // Mình muốn có một chiếc máy ảnh mới.

## Luyện tập
[1] 問題{もんだい}1。車{くるま}、かっこ、ほしいです。 // Câu 1: Điền trợ từ vào chỗ trống: 車 ( ) ほしいです。
[pause=5000]
[1] 答{こた}えは「が」です。 // Đáp án là trợ từ "が".
[1] 「ほしい」の前{まえ}は「が」を使{つか}います。 // Trước tính từ "ほしい" dùng trợ từ "が".

## Tổng kết
[1] 今日{きょう}は希望{きぼう}の言{い}い方{かた}を学{まな}びました。 // Hôm nay chúng ta đã học cách nói về mong muốn.
[1] お疲{つか}れ様{さま}でした。また次{つぎ}のレッスンで会{あ}いましょう。 // Cảm ơn các bạn đã học chăm chỉ. Hẹn gặp lại ở bài học tiếp theo.
```

## Lỗi thường gặp cần tránh

- Thiếu furigana ở các chữ Hán nhỏ hoặc chữ Hán lặp lại ở cấp N5/N4 (`第{だい}`, `課{か}`, `前{まえ}`, `方{かた}`): gắn đủ cho mọi lần xuất hiện.
- Nhầm cách đọc âm ghép hoặc biến âm (rendaku, trường âm, âm ngắt): luôn kiểm tra đọc chuẩn theo ngữ cảnh (`一番{いちばん}`, `図書館{としょかん}`, `行{い}きます`).
- Viết tiếng Việt trực tiếp sau `[1]`: tuyệt đối tránh vì AivisSpeech/TextTS chỉ đọc tiếng Nhật; luôn đặt giải thích tiếng Việt sau `//`.
