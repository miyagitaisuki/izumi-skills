---
name: kich-ban
description: "Soạn và chuẩn hóa file kịch bản thoại bài giảng tiếng Nhật (.script.vi.txt hoặc .script.txt) chuẩn sư phạm cho hệ sinh thái IZUMI_STUDIO_RUST (izumi pipeline build & AivisSpeech/TextTS) với hệ thẻ vai [1]/[2]/[3] (mặc định dàn giọng Izumi/Fumi/Hana hoặc dàn nhân vật tùy biến), furigana 漢字{かな} và giải nghĩa tiếng Việt sau //. Sử dụng khi cần viết riêng file kịch bản thoại .script.vi.txt từ giáo trình (Minna no Nihongo, Try! N2, tiếng Nhật thương mại) hoặc chuẩn hóa furigana mà không cần dựng storyboard/Blender."
---
# kich-ban

Soạn kịch bản bài giảng tiếng Nhật dạng `.script.vi.txt` (hoặc `.script.txt`) từ nguồn giáo trình do người dùng cung cấp để đưa vào quy trình dựng video bằng **`izumi pipeline build`** (`IZUMI_STUDIO_RUST`) và đọc tự động bằng **AivisSpeech / TextTS**. Toàn bộ lời thoại TTS đọc bằng tiếng Nhật, phần giải nghĩa trên màn hình viết bằng tiếng Việt sau dấu `//`.

## 0. Thông tin quản trị (Governance & Agent Contract)

- **Mục đích:** Chuẩn hóa cú pháp văn bản thoại `.script.vi.txt` (`[1]/[2]/[3]`, `[pause=...]`, `[sfx=...]`, furigana `漢字{かな}`, giải nghĩa sau `//`) và cấu trúc sư phạm 6 phần để TTS AivisSpeech/TextTS đọc chuẩn xác, không rớt gate ký tự hoặc sai cách đọc kanji.
- **Type:** `Pipeline` (đọc giáo trình nguồn → soạn 6 phần sư phạm → gắn furigana `漢字{かな}` & `//` → kiểm tra cú pháp & chạy `izumi gate director`).
- **Tái sử dụng (Reusability):** Áp dụng cho mọi khóa học tiếng Nhật (N5–N1, Minna no Nihongo, Try! N2, tiếng Nhật thương mại, hội thoại đời sống) và mọi dàn nhân vật 1–3 vai theo thẻ `[1]` (giáo viên/dẫn chuyện), `[2]` (học viên/đối thoại A), `[3]` (học viên/đối thoại B) — dàn Izumi/Fumi/Hana chỉ là cấu hình mặc định của kênh IZUMI.
- **Tác động lên `IZUMI_STUDIO_RUST`:**
  - *Giảm thời gian sản xuất:* `~45–55% (ước lượng)` thời gian soạn và rà soát tay kịch bản TTS tiếng Nhật kèm furigana + giải nghĩa tiếng Việt.
  - *Giảm lỗi:* `~70–80% (ước lượng)` lỗi đọc sai âm kanji/rendaku trên AivisSpeech, lỗi lộ tiếng Việt vào luồng TTS, lỗi nhầm dấu `|` của QBank hoặc thiếu `[pause=5000]` ở câu luyện tập.
  - *Tăng chất lượng đầu ra:* `~25–35% (ước lượng)` độ mượt nhịp đọc và tính sư phạm nhờ câu ngắn gọn cho TTS, tình huống trước công thức và nhịp nghỉ chuẩn.
  - *Tự động hóa pipeline:* Tự động hóa kiểm tra cú pháp thoại đầu vào cho `izumi gate director` và `izumi pipeline build --dry-run` (tránh vòng sửa tay sau khi đã render audio).
- **Overlap Audit:** Overlap `~25%` (`< 30%`, giữ riêng) với `director` (chỉ giao nhau ở quy tắc furigana `漢字{かな}` và ngôn ngữ Việt/Nhật; `kich-ban` chỉ làm file `.script.vi.txt` lẻ, còn `director` dựng trọn bộ `project.yaml`, `y-tuong.md`, `storyboard.json`, `stage_shots/*.json`). Overlap `0%` với `coder`, `builder`, `rigger`.
- **Agent Contract:**
  - `Input`: Dữ liệu giáo trình nguồn (từ vựng, ngữ pháp, hội thoại) + mã bài `<ma-bai>` + trình độ JLPT (N5–N1 / thương mại) + tùy chọn dàn vai `[1]/[2]/[3]`.
  - `Output`: File `apps/opencut/lessons/<ma-bai>/<ma-bai>.script.vi.txt` (UTF-8 không BOM, LF) + bảng rà soát furigana/luyện tập + lệnh kiểm nhanh trên PowerShell 5.1.
  - `Required Tools`: Công cụ ghi file (`write_file` / FxckMcp hoặc xuất khối text UTF-8), tùy chọn `izumi` CLI (`izumi gate director`, `izumi pipeline build --dry-run`) nếu chạy cục bộ.
  - `Cost`: `$0` phí API ngoài (chỉ tốn token LLM của trợ lý).
  - `Execution Time`: 2–5 phút/bài.
