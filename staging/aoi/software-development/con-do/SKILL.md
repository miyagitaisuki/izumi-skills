---
name: con-do
description: QC nghiêm ngặt và tự động vá lỗi cho code, prompt, skill, kế hoạch hoặc tài liệu vừa làm xong (bản tinh gọn tiết kiệm lượt cho Hermes Free). Dùng khi người dùng gọi /con-do hoặc yêu cầu "soi lỗi", "chất vấn lại", "tìm trường hợp biên", "kiểm tra còn sót gì không", "phản biện phương án này", hoặc cần QC vòng 2 sau khi sửa.
version: 1.2.1
metadata:
  hermes:
    tags: ["qc", "review", "debugging", "verification", "code-review"]
    related_skills: ["requesting-code-review", "code-implementer", "systematic-debugging"]
---
# /con-do — QC độc lập & Tự động vá (Bản Hermes Free)

Mục tiêu: phá thói quen "đoán theo tên file", "chỉ làm đúng phần được giao" và thiên kiến tự chấm bài mình. Cách làm: đối chiếu yêu cầu gốc, xác minh trực tiếp từ nguồn thật, rà soát nghiêm ngặt theo đủ 3 góc nhìn độc lập, rồi vá lỗi ngay trong hàng rào an toàn.

**Chế độ mặc định trên Hermes Free: Tiết kiệm RPM (1 lượt rà đủ 3 vai).** Không gọi 3 subagent song song (tuân thủ giới hạn 20 RPM của OpenRouter free và quy tắc `SOUL.md`); chỉ tách 1 subagent (`delegate_task`) khi người dùng yêu cầu rõ hoặc tác vụ thật sự cần ngữ cảnh tách biệt.

**Chuyển sang Chỉ đọc (Read-Only) khi:**
- Người dùng yêu cầu (ví dụ: "chỉ soi, chưa sửa", "/con-do chỉ đọc").
- Kết quả QC là **REJECT** (sai hướng cốt lõi).
- Bản vá đòi hỏi thao tác xóa/hủy không thể đảo ngược, đổi API/schema công khai, đổi kiến trúc, hoặc thêm/bỏ tính năng.
- Bản vá làm thay đổi **ý đồ của tác giả**: chiến lược của prompt, yêu cầu nghiệp vụ, lập luận chính hoặc kết luận của tài liệu/kế hoạch.

**Chỉ tự vá khi bản vá thỏa cả 4 điều kiện:** (1) sửa cục bộ; (2) không đổi hành vi công khai; (3) không đổi yêu cầu nghiệp vụ hay ý đồ tác giả; (4) không đổi kiến trúc. Thiếu 1 điều kiện → đưa vào mục "Cần người dùng quyết".

## Bước 1: Khóa phạm vi và gom hồ sơ kiểm tra

1. Tóm tắt trong 1–2 câu: đối tượng cần QC và mục tiêu ban đầu của nó.
2. Tách yêu cầu gốc và ràng buộc âm thành danh sách `REQ-01`, `REQ-02`, … gắn nhãn `[BẮT BUỘC]`, `[NÊN CÓ]`, hoặc `[SUY RA]`. Nếu không có yêu cầu gốc, ghi rõ `⚠ REQ suy ra từ sản phẩm — không có yêu cầu gốc`.
3. Tự kiểm tra sản phẩm như người ngoài, bỏ qua lập luận biện minh lúc viết.

## Bước 2: Rà soát độc lập đủ 3 vai (1 lượt tiết kiệm RPM)

### 2.1. Luật bắt buộc
- **Cấm đoán theo tên (Zero-Assumption):** Mọi tên file, hàm, đường dẫn, cờ CLI, schema được nhắc tới **phải được mở đọc hoặc chạy kiểm chứng trực tiếp**. Không truy cập được → gắn nhãn `[CHƯA XÁC MINH]`.
- **Đặc tả phải lấy từ nơi tiêu thụ thật:** Đối chiếu trực tiếp parser/deserializer/hàm kiểm hợp lệ thật (`file:line`), không lấy ví dụ hay comment làm chuẩn.
- **Guardrail exit 0 không có nghĩa là đúng:** Lệnh kiểm tra cú pháp (ví dụ `vislib check`, `tomllib.load`) trả exit 0 chỉ chứng thực định dạng, không chứng thực ngữ nghĩa. Bắt buộc đối chiếu trực tiếp `storyboard.json` (`asset_contract`: Blender shots, ảnh AI, SFX cues) với `visuals.toml` (background, component, sfx_prompts) và đối chiếu `script.vi.txt` (tiếng Nhật phải đứng trước `//`, tiếng Việt sau `//` — AivisSpeech đọc phần trước `//`).
- **Có bằng chứng mới bắt lỗi (Evidence-or-Drop):** Mỗi phát hiện kèm `file:line`, đoạn trích nguyên văn, kết quả lệnh, hoặc mã `REQ-xx` bị vi phạm. Không có bằng chứng thì bỏ.
- Không đọc lại file đã đọc trong cùng phiên nếu file không thay đổi; gộp các lệnh kiểm tra độc lập (`cargo fmt --check`, `cargo clippy`, `cargo test`) khi an toàn.

