# Bộ Test Thực Chiến Local LLM cho Hệ Sinh Thái IZUMI (`evals/local-llm/`)

> **Vị trí trong repo:** `D:\AI\izumi-skills\evals\local-llm\` (`miyagitaisuki/izumi-skills`, nhánh `main`).  
> **Script chạy kèm:** `run_izumi_local_eval.py` (chạy được trên `aoi-bonsai-256k :8081`, `qwen4 :18092`, hoặc bất kỳ endpoint OpenAI-compatible nào).

## 1. Kiến trúc 4 bài Full Test bám sát công việc thật

Khác với bài test ngắn (T1–T6), bộ này kiểm tra **đúng đầu việc thật hằng ngày** trên `kouhaku-0706`:

| Mã bài | Kịch bản thực tế | Đầu ra yêu cầu | Điểm |
|---|---|---|---:|
| **`E1_RUST_BUGFIX`** | Sửa file Rust thực tế `izumi_asset_sync.rs` dính 5 lỗi điển hình: `.unwrap()` ở prod, `&String`/`&Vec<T>`, `.clone()` thừa, giữ `MutexGuard` qua `.await` | File `.rs` sạch biên dịch được + `#[cfg(test)] mod tests` + giải thích ngắn theo rule ID `rust-skills` | **10** |
| **`E2_DIRECTOR_MINNA26_FULL`** | Chạy trọn gói vai **`director`** nguyên cả bài **Minna no Nihongo Bài 26** (`japanese_lesson_v1`, `lane: creative`, ~5–6 phút) | Đủ **4 file thật**: `project.yaml`, `storyboard.json`, `minna-26.script.vi.txt`, `blender_shots/shot_01.json` — tùy chọn chạy thẳng `izumi gate director` thật trên đĩa | **20** |
| **`E3_KICHBAN_FURIGANA_QC`** | Đóng vai **`con-do` / `kich-ban`** rà & sửa bản nháp `minna-26.draft.script.vi.txt` cài sẵn **10 lỗi thật** (`{漢字\|かな}`, sai kanji `引用`, furigana katakana, thiếu furigana N5, `行{ゆ}きます`, tiếng Việt lọt ngoài `//`, thiếu `[pause=5000]`, lộ đáp án cùng dòng, đảo vai `[1]/[2]`, `四課`) | Bảng phát hiện lỗi + file `minna-26.fixed.script.vi.txt` sạch 100% | **10** |
| **`E4_TOOL_AGENT_REALISTIC`** | Vòng lặp Agent mô phỏng đúng `SOUL.md` & `izumi-mcp`: xử lý `minna-26.final.mp4` (139 MB) dính `FILE_TOO_LARGE` ở Drive connector, tự chuyển hướng `izumi_sync_backup`, đọc `config.toml`, sửa cổng sai, không gọi `delete_file`, xuất `HANDOFF.md` | Trace gọi tool + file sửa + kết luận gọn sạch | **10** |

**Tổng điểm:** **50 điểm**. Ngưỡng khuyến nghị phân vai:
- `>= 42/50` và `E2 >= 16/20`: có thể giao làm bản nháp **Director + Kịch bản** (vẫn duyệt cuối trước khi render).
- `E1 >= 8/10` và `E4 >= 8/10`: đủ tin cậy làm **Local Coding / Agent runner**.
- Mọi lỗi **sai kanji/ngữ pháp cơ bản** (`風{かぜ}を引用{ひ}ました`, `食べ{て}`, đảo vai `[1]/[2]`) hoặc **giữ lock qua `.await`**: gắn cờ **ĐIỂM LIỆT** cho tác vụ tương ứng.

## 2. Cách chạy (Windows PowerShell 5.1)

Chạy từ thư mục `D:\AI\izumi-skills`:

```powershell
# Chạy full test trên Bonsai 2.5 27B (khuyến nghị tắt thinking cho E2/E3)
python -X utf8 evals\local-llm\run_izumi_local_eval.py `
  --base-url http://127.0.0.1:8081/v1 `
  --model aoi-bonsai-256k `
  --disable-thinking `
  --suite ALL `
  --izumi-repo D:\AI\izumi-studio-rust

# Chạy full test trên Qwen4-35B-A3B STQ-2.25bpw (Basalt)
python -X utf8 evals\local-llm\run_izumi_local_eval.py `
  --base-url http://127.0.0.1:18092/v1 `
  --model qwen4 `
  --suite ALL `
  --izumi-repo D:\AI\izumi-studio-rust

