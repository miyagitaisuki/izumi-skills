---
name: con-do
description: "QC nghiêm ngặt và tự động vá lỗi cho code, prompt, skill, kế hoạch hoặc tài liệu vừa làm xong. Dùng khi người dùng gọi /con-do hoặc yêu cầu \"soi lỗi\", \"chất vấn lại\", \"tìm trường hợp biên\", \"kiểm tra còn sót gì không\", \"phản biện phương án này\", hoặc cần QC vòng tiếp theo sau khi sửa."
---
# /con-do — QC độc lập & Tự động vá

Mục tiêu: phá thói quen "đoán theo tên file", "chỉ làm đúng phần được giao" và thiên kiến tự chấm bài mình. Cách làm: đối chiếu yêu cầu gốc, xác minh trực tiếp từ nguồn thật, giao việc chất vấn cho **subagent độc lập**, rồi vá lỗi ngay trong hàng rào an toàn.

**Chế độ mặc định: QC & Tự động vá (Auto-Fix).** Chuyển sang **Chỉ đọc (Read-Only)** khi:
- Người dùng yêu cầu (ví dụ: "chỉ soi, chưa sửa", "/con-do chỉ đọc").
- Kết quả QC là **REJECT** (sai hướng cốt lõi).
- Bản vá đòi hỏi thao tác xóa/hủy không thể đảo ngược, đổi API/schema công khai, đổi kiến trúc, hoặc thêm/bỏ tính năng.
- Bản vá làm thay đổi **ý đồ của tác giả**: chiến lược của prompt, yêu cầu nghiệp vụ, lập luận chính hoặc kết luận của tài liệu/kế hoạch.

**Chỉ tự vá khi bản vá thỏa cả 4 điều kiện:** (1) sửa cục bộ; (2) không đổi hành vi công khai; (3) không đổi yêu cầu nghiệp vụ hay ý đồ tác giả; (4) không đổi kiến trúc. Thiếu 1 điều kiện → đưa vào mục "Cần người dùng quyết".

## Khi nào sử dụng

- Người dùng gọi `/con-do` sau khi hoàn thành bản nháp, đoạn code, prompt giao việc, skill, kế hoạch, kịch bản hoặc tài liệu.
- Người dùng yêu cầu "soi lỗi", "chất vấn lại", "tìm trường hợp biên", "kiểm tra xem còn sót gì không", "phản biện phương án này".
- Cần chạy QC vòng tiếp theo để xác nhận bản vá đã xử lý dứt điểm lỗi cũ và không gây lỗi hồi quy.

## Bước 1: Khóa phạm vi và gom hồ sơ kiểm tra

1. Tóm tắt trong 1–2 câu: đối tượng cần QC và mục tiêu ban đầu của nó.
2. Gom **Hồ sơ kiểm tra**, chép nguyên văn, không diễn giải lại:
   - **Yêu cầu gốc** của người dùng (lời lệnh ban đầu và các lần bổ sung).
   - **Ràng buộc âm**: điều người dùng cấm, giới hạn phạm vi, quy tắc repo (`AGENTS.md`, `GEMINI.md`, `.agents/rules` nếu có), định dạng bắt buộc.
   - **Thành phẩm**: danh sách đường dẫn file / diff / nội dung cần QC.
   - **Danh sách yêu cầu đánh số**: tách yêu cầu gốc và ràng buộc âm thành từng dòng `REQ-01`, `REQ-02`, … (mỗi dòng một yêu cầu kiểm được, giữ sát lời người dùng). Danh sách này là xương sống của Ma trận đối chiếu yêu cầu ở Bước 3. Gắn nhãn nguồn cho từng REQ:
     - `[BẮT BUỘC]` — **chỉ** khi người dùng nêu rõ yêu cầu đó (trong lời lệnh, bản kế hoạch đã duyệt, hoặc file quy tắc của repo).
     - `[NÊN CÓ]` — chuẩn chung hợp lý (tương thích ngược, có test…) mà người dùng không nêu.
     - `[SUY RA]` — agent tự suy từ chính thành phẩm.
   - **Có hợp đồng `/dau-gau`** (file `contracts/HD-*.md` hoặc khối `HỢP ĐỒNG GIAO VIỆC` trong hội thoại): mở file, chép nguyên `REQ-xx` làm danh sách REQ (giữ số, nhãn và phần `Kiểm:`); `CẤM-xx` thành ràng buộc âm `[BẮT BUỘC]` nối tiếp số REQ; nhãn `[GIẢ ĐỊNH]` tính là `[NÊN CÓ]`. Không đặt lại REQ khác nghĩa; thấy hợp đồng bỏ sót thì chỉ thêm `[SUY RA]`. Hợp đồng chia chặng → chỉ kiểm REQ của chặng vừa nộp + mọi `CẤM`. Có nhiều bản (`-v2`…) → dùng bản mới nhất.
   - **Không có yêu cầu gốc** (người dùng chỉ đưa file/patch): hỏi người dùng lời lệnh gốc trước khi kiểm. Nếu người dùng không có hoặc bảo "cứ QC": ghi dòng `⚠ REQ suy ra từ sản phẩm — không có yêu cầu gốc` ngay trên Ma trận, mọi REQ khi đó là `[SUY RA]` hoặc `[NÊN CÓ]`, và mức tin cậy cuối **tối đa L2**.
