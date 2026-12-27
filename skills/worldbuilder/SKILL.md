---
name: worldbuilder
description: "Quản trị SSOT thế giới nhân vật đa vũ trụ thuần Rust (worlds/<universe_id>/: characters, relationships, locations, continuity, rules.md) cho cả 4 lane (podcast, choukai, lesson, story/IZUMI_BOOK): cấp lát cắt ngữ cảnh get_world_brief (<= 4096 B, ẩn author_truth), kiểm tra liên tục kịch bản W05..W09 bằng MCP check_world_continuity và toàn vẹn SSOT W01..W09 bằng CLI izumi world check, chốt tập hoặc chương giữ nguyên comment bằng izumi world close-episode, và khởi tạo vũ trụ mới. Dùng khi tra canon nhân vật, kiểm lỗi rò rỉ/xưng hô/callback hoặc cập nhật continuity.toml sau khi chốt tập/chương. KHÔNG dùng để soạn storyboard (director), soạn file thoại .script.vi.txt (kich-ban), viết visuals.toml/TSX (coder), dựng video/render GPU (builder) hay sửa mã Rust lõi (code-implementer)."
---
# worldbuilder — Quản trị SSOT Thế giới & Tính liên tục Đa Vũ Trụ

Quản lý nguồn sự thật duy nhất (SSOT) cho hồ sơ nhân vật, ma trận xưng hô theo lane, bối cảnh, mạch truyện `audience_known` vs `author_truth` và hệ thống `callbacks` tại `D:\AI\izumi-studio-rust\worlds\<universe_id>\`, vận hành thuần Rust qua `izumi world` CLI và 2 MCP tool read-only zero-DB (`get_world_brief`, `check_world_continuity`).

## 0. Thông tin quản trị (Governance & Agent Contract)

- **Mục đích:** Duy trì tính nhất quán nhân vật, xưng hô tiếng Nhật theo từng lane và tính liên tục xuyên tập/chương cho toàn bộ hệ sinh thái IZUMI (Podcast, Choukai, Bài giảng Video và chuỗi truyện đọc `IZUMI_BOOK`) mà không nhồi hồ sơ thừa vào prompt.
- **Type:** `Utility & Governance` (tra cứu lát cắt ngữ cảnh → kiểm định liên tục xác định `W01..W09` → chốt tập/chương bằng `izumi world close-episode` → xác minh `izumi world check`).
- **Tái sử dụng (Reusability):** Đa vũ trụ (`worlds/<universe_id>/`, mặc định `worlds/izumi_main/`) và đa kênh qua 4 lane (`podcast`, `choukai`, `lesson`, `story`); hỗ trợ nhiều `cast_groups` tách biệt trong cùng vũ trụ hoặc khởi tạo vũ trụ mới cho series truyện `IZUMI_BOOK` / kênh mới mà không khóa cứng 4 nhân vật hay 1 series.
- **Tác động lên hệ sinh thái IZUMI:**
  - *Tiết kiệm ngữ cảnh:* giữ hồ sơ nạp đầu phiên gọn `<= 4096 B` theo đúng `cast` + `lane` + `location`, tránh nhồi toàn bộ tài liệu series.
  - *Chống lỗi liên tục sớm:* bắt tự động 9 nhóm luật xác định `W01..W09` (toàn vẹn SSOT `W01..W04` + `W08` cấp vũ trụ qua CLI; kiểm kịch bản/truyện `W05..W09` qua MCP Tool #15 và CLI `--script`).
  - *Cập nhật an toàn:* `izumi world close-episode` sửa `continuity.toml` bằng `toml_edit::DocumentMut` giữ nguyên comment và ghi nguyên tử (atomic write), luôn chạy được `--dry-run --json` trước khi ghi.
- **Overlap Audit:** Overlap `< 15%` với `director`, `kich-ban` và `izumi-book` (3 skill đó chỉ **gọi** `get_world_brief` ở đầu phiên và `check_world_continuity` trước khi chốt bản thảo; chỉ `worldbuilder` sở hữu thao tác chỉnh sửa `worlds/<universe_id>/` và chạy `close-episode`). Overlap `0%` với `coder`, `builder`, `rigger`.
- **Agent Contract:**
  - `Input`: Tên vũ trụ (`universe`, mặc định `izumi_main`), `lane` (`podcast`, `choukai`, `lesson`, hoặc `story`), danh sách `cast`, đường dẫn/nội dung kịch bản hoặc chương (nếu kiểm tra), hoặc biên bản tập/chương đã chốt (nếu chạy `close-episode`).
  - `Output`: Lát cắt Markdown `<= 4096 B` (từ `get_world_brief`), báo cáo `W01..W09` thật kèm exit code/JSON, hoặc tóm tắt JSON thay đổi dự kiến (`written: false`, các danh sách ID tiết lộ/đóng/thêm) từ `--dry-run --json` + bản ghi thật (chỉ khi người dùng duyệt) kèm `git diff worlds/<universe_id>/continuity.toml` và `izumi world check` PASS (`0 errors`).
  - `Required Tools`: `izumi-mcp` (`get_world_brief`, `check_world_continuity` qua `izumi hub mcp`), CLI thuần Rust `izumi world` (`brief`, `check`, `status`, `init`, `close-episode`), đọc/ghi file trong `worlds/<universe_id>/`.
  - `Cost`: `$0` phí API ngoài (xác định 100% bằng Rust cục bộ, không gọi LLM/GPU).
  - `Execution Time`: `< 1s` cho mọi lệnh `brief`, `check`, `status`, `init` và `close-episode`.
- **Dependency Risk:** **Rất thấp (2/10)** — crate lá `crates/izumi-world` không phụ thuộc DB, mạng hay GPU; cần binary `izumi.exe` build từ `main >= 83cda3a` (đủ `status`/`init`; nếu báo `unrecognized subcommand` thì dùng `cargo run -p izumi-cli -- world ...` hoặc rebuild & cài lại `izumi.exe`) và thư mục `worlds/<universe_id>/`.
  - *Fallback:* Nếu không kết nối được MCP `izumi hub mcp`, gọi trực tiếp `izumi world brief` / `izumi world check` qua shell (thêm `--root "D:\AI\izumi-studio-rust"` hoặc đặt env `IZUMI_ROOT` khi chạy từ thư mục ngoài repo); nếu ở môi trường Cloud không có local repo, đọc trực tiếp bản TOML mới nhất và ghi nhận các cổng CLI vào `[CHƯA XÁC MINH]`.
- **Nguồn tham khảo (`Sources`):**
  - [zenstory-ai/oh-story-claudecode (MIT)](https://github.com/zenstory-ai/oh-story-claudecode) — tham khảo clean-room 5 nguyên lý kiến trúc: *Filesystem-as-Memory*, *Selective Context Injection*, tách `author_truth` vs `audience_known`, *Live Foreshadowing (callbacks)* và *Deterministic Continuity Gate*. **CẤM** kéo ZenStory Workbench (`AGPL-3.0`), `npx zenstory`, Node runtime hay script validator Python/JS.
  - SSOT nội bộ đối chiếu trực tiếp trên `IZUMI_STUDIO_RUST`: `crates/izumi-world/src/{validate,continuity_check,close,brief,loader}.rs`, `crates/izumi-cli/src/world_cmd.rs`, `crates/izumi-mcp/src/world_tools.rs`, `worlds/izumi_main/*`, `docs/WORLD-BUILDING-ROADMAP.md`.
- **Khi nào dùng:** Khi cần lấy lát cắt canon nhân vật/xưng hô trước khi viết kịch bản/truyện, kiểm tra liên tục `W01..W09` cho SSOT hoặc bản thảo, chốt tập/chương mới vào `continuity.toml` (`close-episode`), sửa lỗi `W01..W04`, hoặc khởi tạo vũ trụ mới `worlds/<universe_id>/`.
- **Khi nào KHÔNG dùng:** Không dùng để soạn trọn gói bài giảng + storyboard + 4 lớp tài sản (`director`), không dùng để soạn file thoại `.script.vi.txt` từ giáo trình (`kich-ban`), không dùng để viết `visuals.toml`/TSX (`coder`), không dùng để render/sinh asset GPU (`builder`), không dùng để build/QC DOCX giáo trình 12 cuốn IMEJI (`izumi-book`), và không dùng để sửa mã nguồn Rust trong `crates/izumi-world` (`code-implementer` + `rust-skills`).
- **Ví dụ Input:** `Tập choukai-n4-01 vừa chốt xong: tiết lộ FACT-005, đóng callback CB-002, thêm callback CB-004 hẹn trả ở choukai-n4-02; chạy dry-run trước để thầy duyệt.`
- **Ví dụ Output:** Tóm tắt JSON thay đổi dự kiến (`written: false`, các danh sách ID được tiết lộ/đóng/thêm) từ `izumi world close-episode --episode choukai-n4-01 --lane choukai --series choukai_boss --reveal-fact FACT-005 --resolve-callback CB-002 --add-callback "CB-004|choukai-n4-02|nagi,hana,fumi|..." --dry-run --json`, sau đó khi thầy duyệt ghi thật thì kiểm `git diff worlds/izumi_main/continuity.toml` và `izumi world check` (`0 errors`).

---

## 1. Cấu trúc SSOT Đa Vũ Trụ (`worlds/<universe_id>/`)

Mọi vũ trụ nằm tại `D:\AI\izumi-studio-rust\worlds\<universe_id>\` (vũ trụ chính hiện hành: `worlds/izumi_main/`). Mọi file TOML đều dùng `#[serde(deny_unknown_fields)]` — khóa lạ hoặc sai chính tả sẽ fail-closed ngay khi load.

| File | Schema bắt buộc | Nội dung & ràng buộc chính |
| :--- | :--- | :--- |
| `characters/<id>.toml` | `izumi.world.character/1` | Hồ sơ nhân vật, `voice_model`, `aivis_speaker_id`, `role_code`, `cast_groups`, `[persona]` (`hard_taboos`), `[knowledge]`, `[visual_binding]` (`forbidden_expressions`), bảng tùy chọn `[lanes.podcast]`, `[lanes.choukai]`, `[lanes.lesson]`, `[lanes.story]` |
| `relationships.toml` | `izumi.world.relationships/1` | Ma trận `[[pair]]` đủ mọi cặp có hướng `from != to` trong từng `cast_group` (`W02`), kèm `lane_overrides` (vd podcast: `いずみさん` / `ふみ先輩`; lesson: `いずみ先生`) |
| `locations.toml` | `izumi.world.locations/1` | Danh sách `[[location]]` kèm `lanes` và `stage_preset`: bắt buộc khớp preset thật của `izumi-schema` cho mọi lane video (`podcast`, `lesson`, `choukai`); được phép bỏ trống (`None`) nếu chỉ dùng cho lane `story` (`W03`) |
| `continuity.toml` | `izumi.world.continuity/1` | `[current_position]`, danh sách `[[series]]` (`media = "video"` hoặc `"story"`, `unit = "episode"` hoặc `"chapter"`), `[[facts]]` tách rõ `visibility = "audience_known"` và `"author_truth"` (kèm `forbidden_leak_keywords`), và `[[callbacks]]` (`open`, `resolved`, `retired`) |
| `rules.md` | Markdown thuần | Luật thế giới ngắn gọn (`<= 60` dòng), chỉ giữ bất biến cốt lõi của vũ trụ |

---

## 2. Bốn thao tác cốt lõi

### Thao tác 0 — Xem nhanh tổng quan vũ trụ (`izumi world status`)

Dùng để soi nhanh số nhân vật, `cast_groups`, tiến độ từng `[[series]]`, tổng số `facts` (**chỉ hiện số lượng `author_truth [hidden]`, tuyệt đối không lộ nội dung bí mật**) và danh sách `open callbacks` (gắn nhãn `[OVERDUE]` khớp 100% logic `W08`):

```powershell
# Xem vũ trụ mặc định (izumi_main)
izumi world status

# Xem toàn bộ vũ trụ dưới worlds/ (dạng text hoặc JSON)
izumi world status --all --json
```

### Thao tác 1 — Lấy lát cắt ngữ cảnh đầu phiên (`get_world_brief` / `izumi world brief`)

Luôn lấy lát cắt theo đúng `cast` + `lane` (+ `location_id` nếu có) thay vì đọc trọn tất cả file TOML. Đầu ra bị giới hạn cứng `<= 4096 B` và **fail-closed tuyệt đối ẩn toàn bộ `author_truth`**.

- **Qua MCP (`izumi hub mcp`, Tool #14 read-only zero-DB):**
  - `get_world_brief(cast: string[], lane: "podcast" | "choukai" | "lesson" | "story", location_id?: string, universe?: string)` (mặc định `universe = "izumi_main"`).
- **Qua CLI thuần Rust (chạy từ `D:\AI\izumi-studio-rust` trên Windows PowerShell 5.1; nếu chạy từ thư mục ngoài repo như `D:\AI\IZUMI_BOOK` hoặc `D:\AI\izumi-podcast-work`, bắt buộc thêm `--root "D:\AI\izumi-studio-rust"` hoặc đặt `IZUMI_ROOT`):**

```powershell
# Podcast Duo (ví dụ Nagi + Hana tại quán cà phê)
izumi world brief --cast nagi,hana --lane podcast --location cafe_morning

# Bài giảng 3 vai (Izumi giảng, Fumi + Hana hội thoại)
izumi world brief --cast izumi,fumi,hana --lane lesson --location studio_main

# Choukai đủ tổ đội 4 người
izumi world brief --cast izumi,hana,nagi,fumi --lane choukai --location studio_main

# Truyện đọc IZUMI_BOOK (location thuần story không cần stage_preset; dùng --root khi đứng ngoài izumi-studio-rust)
izumi world brief --cast nagi,izumi --lane story --location jinbocho_old_bookshop --root "D:\AI\izumi-studio-rust"
```

### Thao tác 2 — Kiểm tra liên tục `W01..W09` (`izumi world check` & MCP `check_world_continuity`)

- **Phạm vi công cụ:**
  - **CLI `izumi world check`:** kiểm toàn vẹn SSOT (`W01..W04` + `W08` cấp vũ trụ); khi truyền thêm `--script`, chạy thêm kiểm tra kịch bản/truyện (`W05..W09`).
  - **MCP Tool #15 `check_world_continuity` (read-only zero-DB):** chuyên kiểm kịch bản/truyện (`W05..W09`, cộng kiểm `W01` cho `cast` không tồn tại; `W07` chỉ chạy trên các lane video, bỏ qua ở `story`). Không thay thế `izumi world check` cho kiểm tra toàn vẹn SSOT `W01..W04`.

| Mã | Mức / Phạm vi | Nội dung kiểm tra xác định (Rust) |
| :--- | :--- | :--- |
| `W01` | `Error` · SSOT / `cast` | Mọi `id` nhân vật/series tham chiếu phải hợp lệ và tồn tại trong `characters/*.toml` / `[[series]]`. |
| `W02` | `Error` · SSOT | `relationships.toml` đủ mọi cặp có hướng `from != to` trong từng `cast_group`, không trùng cặp. |
| `W03` | `Error` · SSOT | Location có lane video (`podcast`, `lesson`, `choukai`) phải có `stage_preset` hợp lệ cho từng lane; chỉ `story` được phép bỏ trống. |
| `W04` | `Error` · SSOT | `callback` bắt buộc có `planted_ep` khác rỗng, không trùng `id`; `status = "resolved"` phải có `resolved_ep` khác rỗng; `status = "open"` hoặc `"retired"` cấm điền `resolved_ep`. |
| `W05` | `Error` · Kịch bản / Truyện | Rò rỉ `forbidden_leak_keywords` của fact `author_truth` chưa tiết lộ vào thoại/văn xuôi. |
| `W06` | `Error` / `Warning` · Kịch bản / Truyện | Xung đột xưng hô (`call_as_ja`): `Error` khi đụng `lane_overrides` chéo lane (vd gọi `いずみ先生` trong podcast hoặc `いずみさん` trong bài giảng); `Warning` khi lệch kính ngữ mềm. Ở lane `story`, gán speaker yêu cầu `<character_id>: ...` / `<character_id>：...` (chữ thường khớp `characters/<id>.toml`) hoặc `<japanese_name>「...」` / `『...』`. |
| `W07` | `Error` · Video lanes | Dùng biểu cảm cấm (`E06`, số `6`, `angry` ở podcast/choukai, hoặc mọi `[...]` chứa `g` ở cột nét mặt choukai) cho nhân vật khai báo cấm trong `visual_binding`. |
| `W08` | `Warning` · SSOT & Kịch bản | `callback` đang `open` bị quá hạn (so thứ tự cùng tiền tố + số cuối) hoặc đến hạn trả ở `episode_id` đang kiểm (nâng thành fail khi bật `strict = true` ở MCP). |
| `W09` | `Error` / `Warning` · Kịch bản / Truyện | `Error` khi phát hiện 11 token nội bộ phá tường thứ tư (`ComfyUI`, `Remotion`, `MCP`, ...) hoặc từ khóa đặt trong backtick trong `hard_taboos`; `Warning` khi nhắc tên cấp JLPT (`N5`..`N1`, `JLPT`) trong thoại podcast. |

- **Qua MCP (`izumi hub mcp`, Tool #15 read-only zero-DB):**
  - `check_world_continuity(lane, script_text | script_path, episode_id?, cast?, universe?, strict?)` — chỉ truyền **1 trong 2** (`script_text` hoặc `script_path`, `<= 4 MiB`; `strict = true` nâng cả `Warning` thành fail).
  - **Giới hạn path jail bắt buộc:** `script_path` chỉ chấp nhận file nằm bên trong `D:\AI\izumi-studio-rust`. Với file nằm ngoài repo (`D:\AI\IZUMI_BOOK`, `D:\AI\izumi-podcast-work\`), **BẮT BUỘC truyền nội dung qua `script_text`** (hoặc dùng CLI `izumi world check --root "D:\AI\izumi-studio-rust" --script ...`).
- **Qua CLI thuần Rust (Windows PowerShell 5.1):**

```powershell
# Kiểm toàn vẹn SSOT (W01..W04 + W08 cấp vũ trụ)
izumi world check --universe izumi_main
if ($LASTEXITCODE -ne 0) { throw "world check failed" }

# Kiểm kèm kịch bản trong repo (W05..W09)
izumi world check --script "apps/opencut/lessons/<ten>/<ten>.script.vi.txt" --lane lesson --episode-id "<ten>"

# Kiểm kịch bản / chương nằm ngoài repo (bắt buộc --root hoặc env IZUMI_ROOT)
izumi world check --root "D:\AI\izumi-studio-rust" --script "D:\AI\izumi-podcast-work\<tap>\kich-ban.txt" --lane podcast --episode-id "ep06" --cast nagi,hana
izumi world check --root "D:\AI\izumi-studio-rust" --script "<duong_dan_chuong>\ch01.md" --lane story --episode-id "ch01" --cast nagi,izumi
```

- **Các cổng pipeline đã tự động nối sẵn `W05..W09` (không cần gọi lặp thủ công khi đã chạy cổng chính):**
  - Bài giảng: `izumi gate director`, `izumi gate all`, `izumi gate approve` và MCP `izumi_gate_check` (`director`/`all`).
  - Podcast: `izumi podcast kiem <episode_dir> [--skip-aivis] [--universe izumi_main] --root "D:\AI\izumi-studio-rust"` (lưu ý: nếu chạy từ ngoài repo và bỏ trống `--root` / `IZUMI_ROOT`, lệnh sẽ in `[WORLD SKIP]` và bỏ qua `W05..W09`).
  - Choukai: `izumi choukai kiem <episode_dir> [--html] [--universe izumi_main] --root "D:\AI\izumi-studio-rust"` (cùng lưu ý `[WORLD SKIP]` khi thiếu `--root` / `IZUMI_ROOT` ở ngoài repo).

### Thao tác 3 — Chốt tập hoặc chương (`izumi world close-episode`)

**Chỉ chạy sau khi tập/chương đã được thầy duyệt hoặc hoàn tất phát hành.** Luôn chạy `--dry-run --json` trước để xem tóm tắt thay đổi dự kiến, trình thầy duyệt rồi mới bỏ `--dry-run` để ghi thật vào `worlds/<universe>/continuity.toml` (thêm `--root "D:\AI\izumi-studio-rust"` nếu đứng ngoài repo).

1. **Bước 1 — Chạy thử (`--dry-run --json`) để xác minh 0 lỗi và xem tóm tắt JSON thay đổi dự kiến (`written: false`, các danh sách ID được tiết lộ/đóng/thêm; không in diff TOML):**

```powershell
izumi world close-episode `
  --episode "choukai-n4-01" `
  --lane choukai `
  --series choukai_boss `
  --story-arc "聴解ボス戦 — Đánh trùm Choukai N4" `
  --summary "Hoàn thành tập 1 N4 (4 trùm lâu đài món ăn) với chỉ huy luân phiên." `
  --reveal-fact "FACT-005" `
  --resolve-callback "CB-002" `
  --add-fact "FACT-006|audience_known|izumi,hana,nagi,fumi|Đội hạ trọn 4 trùm N4 tại lâu đài món ăn" `
  --add-callback "CB-004|choukai-n4-02|nagi,hana,fumi|Nhắc lại chiêu nghe tới chữ cuối khi sang tập N4-02" `
  --universe izumi_main `
  --dry-run --json
if ($LASTEXITCODE -ne 0) { throw "close-episode dry-run failed" }
```

- Quy ước định dạng cờ lặp được:
  - `--reveal-fact <FACT_ID>`: chuyển fact từ `author_truth` sang `audience_known` và ghi `introduced_ep` (bị chặn nếu đã tiết lộ trước đó).
  - `--resolve-callback <CB_ID>`: chuyển callback từ `open` sang `resolved` và ghi `resolved_ep` (bị chặn nếu không còn `open`).
  - `--retire-callback <CB_ID>`: đóng callback thành `retired` khi chủ động bỏ không trả.
  - `--add-fact "ID|visibility|char1,char2|statement[|kw1,kw2]"`: `visibility` là `audience_known` hoặc `author_truth`; mục `kw1,kw2` tùy chọn là `forbidden_leak_keywords` (**không dùng ký tự `|` bên trong `statement`** vì parser tách trường bằng `split('|')`).
  - `--add-callback "ID|target_ep|char1,char2|note"`: thêm callback mới ở trạng thái `open` với `planted_ep = --episode`.
  - `--series <id>`: có thể bỏ trống khi trong `continuity.toml` chỉ có duy nhất 1 series thuộc `--lane`; nếu có từ 2 series trở lên cùng lane thì bắt buộc truyền `--series`.

2. **Bước 2 — Ghi thật (sau khi thầy xác nhận), soi diff và chạy lại `izumi world check`:**

```powershell
# Chạy lại lệnh trên bỏ --dry-run (ghi nguyên tử + giữ nguyên comment qua toml_edit)
git diff worlds/izumi_main/continuity.toml
izumi world check --universe izumi_main
if ($LASTEXITCODE -ne 0) { throw "post-close world check failed" }
```

---

## 3. Mở rộng vũ trụ mới (`izumi world init`)

Khi mở kênh mới hoặc series truyện đọc độc lập trên `IZUMI_BOOK` (không chung dàn `izumi_core`), dùng lệnh `izumi world init` (fail-closed chống path traversal và cấm ghi đè vũ trụ đã tồn tại, kể cả khi `--dry-run`):

1. **Bước 1 — Chạy thử (`--dry-run`) để xem trước 5 file sẽ sinh:**

```powershell
# Khởi tạo vũ trụ truyện đọc IZUMI_BOOK (template story: không cần stage_preset, unit=chapter)
izumi world init <universe_id> --lane story --title "<Tên series>" --jlpt N4 --lead <lead_char_id> --dry-run

# Hoặc khởi tạo vũ trụ video (template video: tạo lane podcast với stage_preset hợp lệ)
izumi world init <universe_id> --lane video --title "<Tên kênh>" --jlpt N5-N4 --lead <lead_char_id> --dry-run
```

2. **Bước 2 — Chạy thật (bỏ `--dry-run`), thêm nhân vật thứ 2 trở đi + cặp quan hệ `relationships.toml` (`from != to` trong từng `cast_group`), rồi xác minh bắt buộc:**

```powershell
izumi world check --universe <universe_id>
if ($LASTEXITCODE -ne 0) { throw "new universe check failed" }
izumi world status --universe <universe_id>
izumi world brief --cast <id1,id2> --lane story --universe <universe_id>
```

*(Lưu ý: với `--lane video`, template khởi tạo series ở lane `podcast` — làm theo dòng gợi ý `Next:` in ra sau khi `init`.)*

---

## 4. Ranh giới cấm & Kiểm soát an toàn

- **Không sửa lặng lẽ `continuity.toml`:** không bao giờ chạy `izumi world close-episode` ghi thật khi tập/chương chưa được thầy duyệt, và không sửa tay làm mất cấu trúc TOML khi CLI `close-episode` xử lý được.
- **Không đụng 12 cuốn giáo trình hiện hành của `IZUMI_BOOK` (`b01`–`b12`):** các cuốn giáo trình đó giữ nguyên dàn nhân vật Đại học IMEJI (`ミン`, `ゆい`, `ジョン`, `リー`, `田中先生`...); `worldbuilder` chỉ áp dụng cho video studio và các chuỗi truyện đọc nhiều chương đăng ký dưới `worlds/<universe_id>/`.
- **Không lấn sân pipeline khác:** không viết `storyboard.json` (`director`), không soạn `.script.vi.txt` (`kich-ban`), không viết `visuals.toml`/TSX (`coder`), không render hay gọi GPU (`builder`), không sửa mã Rust trong `crates/izumi-world` (`code-implementer` + `rust-skills`).
- **Không phá rào bản quyền & Rust-First:** tuyệt đối không kéo ZenStory Workbench (`AGPL-3.0`), không tạo script `.py`/Node validator mới, không commit/push khi chưa có chỉ thị của thầy.