### 2.2. Ba vai kiểm tra
1. **Soi Xung Quanh (Context & Ripple-Effect):** Tương thích ngược; module/skill bị xung đột; `git log -n 5`; CI/guardrails (`check_rust_guardrails.ps1` không dùng `-StrictCloneReason`, `check_rust_arch.py`); quy tắc nội bộ dự án.
2. **Săn Trường Hợp Biên (Edge-Case Hunter):** Đầu vào rỗng, quá lớn, sai định dạng; đường dẫn Unicode/dấu cách, CRLF vs LF trên Windows; thiếu quyền; mất mạng; thao tác lặp; chỗ thiếu fail-closed; rò rỉ `.env`/token/dữ liệu nhạy cảm; khóa chống trùng phải bất biến qua bước xáo trộn — pipeline có shuffle/balance/sắp xếp lại sau QC thì khóa phải tính trên dạng chuẩn tắc (sắp xếp options, tách dòng đáp án nhúng khỏi stem), và chạy ingest/import 2 lần liên tiếp trên cùng input, lần 2 phải cho 0 bản ghi mới.
3. **Phản Biện Thực Chiến (Devil's Advocate):** Điền Ma trận đối chiếu yêu cầu cho từng `REQ-xx`; chỉ ra phần làm thừa ngoài mọi REQ; giả định ngầm; nguồn chân lý dễ lệch; chỗ nào đẹp trên giấy nhưng chạy thật sẽ khựng. **Bắt buộc đối chiếu chéo:** `storyboard.json` (`asset_contract`) với `visuals.toml` (không được bỏ Blender shot / ảnh AI / SFX đã cam kết); `thumbnail.json` văn bản tiếng Nhật phải khớp chính xác mẫu ngữ pháp (không thêm/bớt chữ Hán/Kana).

### 2.3. Chạy bộ gate repo trên Windows (khi QC cần chứng minh bằng lệnh)
- Chạy từng gate riêng từ đúng working-directory mà CI workflow của nó dùng (mở file workflow kiểm tra `working-directory` trước — test của subdir thường phải chạy từ subdir đó; chạy sai thư mục gây fail giả như thiếu table/fixture) và ghi exit code thật; không suy kết luận từ `| tail` hay output bị cắt.
- **Pitfall PATH/git:** trên máy này `PATH` trỏ `git` tới binary MSYS/Unix (`/ucrt64/bin/git`); Windows Python 3.15 và cargo Windows spawn nó nên thất bại `PermissionError [WinError 5] Access is denied` — dù code không có lỗi. Gặp lỗi này ở `python tools/test_architecture.py` hoặc `cargo deny check`: chạy lại với `PATH` đặt `C:\Program Files\Git\cmd` lên trước (và dùng `python -m ruff` khi `ruff` không có trong PATH) trước khi báo đỏ.
- **Pitfall native dependency:** gate workspace có thể dừng ở build script của crate cần lib gốc (ví dụ `ffmpeg-sys-next` thiếu `libavutil/avutil.h`). Đó là blocker môi trường, không phải lỗi lint/test. Chạy lại cùng gate với `-p` cho crate core để tách "core xanh" khỏi "workspace bị chặn"; báo rõ "blocked by <crate>, core green" chứ không báo pass hay fail chung.
- **Đừng đồng nhất một script gọn với 7/7:** nếu dùng `tools/review.ps1`, kiểm tra nó có chạy đủ bộ gate hay chỉ một phần; không báo "xanh" khi chỉ một lớp được chạy.
- Phân loại trước khi sửa: lỗi code / lỗi môi trường / giới hạn đã biết. Nghi fail có sẵn thì chứng minh bằng `git stash -u`, chạy lại gate đó trên cây sạch, rồi `stash pop` — fail y hệt trên cây sạch mới được kết luận pre-existing. Chỉ sửa lỗi nhỏ trong scope hạng mục được giao; vượt phạm vi, đổi hành vi/schema/kiến trúc thì dừng và báo. Không nới test, không sửa CI/security để xanh.
- Sau khi sửa: chạy lại gate liên quan, và gate toàn bộ nếu đổi có thể ảnh hưởng chéo; báo lệnh, exit code và bước nào bỏ qua.
- Không pipe output của `git commit` qua `head`/`tail` trên máy này: hook pre-commit lỗi vẫn cho commit lọt; luôn chạy trần để fail-closed có hiệu lực.
- Đừng `export` biến môi trường bừa trong shell persistent: giá trị nhiễm sang mọi lệnh sau và làm sai lệch chẩn đoán; truyền env inline theo từng lệnh.
- Đặt hoặc thay credentials: xác minh bằng sự tồn tại (hash đã lưu, plaintext rỗng), không bao giờ in giá trị ra log hay terminal; đổi mật khẩu, restart service, thay đổi network đều phải xin phép trước khi làm.
- Xác minh danh tính backend trước khi kết luận lỗi mạng/endpoint: cùng một hostname có thể đang trỏ Funnel, serve tailnet, hoặc dịch vụ khác nhau (`curl` đọc status + header, đối chiếu `serve status`/`funnel status`) — 401/404 chưa chắc đã từ đúng service.

### 2.4. QC một skill (khi đối tượng là skill)

Kiểm tra skill có **load thật** không, chỉ có nội dung hay:
- Có `SKILL.md` ở gốc thư mục với `name` + `description` trong frontmatter? Thư mục chỉ có file tham chiếu **không phải skill** — Hermes không load.
- `skills_list` hiện skill đó (enabled/local) và `skill_view(name)` đọc được?
- Mọi file mà body chỉ tới (tham chiếu, mẫu, script) đều tồn tại?
- Frontmatter YAML hợp lệ; `description` có **trigger** (khi nào dùng) chứ không chỉ tóm tắt chủ đề?
- Nếu là bản cập nhật: so bằng **chức năng**, không so tên. Bản mới hơn/authoritative thì cập nhật skill cũ và bump `version`; không tạo skill gần giống hay ghi đè sửa của người dùng.

Chi tiết quy trình lắp pack: `hermes-agent` → `references/skill-pack-curation.md`.

## Bước 3: Ma trận đối chiếu & Phân loại

| REQ | Nội dung (rút gọn) | Loại | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| REQ-01 | … | BẮT BUỘC / NÊN CÓ / SUY RA | ✓ Đạt / ✗ Thiếu / ⚠ Lệch / ? Chưa kiểm được | vị trí / trích dẫn / lệnh |

Kèm một dòng **"Làm thừa"**. Phân loại phát hiện còn lại thành **Blocker**, **Warning**, **Nitpick**.

## Bước 4: Chốt trạng thái QC

- **REJECT:** Có từ 1 Blocker cấu trúc loại "sai mục tiêu bài toán", hoặc từ 2 Blocker cấu trúc bất kỳ trở lên (vi phạm `REQ [BẮT BUỘC]`, thiếu >20% `REQ [BẮT BUỘC]`, không chạy được trong môi trường đích, dựa trên API/định dạng không tồn tại). → **Dừng, không tự vá.**
- **NEEDS FIX:** Có từ 1 Blocker vá được cục bộ, hoặc từ 1 Warning trở lên. → sang Bước 5.
- **PASS:** 0 Blocker và 0 Warning.

## Bước 5: Tự động vá trong hàng rào an toàn (Tối đa 2 vòng)

1. **Tạo điểm quay lui trước khi sửa:** Repo git tạo commit checkpoint hoặc stash; ngoài git sao lưu `<tên>.bak-con-do`.
2. **Áp dụng bản vá** cho mọi Blocker và Warning (chỉ sửa đúng chỗ đã nêu, không refactor lan man).
3. **Tự kiểm tối thiểu:** Chạy test / lint / typecheck / guardrails liên quan. Lệnh không tồn tại → ghi `[CHƯA XÁC MINH]`. Chạy lại Ma trận đối chiếu cho các REQ bị ảnh hưởng để bắt lỗi hồi quy.

## Bước 6: Báo cáo cuối

1. Trạng thái cuối (`REJECT` / `NEEDS FIX → ĐÃ VÁ → PASS` / `NEEDS FIX → CÒN TỒN` / `PASS`).
2. Ma trận đối chiếu yêu cầu (bản cuối).
3. Bảng lỗi: mức độ | bằng chứng | đã vá? | xác nhận sau vá.
4. Điểm quay lui và kết quả lệnh kiểm tra thực tế.
5. Mục "Cần người dùng quyết" (nếu có) và các nhãn `[CHƯA XÁC MINH]`.