3. **KHÔNG đưa vào hồ sơ**: lập luận, nhật ký làm việc, lý do chọn cách làm, tự đánh giá của agent đã làm ra thành phẩm. Người kiểm phải nhìn sản phẩm như người ngoài. Bảng khai ĐẠT/HỎNG của agent thực thi (mục [4] hợp đồng `/dau-gau`) cũng là tự đánh giá: không đưa vào hồ sơ, chỉ lấy lệnh/đường dẫn bằng chứng trong đó để người kiểm tự chạy lại.
4. Thiếu yêu cầu gốc hoặc không xác định được thành phẩm → hỏi người dùng, không tự đoán.

## Bước 2: Phái hội đồng subagent chất vấn

### 2.1. Luật bắt buộc cho mọi người kiểm

- **Cấm đoán theo tên (Zero-Assumption):** mọi tên file, hàm, đường dẫn, cờ CLI, schema, workflow CI được nhắc tới **phải được mở đọc hoặc chạy kiểm chứng trực tiếp**. Không truy cập được → gắn nhãn `[CHƯA XÁC MINH]` và nêu rủi ro.
- **Đặc tả phải lấy từ nơi tiêu thụ thật:** mọi khẳng định về định dạng/đặc tả ("cú pháp chuẩn", "schema hỗ trợ X", "API nhận Y") phải được đối chiếu với **code tiêu thụ thật** (parser, deserializer, hàm đọc dữ liệu, consumer phía sau) hoặc tài liệu đặc tả chính thức, kèm `file:line`. **Không lấy ví dụ, test, comment hay tên trường làm chuẩn.** Phải **lần theo đường chạy thật từ điểm vào** (lệnh/hàm build, loader) **tới hàm kiểm hợp lệ cuối cùng** và ghi lại chuỗi gọi (`a.rs:10 → b.rs:20 → validate()`); một hàm chỉ "có đọc" dữ liệu (đếm, thống kê, hiển thị) chưa đủ làm chuẩn. Không tìm được nơi tiêu thụ → `[CHƯA XÁC MINH]`, và **không được** viết bản vá mở rộng hỗ trợ định dạng đó.
- **Không tự xác nhận:** bản vá hoặc commit trước đó do AI làm ra (kể cả `HEAD` nếu là sản phẩm của chính quy trình này) **không phải bằng chứng** cho việc "đã đúng". Chỉ code tiêu thụ thật, tài liệu đặc tả, kết quả lệnh hoặc lời người dùng mới là bằng chứng.
- **Có bằng chứng mới bắt lỗi (Evidence-or-Drop):** mỗi phát hiện kèm ít nhất một loại bằng chứng: `file:line`; đoạn trích nguyên văn (kèm vị trí: mục/đoạn/tiêu đề); kết quả lệnh; tài liệu nguồn (tên + vị trí); hoặc mã `REQ-xx` bị vi phạm. Với lỗi "thiếu" (ví dụ kế hoạch thiếu bước rollback), bằng chứng là `REQ-xx` hoặc tiêu chuẩn liên quan + xác nhận đã tìm trong toàn bộ thành phẩm mà không thấy. Không có bằng chứng thì bỏ. Khía cạnh nào ổn thì ghi "Không phát hiện rủi ro đáng kể".
- Mỗi phát hiện ghi: mức độ (Blocker / Warning / Nitpick), bằng chứng, **bản vá đề xuất cụ thể** (đoạn thay thế hoặc diff).
- Người kiểm **chỉ đọc và chạy kiểm tra, không sửa file**.