- **Dependency Risk:** **Rất thấp (2/10)** — đầu ra là file văn bản thuần UTF-8 (`.script.vi.txt`), không phụ thuộc GPU hay dịch vụ ngoài; chỉ phụ thuộc `izumi` CLI nếu muốn chạy gate cục bộ.
  - *Fallback:* Nếu không có kết nối FxckMcp/`izumi` CLI, xuất trọn vẹn nội dung file UTF-8 trong chat và tự rà soát thủ công theo mục "Rà soát kỹ thuật trước khi giao kết quả".
- **Nguồn tham khảo (`Sources`):**
  - [omer-metin/skills-for-antigravity — `video-scriptwriting/SKILL.md` (Apache-2.0)](https://github.com/omer-metin/skills-for-antigravity/blob/main/skills/video-scriptwriting/SKILL.md) — nguyên lý kịch bản video viết gọn theo nhịp nghe-nhìn, tôn trọng thời lượng từng câu, tách rõ phần nghe (TTS) và phần nhìn (màn hình).
  - [skindhu/skind-skills — `educational-video-creator/SKILL.md` (MIT)](https://github.com/skindhu/skind-skills/blob/main/skills/educational-video-creator/SKILL.md) — cấu trúc kịch bản giải thích giáo dục chuẩn hóa cho pipeline TTS + video.
  - SSOT nội bộ đối chiếu trên repo: `izumi-studio-rust/crates/izumi-gate/src/director.rs` & chuẩn furigana `漢字{かな}` của `IZUMI_STUDIO_RUST`.
- **Khi nào dùng:** Khi cần soạn riêng file kịch bản thoại `.script.vi.txt` / `.script.txt` từ giáo trình, hoặc rà soát/chuẩn hóa furigana `漢字{かな}` cho bài học tiếng Nhật trước khi dựng video.
- **Khi nào KHÔNG dùng:** Không dùng khi cần dựng trọn bộ đạo diễn gồm `project.yaml`, `storyboard.json`, `stage_shots/*.json` (dùng `director`), không dùng cho câu hỏi trắc nghiệm QBank dùng cú pháp `{漢字|かな}` (dùng `qbank-ra-de`), không dùng để viết `visuals.toml`/TSX (dùng `coder`), và không dùng để chỉnh sửa SSOT thế giới `worlds/<universe>/` hoặc chạy `izumi world close-episode` (dùng `worldbuilder`).
- **Ví dụ Input:** `Soạn file minna-13.script.vi.txt cho Minna no Nihongo Bài 13 (N5): ngữ pháp 〜がほしいです, 3 ví dụ, 1 hội thoại ngắn và 3 câu luyện tập kèm [pause=5000].`
- **Ví dụ Output:** File `apps/opencut/lessons/minna-13/minna-13.script.vi.txt` UTF-8 (LF) đủ 6 mục (`## Mở bài` → `## Tổng kết`), 100% kanji N5 gắn `漢字{かな}`, 0 ký tự `|`, kèm lệnh `izumi gate director "apps/opencut/lessons/minna-13"`.

## Quy chuẩn kỹ thuật

### File và mã hóa

- Thư mục đích: `apps/opencut/lessons/<ma-bai>/` (ví dụ `apps/opencut/lessons/minna-20/`, `apps/opencut/lessons/biz-mail-ch4-2/`).
- Tên file: `<ma-bai>.script.vi.txt` (ưu tiên cho bài mới) hoặc `<ma-bai>.script.txt`.
- Mã hóa: UTF-8 (không BOM), xuống dòng kiểu Unix (LF).
- Không đặt văn bản tiếng Việt đứng riêng thành dòng trong file. Tiếng Việt chỉ xuất hiện sau dấu `//` trên các dòng lời thoại.

### Nhân vật và thẻ điều khiển (Hệ thẻ vai AivisSpeech / TextTS)

Hệ 3 vai chuẩn (mặc định của kênh IZUMI; có thể ánh xạ sang dàn nhân vật khác nếu dự án yêu cầu):

- `[1]` Vai giáo viên / người dẫn chuyện (mặc định **Izumi — `いずみ先生`**) — giảng bài, đọc từ vựng, giải thích ngữ pháp, đặt câu hỏi luyện tập, tổng kết.
- `[2]` Vai giao tiếp A (mặc định **Fumi — `ふみ`**) — tham gia hội thoại, đặt câu hỏi học viên.
- `[3]` Vai giao tiếp B (mặc định **Hana — `はな`**) — tham gia hội thoại, đối đáp tình huống.

Quy tắc dòng lệnh trong file:

- Mỗi câu nói nằm trên một dòng riêng, bắt đầu bằng `[1] `, `[2] `, hoặc `[3] `.
- Không bao giờ để dòng có thẻ vai nhưng trống nội dung.
- Dòng bắt đầu bằng `## ` đánh dấu chương/phần bài học.
- Dòng bắt đầu bằng `# ` đơn là chú thích nội bộ, không được TTS đọc.
- Dòng hiệu ứng hoặc nghỉ nhịp dùng đúng cú pháp sau:
  - `[pause=5000]`: dừng 5 giây (dùng ngay sau câu hỏi luyện tập).
  - `[pause=1500]`: dừng ngắn giữa các ý hoặc khi chuyển mục.
  - `[sfx=<ten>]`, `[bgm=<ten>]`: chỉ dùng khi đã biết chính xác tên file/mood trong `apps/opencut/apps/intro/public/sfx/` (Local) hoặc `01_QUY-TAC/assets.md` (Cloud).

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

1. Kiểm tra dữ liệu nguồn từ người dùng & lấy lát cắt thế giới nhân vật:
   - Danh sách từ vựng kèm nghĩa tiếng Việt, điểm ngữ pháp, ví dụ mẫu, hội thoại trong giáo trình và trình độ JLPT (N5–N2 hoặc tiếng Nhật thương mại).
   - Nếu bài dùng từ **2 nhân vật trở lên** thuộc vũ trụ IZUMI (`izumi,fumi,hana` hoặc dàn khai báo trong `worlds/<universe>/`), gọi MCP `get_world_brief(cast=["izumi","fumi","hana"], lane="lesson", location_id="studio_main", universe="izumi_main")` (hoặc CLI `izumi world brief --cast izumi,fumi,hana --lane lesson`) ở đầu phiên để chốt đúng xưng hô theo lane (`いずみ先生`, không nhầm sang `いずみさん` của podcast), khẩu khí và ẩn `author_truth`.
   - Nếu thiếu nguồn chi tiết, chủ động soạn bản nháp theo giáo trình chuẩn và ghi chú rõ ở cuối để người dùng đối chiếu.

2. Xây dựng bài giảng mạch lạc (tình huống thực tế trước công thức, lý do cần dùng, câu cầu nối, câu hỏi tu từ, tổng kết):
   1. `## Mở bài` (**Cold Open Manga 4–5 câu**, mặc định từ 2026-12-17): mở thẳng tình huống hài hước/gây tò mò giữa `[2]` Fumi và `[3]` Hana (hoặc `[1]` Izumi chốt câu dẫn), gắn trực tiếp 1–2 mẫu ngữ pháp sẽ dạy trong bài; dùng khung `MangaColdOpenCard` (bong bóng thoại manga chỉ nhân vật, **không** khung thoại VN đáy).
   2. `## Từ vựng`: Izumi đọc từ mới/ngữ cảnh ngắn kèm nghĩa tiếng Việt sau `//`.
   3. `## Ngữ pháp 1`, `## Ngữ pháp 2`, ...: Nêu mẫu câu, quy tắc dùng và 3–5 ví dụ tự nhiên.
   4. `## Hội thoại`: 2–4 lượt hỏi đáp giao tiếp thực tế do `[2]` Fumi và `[3]` Hana đóng vai.
   5. `## Luyện tập`: Câu hỏi chọn/điền từ theo chu trình: đặt câu hỏi → `[pause=5000]` → đọc đáp án đúng và giải thích ngắn gọn.
   6. `## Tổng kết`: Izumi tóm tắt trọng tâm bài học và chào kết bài (pipeline tự nối bumper trắng–xanh Izumi Project sau `outro` cho cả Long và Short).

3. Rà soát kỹ thuật trước khi giao kết quả:
   - Quét toàn bộ văn bản đảm bảo furigana `漢字{かな}` chuẩn ngữ cảnh, không có dấu `|`, không có dòng thẻ vai rỗng, không có câu tiếng Việt đứng ngoài `//`.
   - Kiểm tra câu hỏi luyện tập có `[pause=5000]` và mỗi câu chỉ có 1 đáp án đúng.
   - Kiểm tra tính liên tục nhân vật & xưng hô (`W05..W09`) bằng MCP `check_world_continuity(lane="lesson", script_text=<nội_dung> | script_path=<đường_dẫn_trong_repo>, episode_id="<ma-bai>")` (chỉ truyền 1 trong 2; file ngoài `izumi-studio-rust` bắt buộc dùng `script_text`) hoặc lệnh `izumi world check --script` bên dưới để chặn rò `author_truth`, nhầm xưng hô hoặc phá tường thứ tư.

4. Xuất kịch bản và hướng dẫn kiểm tra bằng `izumi` CLI (chạy từ gốc repo `D:\AI\izumi-studio-rust` trên Windows PowerShell 5.1, tách dòng kiểm `$LASTEXITCODE` thay cho `&&`):
   - Xuất file `<ma-bai>.script.vi.txt` UTF-8 (LF) vào `apps/opencut/lessons/<ma-bai>/` và kèm lệnh kiểm tra nhanh:

```powershell
izumi world check --script "apps/opencut/lessons/<ma-bai>/<ma-bai>.script.vi.txt" --lane lesson --episode-id "<ma-bai>"
if ($LASTEXITCODE -ne 0) { throw "world continuity check failed" }
izumi gate director "apps/opencut/lessons/<ma-bai>"
if ($LASTEXITCODE -ne 0) { throw "gate director failed" }
izumi pipeline build "apps/opencut/lessons/<ma-bai>" --visuals toml --stage preview --dry-run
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