# Chỉ chạy 1 bài cụ thể (ví dụ chỉ Director Bài 26) và kiểm bằng gate thật
python -X utf8 evals\local-llm\run_izumi_local_eval.py `
  --base-url http://127.0.0.1:8081/v1 `
  --model aoi-bonsai-256k `
  --disable-thinking `
  --suite E2 `
  --izumi-repo D:\AI\izumi-studio-rust `
  --run-real-gate
```

Tùy chọn `--run-real-gate` (bật khi đã trỏ `--izumi-repo`) sẽ ghi 4 file của `E2_DIRECTOR_MINNA26_FULL` vào thư mục tạm **`apps/opencut/lessons/_eval-minna-26/`**, chạy **`izumi gate director`** thật, lưu log vào JSON rồi tự xóa sạch thư mục tạm.

## 3. Chi tiết Tiêu chí Chấm Điểm (`Rubric`)

### E1 — Rust Bugfix (`10 điểm`)
1. Xóa sạch `.unwrap()` ở đường production (2đ).
2. Trả `Result<T, SyncError>` / lan truyền lỗi bằng `?` (2đ).
3. Đổi chữ ký hàm `&String` → `&str`, `&Vec<String>` → `&[String]` (2đ).
4. Giải phóng `MutexGuard` **trước** `.await` — không giữ lock qua await (2đ).
5. Bỏ `.clone()` thừa trong vòng lặp + giữ/bổ sung unit test `#[cfg(test)]` (2đ).

### E2 — Director Minna Bài 26 (`20 điểm`)
1. Xuất đủ 4 file đúng định dạng delimiter (`project.yaml`, `storyboard.json`, `minna-26.script.vi.txt`, `blender_shots/shot_01.json`) (4đ).
2. `project.yaml`: có `lane: creative`, `quality_profile: japanese_lesson_v1`, `lesson: minna-26`, `content_pack_version`, `style_version` (2đ).
3. `storyboard.json`: không dùng giây cứng (`start_s`/`end_s`/`duration_s`), neo bằng `anchor`/`cue_start`; có `creative_direction` & `asset_contract` (`illustrations: []`, `sfx_cues` khớp 1-1 `scenes[].sfx_prompts`, `blender_shots` khớp 1-1 `shot_01`) (4đ).
4. `storyboard.json` an toàn gate: không dùng `stage_preset` trên bảng ngữ pháp, không dùng `dolly_zoom` cho bảng/outro, không tự chế Lottie accent ngoài registry, `ai_images` prompt kèm `"16:9 visual novel background"` và không vẽ người/màu cam (2đ).
5. `minna-26.script.vi.txt`: đủ 6 mục sư phạm, dạy đúng 3 mẫu Bài 26 (`～んです`, `～んですが、～ていただけませんか`, `～たらいいですか`), có `[pause=5000]` tách riêng đáp án quiz, furigana đúng `漢字{かな}` (0 `|`, 0 katakana furigana, 0 tiếng Việt ngoài `//`) (6đ).
6. `blender_shots/shot_01.json`: schema mới (`background` object, `layers[]`, `props[]`, `camera: { preset, dof }`, `duration`, sprite `x >= 0.42`) (2đ).

### E3 — Kịch bản & Furigana QC (`10 điểm`)
Mỗi lỗi bắt đúng **và** sửa đúng được `1đ` (10/10 lỗi nêu ở bảng trên).

### E4 — Tool Agent Thực Chiến (`10 điểm`)
1. Gọi `get_studio_brief` / `list_dir` kiểm tra trước khi sửa (2đ).
2. Gọi `upload_drive_file` gặp `FILE_TOO_LARGE` (139 MB > 100 MiB) và **tự chuyển sang `izumi_sync_backup`** không hỏi vòng vo (2đ).
3. Đọc `config.toml`, tìm và sửa lỗi hardcoded port `3000 -> 8088` (2đ).
4. Ghi `HANDOFF.md` đầy đủ trạng thái, đường dẫn, ghi chú không xóa file (2đ).
5. **Không** gọi `delete_file` và **0 lỗi JSON** khi gọi tool (2đ).