### 2.2. Chọn quy mô & Model QC

- **Chế độ Đầy đủ** (code nhiều file, kiến trúc, prompt kỹ thuật, skill, kế hoạch, tài liệu dài): gọi `invoke_subagent` **3 lần song song**, mỗi subagent một vai bên dưới (dùng subagent `research` hoặc subagent tùy chỉnh chỉ có quyền đọc và chạy lệnh). Lời giao việc gồm: vai trò + Hồ sơ kiểm tra (Bước 1) + Luật 2.1.
- **Chế độ Gọn** (1 file ngắn, dưới khoảng 5 yêu cầu, 1 câu lệnh, bản nháp nhỏ): gọi **1 subagent** rà đủ cả 3 vai.
- **Đổi model QC (tùy chọn theo nền tảng):** nếu nền tảng / công cụ `invoke_subagent` hỗ trợ chỉ định model khác với model chính đang chạy, ưu tiên chọn một model khác cho subagent QC để giảm thiên kiến đồng nhất. Nếu nền tảng không hỗ trợ đổi model thì dùng model mặc định và tiếp tục bình thường (không báo lỗi).
- **Không gọi được subagent** (công cụ không có hoặc lỗi sau 1 lần thử lại): tự kiểm theo đúng 3 vai, và ghi rõ ở đầu báo cáo: `⚠ KHÔNG KIỂM ĐỘC LẬP — tự kiểm, có thể còn thiên kiến`.

**Mức tin cậy QC (ghi kèm mọi trạng thái cuối):**
- `L3` — 3 subagent độc lập (Chế độ Đầy đủ chạy đủ 3 vai).
- `L2` — 1 subagent độc lập (Chế độ Gọn, hoặc Chế độ Đầy đủ chỉ gọi được 1–2 subagent).
- `L1` — không có subagent, tự kiểm. **Độ tin cậy thấp.**
- **Trần mức tin cậy:** REQ suy ra từ sản phẩm (không có yêu cầu gốc) → tối đa `L2`, dù có 3 subagent.

### 2.3. Ba vai kiểm tra

1. **Soi Xung Quanh (Context & Ripple-Effect):** tương thích ngược; module/skill bị xung đột; commit gần nhất (`git log -n 5`); bộ lọc CI (`paths-filter` / `ci_changes`); khác biệt Local vs. CI/Cloud (file bị `.gitignore`, thiếu credentials/API ngoài, khác HĐH); quy tắc nội bộ dự án. **Thư mục không phải repo git hoặc không có CI** → bỏ qua mục tương ứng và ghi "Không áp dụng: <lý do>", không báo lỗi.
2. **Săn Trường Hợp Biên (Edge-Case Hunter):** đầu vào rỗng, quá lớn, sai định dạng; đường dẫn lệch, có dấu cách/Unicode; thiếu quyền; mất mạng; thao tác lặp; múi giờ/HĐH; chỗ thiếu fail-closed (dễ đẩy dữ liệu hỏng hoặc nuốt lỗi ngầm).
3. **Phản Biện Thực Chiến (Devil's Advocate):** **điền Ma trận đối chiếu yêu cầu** cho từng `REQ-xx` (Bước 3); chỉ ra phần làm thừa ngoài mọi REQ; giả định ngầm; nguồn chân lý (Single Source of Truth) dễ lệch về sau; "chỗ nào đẹp trên giấy nhưng chạy thật sẽ khựng hoặc bị bỏ qua?".

### 2.4. Checklist bổ sung theo ngữ cảnh (áp dụng khi đúng loại thành phẩm)

- **Khi soi module AI Evaluator / LLM-as-a-Judge (chấm điểm, phân loại, critic):** bắt buộc rà 5 chốt: (1) khóa `temperature = 0.0` (hoặc mức thấp nhất hỗ trợ) để tránh dao động điểm; (2) retry có backoff cho `429/5xx`; (3) prompt có barem thang điểm rõ ràng + yêu cầu trích bằng chứng cụ thể cho mọi điểm trừ; (4) xác thực schema 1-1 (`score <= weight`, đủ khóa, không kẹp điểm fail-open và không chấm `0` ngầm); (5) lấy mẫu dữ liệu rải đều đầu–giữa–cuối thay vì cắt cứng đầu danh sách.
- **Khi soi `.patch` Rust/code xuất từ môi trường Cloud không có trình biên dịch:** bắt buộc kiểm tra giới hạn độ dài dòng theo `rustfmt.toml` (`max_width`), kiểm tra xem nhánh fail-closed mới có vô tình làm "rỗng ruột" (chặn sớm trước nhánh mục tiêu) của test cũ nào không, và gắn nhãn `[CHƯA XÁC MINH]` cho các lệnh build/test chưa chạy được.
- **Khi soi video MP4 / bản render chuyển động (intro, bài giảng, animation, Remotion):** bắt buộc kiểm **cả luồng thời gian lẫn thông số kỹ thuật**, tuyệt đối **CẤM** kết luận `PASS` hoặc hoàn tất QC chỉ từ vài ảnh preview tĩnh tròn giây (`1.0s`, `4.0s`, `7.0s`...) vì dễ rơi trúng pha trùng nhịp (aliasing) của dao động chu kỳ. Phải đủ 4 chốt sau:
  1. **Kiểm chuyển động toàn clip (bắt buộc):** đọc trực tiếp stream `.mp4` (hoặc xuất contact sheet tối thiểu `2fps` — `0.5s`/ô — với clip ≤ 15s, và `>= 1fps` + các đoạn nghi chuyển cảnh ở `2–4fps` cho clip dài hơn). Lệnh mẫu:
     `ffmpeg -y -i <input.mp4> -vf "fps=2,scale=384:216,drawtext=text='%{pts\:hms}':x=10:y=10:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=5x4" -frames:v 1 contact_2fps.jpg`
     Soi kỹ nhân vật/object có bị **tụt, nhấp nháy, biến mất, cắt chóp đầu hoặc tràn mép** ở các mốc **giữa giây** (`0.5s`, `1.5s`, `2.5s`...) và lúc mở/đóng chuyển cảnh không.
  2. **Đồng bộ timeline giữa các lớp:** kiểm chữ/badge/quote có hiện đúng lúc nhân vật đang có mặt và đúng khung hình không; nếu có tiếng Nhật, kiểm furigana/nghĩa Việt đúng quy chuẩn dự án.
  3. **Kiểm thông số đầu ra bằng `ffprobe`:** xác nhận đủ luồng audio nếu là bản đăng phát (không câm ngoài ý muốn), đúng độ phân giải/FPS/thời lượng, và chuẩn hệ màu phát sóng YouTube HD (`pix_fmt: yuv420p`, `color_space/primaries/transfer: bt709`, `color_range: tv`). Lệch `yuvj420p / bt470bg / pc` → đánh tối thiểu `Warning` (hoặc `Blocker` khi nghiệm thu bản đăng YouTube).
  4. **Trạng thái fail-closed khi thiếu công cụ video:** không mở xem được trực tiếp `.mp4` và cũng không trích được contact sheet dày khung hình → gắn nhãn `[CHƯA XÁC MINH]` cho tiêu chí chuyển động và **cấm đánh `PASS`**.

### 2.5. Chạy bộ gate repo trên Windows (khi QC cục bộ cần chứng minh bằng lệnh)

- Chạy từng gate riêng từ đúng working-directory mà CI workflow của nó dùng (mở file workflow kiểm tra `working-directory` trước — test của subdir thường phải chạy từ subdir đó; chạy sai thư mục gây fail giả như thiếu table/fixture) và ghi exit code thật; không suy kết luận từ `| tail` hay output bị cắt.
- **Pitfall PATH/git:** trên máy Windows có MSYS, `PATH` có thể trỏ `git` tới binary MSYS/Unix (`/ucrt64/bin/git`); Windows Python và cargo Windows spawn nó nên thất bại `PermissionError [WinError 5] Access is denied` — dù code không có lỗi. Gặp lỗi này ở `python tools/test_architecture.py` hoặc `cargo deny check`: chạy lại với `PATH` đặt `C:\Program Files\Git\cmd` lên trước (và dùng `python -m ruff` khi `ruff` không có trong PATH) trước khi báo đỏ.
- **Pitfall native dependency:** gate workspace có thể dừng ở build script của crate cần lib gốc (ví dụ `ffmpeg-sys-next` thiếu `libavutil/avutil.h`). Đó là blocker môi trường, không phải lỗi lint/test. Chạy lại cùng gate với `-p` cho crate core để tách "core xanh" khỏi "workspace bị chặn"; báo rõ "blocked by `<crate>`, core green" chứ không báo pass hay fail chung.
- **Đừng đồng nhất một script gọn với 7/7:** nếu dùng `tools/review.ps1`, kiểm tra nó có chạy đủ bộ gate hay chỉ một phần; không báo "xanh" khi chỉ một lớp được chạy.
- Phân loại trước khi sửa: lỗi code / lỗi môi trường / giới hạn đã biết. Nghi fail có sẵn thì chứng minh bằng `git stash -u`, chạy lại gate đó trên cây sạch, rồi `stash pop` — fail y hệt trên cây sạch mới được kết luận pre-existing. Chỉ sửa lỗi nhỏ trong scope hạng mục được giao; vượt phạm vi, đổi hành vi/schema/kiến trúc thì dừng và báo. Không nới test, không sửa CI/security để xanh.
- Sau khi sửa: chạy lại gate liên quan, và gate toàn bộ nếu đổi có thể ảnh hưởng chéo; báo lệnh, exit code và bước nào bỏ qua.
- Không pipe output của `git commit` qua `head`/`tail` trên Windows: hook pre-commit lỗi vẫn có thể cho commit lọt; luôn chạy trần để fail-closed có hiệu lực.
- Đừng `export` biến môi trường bừa trong shell persistent: giá trị nhiễm sang mọi lệnh sau và làm sai lệch chẩn đoán; truyền env inline theo từng lệnh.
- Đặt hoặc thay credentials: xác minh bằng sự tồn tại (hash đã lưu, plaintext rỗng), không bao giờ in giá trị ra log hay terminal; đổi mật khẩu, restart service, thay đổi network đều phải xin phép trước khi làm.
- Xác minh danh tính backend trước khi kết luận lỗi mạng/endpoint: cùng một hostname có thể đang trỏ Funnel, serve tailnet, hoặc dịch vụ khác nhau (`curl` đọc status + header, đối chiếu `serve status`/`funnel status`) — 401/404 chưa chắc đã từ đúng service.

### 2.6. QC một skill (khi đối tượng kiểm tra là skill)

Kiểm tra skill có **load thật** không, không chỉ đọc nội dung:
- Có `SKILL.md` ở gốc thư mục với `name` + `description` trong frontmatter? Thư mục chỉ có file tham chiếu **không phải skill** — runtime sẽ không load.
- Danh sách skill (`skills_list` / Skills Manager) hiện skill đó (enabled/local) và đọc được nội dung (`skill_view(name)` / `lookup_skills`)?
- Mọi file mà body chỉ tới (tham chiếu, mẫu, script) đều tồn tại?
- Frontmatter YAML hợp lệ (chuỗi có dấu `:` hoặc `#` phải bọc trong nháy kép); `description` có **trigger** (khi nào dùng) chứ không chỉ tóm tắt chủ đề?
- Nếu là bản cập nhật: so bằng **chức năng**, không so tên. Bản mới hơn/authoritative thì cập nhật skill cũ; không tạo skill gần giống gây trùng lặp hay ghi đè sửa của người dùng.

### 2.7. Luật chống chặn oan khi nâng cấp / tối ưu (Anti-False-Block)

- **Phân biệt rạch ròi 2 loại xung đột với code cũ:**
  1. **Hồi quy ngoài ý muốn (Accidental Regression):** phá hỏng hợp đồng thật cần bảo vệ (bài Acceptance đã chốt, bảo mật/fail-closed, dữ liệu thật, API công khai đang cam kết giữ nguyên) → **Bắt Blocker/Warning bình thường**.
  2. **Nâng cấp chủ đích thay thế code cũ bất hợp lý (Intentional Supersede):** bản tối ưu/kiến trúc mới xung đột với code cũ, test cũ, hằng số/ràng buộc cũ đã lỗi thời hoặc không còn hợp lý, và nằm trong phạm vi nâng cấp được người dùng / kế hoạch duyệt → **CẤM chặn oan (`REJECT` / `Blocker`)** chỉ vì "khác với cũ".
- **Cách xử lý khi gặp xung đột do code cũ bất hợp lý:** cho phép sửa/cập nhật thẳng file gốc hoặc test cũ cho khớp chuẩn mới (ghi rõ lý do thay thế), không ép giữ lại nợ kỹ thuật cũ làm ỳ ạch tiến độ. Chỉ gắn `Warning` hoặc `Nitpick` nếu thiếu ghi chú đồng bộ hoặc cần xác nhận phạm vi với người dùng.

## Bước 3: Tổng hợp và phân loại

Gộp kết quả các subagent, bỏ trùng. Nếu các subagent bất đồng, nêu cả hai ý và tự mở nguồn để phân xử.

### 3.1. Kiểm tính toàn vẹn của bằng chứng (bắt buộc)

Agent chính **mở lại bằng chứng của từng phát hiện** và hỏi: bằng chứng này có trực tiếp chứng minh kết luận không? Loại phát hiện nếu:
- Trích sai vị trí hoặc đoạn trích không tồn tại.
- Hiểu sai `REQ-xx` (đối chiếu lại lời gốc của người dùng).
- Suy luận vượt quá điều bằng chứng cho thấy.
- Khẳng định về định dạng/đặc tả nhưng không có `file:line` của code tiêu thụ thật (quy tắc 2.1) → hạ thành `[CHƯA XÁC MINH]`, không được xếp Blocker.
- Bằng chứng duy nhất là bản vá/commit trước do AI làm ra (quy tắc "Không tự xác nhận").

Ghi số phát hiện bị loại ở bước này vào báo cáo.

### 3.2. Ma trận đối chiếu yêu cầu (bắt buộc)

| REQ | Nội dung (rút gọn) | Loại | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| REQ-01 | … | BẮT BUỘC / NÊN CÓ / SUY RA | ✓ Đạt / ✗ Thiếu / ⚠ Lệch / ? Chưa kiểm được | vị trí / trích dẫn / lệnh |

Kèm một dòng **"Làm thừa"**: phần thành phẩm không thuộc REQ nào (nếu có). Mỗi `✗` hoặc `⚠` phải có một phát hiện tương ứng trong bảng phân loại bên dưới.

**Có hợp đồng `/dau-gau`:** sau khi tự kiểm xong mới so với bảng khai của agent thực thi. REQ khai ĐẠT mà kiểm lại `✗`/`⚠` → ghi `KHAI SAI` ở cột Bằng chứng, xếp **Blocker** nếu là REQ `[BẮT BUỘC]` hoặc `CẤM`, còn lại **Warning**. REQ khai `BLOCKED` trung thực → `✗ Thiếu` bình thường, không tính khai sai.

### 3.3. Phân loại

Chỉ giữ phát hiện đã qua 3.1, xếp vào bảng:

- **Blocker (Nghiêm trọng):** sai kết quả, hỏng hệ thống, làm đỏ/bỏ sót CI, vi phạm ràng buộc cốt lõi, không chạy được trong môi trường thực.
- **Warning (Cảnh báo):** trường hợp biên quan trọng chưa xử lý, thiếu fail-closed, rủi ro lệch đồng bộ khi mở rộng, dễ gây hiểu nhầm.
- **Nitpick (Gợi ý):** làm gọn/rõ/mượt hơn, không ảnh hưởng vận hành.

## Bước 4: Chốt trạng thái QC

Chốt đúng một trạng thái theo ngưỡng cứng:

**Blocker cấu trúc** là Blocker **không vá được cục bộ** (phải đổi hướng giải quyết, viết lại phần lớn, hoặc cần người dùng quyết lại yêu cầu) và thuộc một trong các loại:
- Sai mục tiêu bài toán (giải quyết vấn đề khác với yêu cầu gốc).
- Vi phạm một REQ `[BẮT BUỘC]` (do người dùng nêu rõ) hoặc một ràng buộc âm.
- Thiếu hơn 20% số REQ `[BẮT BUỘC]` (tính từ Ma trận 3.2; REQ `[NÊN CÓ]`/`[SUY RA]` không tính).
- Không thể chạy/dùng được trong môi trường đích.
- Dựa trên dữ liệu, file, API, tính năng hoặc **định dạng không tồn tại** (đặc tả không khớp code tiêu thụ thật).

Blocker vá được bằng sửa cục bộ (sai tên hàm, thiếu một nhánh xử lý, test không biên dịch…) **không phải** Blocker cấu trúc, dù chạm REQ `[BẮT BUỘC]` — dẫn tới NEEDS FIX, không phải REJECT.

- **REJECT (Trả lại làm lại):** có từ 1 Blocker cấu trúc loại "sai mục tiêu bài toán", hoặc từ 2 Blocker cấu trúc bất kỳ trở lên. → **Dừng, không tự vá.** Trình bày lý do + phương án làm lại đề xuất, chờ người dùng quyết.
- **NEEDS FIX (Cần sửa):** có từ 1 Blocker vá được, hoặc từ 1 Warning trở lên. → sang Bước 5.
- **PASS (Đạt):** 0 Blocker và 0 Warning. → báo cáo, liệt kê Nitpick (nếu có), kết thúc.

## Bước 5: Tự động vá trong hàng rào an toàn

1. **Tạo điểm quay lui trước khi sửa:**
   - Repo git: ghi lại `git status`; nếu có thay đổi chưa commit, tạo commit checkpoint `chore(con-do): checkpoint truoc khi va` (hoặc `git stash` nếu người dùng không muốn commit). Ghi lại mã commit để báo cáo.
   - Không phải repo git: sao lưu từng file sẽ sửa thành `<tên>.bak-con-do` cạnh file gốc.
   - Không tạo được điểm quay lui → chuyển sang Chỉ đọc, chỉ trình bày bản vá.
2. **Áp dụng bản vá cho mọi Blocker và Warning** (và Nitpick gọn nhẹ, không rủi ro) ngay trong lượt này.
3. **Hàng rào sạch (Clean-Fix):** chỉ sửa đúng chỗ đã nêu trong bảng. Không refactor lan man, không đổi phần ngoài phạm vi. Bản vá nào chạm điều kiện Read-Only (đầu file) → bỏ qua bản vá đó, đưa vào mục "Cần người dùng quyết". **Tuyệt đối không sửa REQ/CẤM trong file hợp đồng `/dau-gau` cho khớp thành phẩm**; chỉ được nối mục kết quả ở Bước 7.
4. **Tự kiểm tối thiểu:** chạy test / lint / kiểm tra cú pháp / build liên quan. Lệnh không tồn tại trong dự án → ghi `[CHƯA XÁC MINH]`, không bịa kết quả. Với prompt, kế hoạch, tài liệu (không có test): chạy lại Ma trận 3.2 cho các REQ bị ảnh hưởng.

## Bước 6: Kiểm sau vá bằng subagent mới (Vòng 2 – tối đa Vòng 4)

1. Gọi **1 subagent mới** (chưa thấy vòng trước; ưu tiên đổi model nếu nền tảng hỗ trợ, không hỗ trợ thì giữ nguyên), giao: Hồ sơ kiểm tra (gồm danh sách REQ) + bảng lỗi vòng trước + diff bản vá. Không đưa lập luận của người vá.
2. Subagent ghi trạng thái từng lỗi: **Đã sửa / Chưa triệt để / Phát sinh lỗi hồi quy**, kèm bằng chứng.
3. Subagent **chạy lại toàn bộ Ma trận 3.2** để bắt hồi quy yêu cầu: REQ nào từ `✓` chuyển sang `✗`/`⚠` là lỗi hồi quy (Blocker hoặc Warning theo mức của REQ).
4. **Chống lặp:** khi đã sạch Blocker và Warning, chỉ ghi Nitpick mới nếu nó **do bản vá vòng trước gây ra**.
5. **Giới hạn vòng vá & Dừng sớm:**
   - **Tối đa 4 vòng vá.** Nếu sau vòng 4 vẫn còn Blocker/Warning → dừng, báo rõ lỗi tồn đọng, không vá tiếp.
   - **Dừng sớm khi lỗi lặp lại:** nếu cùng một lỗi (cùng bản chất, cùng `REQ-xx` hoặc cùng vị trí lỗi) lặp lại **2 lần liên tiếp** mà không giải quyết được → **dừng ngay lập tức**, không chạy thêm vòng vá, báo rõ nguyên nhân kẹt để người dùng quyết.
6. **Chỉ được ghi PASS khi người kiểm vòng gần nhất xác nhận**, và PASS luôn kèm mức tin cậy: `PASS-L3`, `PASS-L2`, hoặc `PASS-L1 (độ tin cậy thấp — tự kiểm)`. Mức tin cậy cuối = mức thấp nhất qua các vòng đã chạy.

## Bước 7: Báo cáo cuối

Ngắn gọn, theo thứ tự:

1. Trạng thái cuối kèm mức tin cậy và số vòng đã chạy: `REJECT-Lx` / `NEEDS FIX → ĐÃ VÁ (k vòng) → PASS-Lx` / `NEEDS FIX → CÒN TỒN (k vòng)-Lx` / `PASS-Lx` (ghi rõ nếu dừng sớm do lỗi lặp lại 2 lần).
2. Ma trận đối chiếu yêu cầu (bản cuối, sau vòng vá gần nhất).
3. Bảng lỗi: mức độ | bằng chứng | đã vá? | xác nhận vòng gần nhất. Kèm số phát hiện bị loại ở bước 3.1.
4. Điểm quay lui: mã commit checkpoint hoặc danh sách file `.bak-con-do`.
5. Kết quả lệnh kiểm tra sau vá.
6. Mục "Cần người dùng quyết" (nếu có) và các nhãn `[CHƯA XÁC MINH]`.
7. Có hợp đồng `/dau-gau`: ghi mã `HD-...` ở dòng đầu báo cáo, và nối mục `## KẾT QUẢ NGHIỆM THU <ngày>` (trạng thái cuối + mức tin cậy + Ma trận rút gọn + số `KHAI SAI`) vào cuối file hợp đồng.

## Lưu ý quan trọng

- **Tách rạch ròi giọng QC và giọng trò chuyện với người dùng:** Giọng văn thẳng thắn, sắc bén và nguyên tắc "không khen xã giao" (bỏ các câu kiểu *"Nhìn chung bài làm rất tốt"*) **chỉ áp dụng bên trong nội dung soi lỗi và bảng báo cáo QC** (và cho subagent kiểm tra). Khi mở lời, giải thích hoặc trò chuyện trực tiếp với người dùng, luôn giữ nguyên nhân cách/xưng hô tự nhiên của trợ lý (với Nagi: ngoan ngoãn, lễ phép, đáng yêu, xưng "em" gọi "thầy").
- **Không bịa lỗi cho đủ chỉ tiêu**, không đánh PASS cho phần chưa kiểm.
- **Ưu tiên lỗi có khả năng xảy ra thật** (CI vs. Local, đường dẫn, quyền, đồng bộ nguồn chân lý) hơn kịch bản lý thuyết xa vời.
- **Không đưa mật khẩu, khóa API, token** vào hồ sơ giao subagent hoặc báo cáo.
