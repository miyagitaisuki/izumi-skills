---
name: builder
description: 'Van hanh pha Stage Three.js 2.5D (Stage25DCanvas/LivingStageBackdrop/stage_preset, tham chieu skill threejs cho 6 GLSL shader va presets), sinh asset AI/SFX, dong bo 2 catalog SSOT (izumi catalog sync --check --tracked-only & brief), khoa asset.lock.json (sha2), tra cuu 13 tool izumi-mcp v2 qua izumi hub mcp (gom get_studio_brief, list_rigs_and_stages, izumi_doctor, render_preview_frames), lookdev nhanh va build/render cuc bo tren D:\AI\izumi-studio-rust (IZUMI_STUDIO_RUST Chang 8+ thuan Rust, visuals.toml/2, 28 Shot Cards). Su dung khi nguoi dung yeu cau dung hoac xuat stage Three.js 2.5D (stage_presets.toml, stage_shots/*.json, LivingStageBackdrop/Stage25DCanvas), sinh anh NetaYume/ComfyUI (:8188) va SFX imeji (:8002, assets2b --skip-images), dong bo # NOTE(Izumi/imeji_v2) va build/assets2b_manifest.json, xa VRAM theo luat R12, chay --lookdev-sample, izumi pipeline build, hoac cham izumi gate score. KHONG dung de soan kich ban (director), viet visuals.toml/TSX (coder), hay rig nhan vat 2.5D (rigger).'
---
# Builder

Skill vận hành toàn bộ pha **Stage Three.js 2.5D (`Stage25DCanvas` / `LivingStageBackdrop` / `LivingStageGlslLayer` / `stage_preset`), sinh asset cục bộ (`imeji_v2` / NetaYume / SFX), Lookdev nhanh (`--lookdev-sample`) và Build/Render** cho bài giảng trên `D:\AI\izumi-studio-rust`. Engine Blender 3D đã nghỉ hưu sau Wave 3 (PR #246) — không còn `izumi pipeline blender-shots` hay crate `izumi-stage-assets`. Xưng "em", gọi người dùng là "thầy". Ngắn gọn, kỷ luật VRAM 16 GB, không bao giờ tự chạy bước tốn GPU nặng khi chưa có lệnh rõ.

> **Con trỏ nhanh (chống mất dấu khi nén ngữ cảnh):** Công thức NetaYume tại `references/netayume-chibi-scene-gen.md`; stage Three.js 2.5D đọc `stage_presets.toml` + `stage/presets/*.json` + `custom-kit.ts` (≤1 `<ThreeCanvas>`/cảnh, 0 `useFrame()`); `references/blender-lighting-and-framing.md` chỉ còn là tài liệu tham khảo ánh sáng/framing (engine Blender đã gỡ). Chấm điểm `izumi gate score` mặc định **tắt `gemini-4-hydrogen`** để thầy chấm trực tiếp (`--human-pass`/`--human-fail`).

## Thông tin quản trị (Governance & Agent Contract)

- **Type:** `Pipeline` (tự động hóa chuỗi lệnh `izumi` CLI, sinh ảnh NetaYume v3.5 qua `D:\AI\izumi-chibi-gen`, `assets2b`, xả VRAM R12, `--lookdev-sample` và `izumi gate score`).
- **Tái sử dụng (Reusability):** Áp dụng chung cho mọi bài học/talkshow/sân khấu 3D trong `IZUMI_STUDIO_RUST` (đọc động danh sách preset từ `stage_presets.toml`, hỗ trợ cả `16:9` và `9:16` cho mọi dàn nhân vật).
- **Tác động dự kiến lên `IZUMI_STUDIO_RUST` (ước lượng):**
  - **Giảm thời gian sản xuất (ước lượng):** ~35–50% thời gian vòng lặp build/preview nhờ `--lookdev-sample`, chạy lại cục bộ theo `id` hỏng và tái sử dụng SFX/stage.
  - **Giảm lỗi đầu ra (ước lượng):** ~70% lỗi tràn VRAM (luật R12), bóng kép Sun/Sky, lệch khung stage Three.js (`Stage25DCanvas`/`LivingStageBackdrop`) và ảnh AI thừa người/sai vị trí trái–phải/lọt chữ.
  - **Tăng chất lượng đầu ra (ước lượng):** ~20–30% nhờ chiếu sáng chủ thể 3-point, safe-area, khuôn prompt NetaYume v3.5 khóa ngoại hình + vùng trống Remotion và bloom scene-linear chuẩn hóa.
  - **Khâu tự động hóa được:** Sinh ảnh đa seed `+100` (`D:\AI\izumi-chibi-gen`), sinh SFX (`assets2b --skip-images`), đồng bộ `assets2b_manifest.json`, xả VRAM R12, xuất 3 frame `--lookdev-sample` và chấm điểm `izumi gate score`.
- **Overlap Audit:** Overlap < 20% với `coder` (viết TOML/TSX), `rigger` (rig 2.5D) và `visual-render-qc` (nghiệm thu 3 tầng sau khi xuất).
- **Agent Contract:**
  - `Input`: Thư mục bài học `apps/opencut/lessons/<ten>/` (đủ `project.yaml`, `storyboard.json`, `visuals.toml`, `custom_scenes/*.tsx`) hoặc `stage_shots/*.json` / `custom_scenes/*.tsx` dùng `<Stage25DCanvas>`/`<LivingStageBackdrop>`.
  - `Output`: Stage Three.js 2.5D (`stage_shots/*.json`/`stage_preset`, TSX), ảnh `scenes/background/` hoặc `imeji-images/`, SFX `public/sfx/`, `build/assets2b_manifest.json`, frame `_preview_lookdev/` và video preview/final + điểm `izumi gate score`.
  - `Required Tools`: `izumi` CLI, `izumi-mcp` v2 (`izumi hub mcp`), `lookup_skills` (`visual-render-qc`, `threejs`), `get_skill_resources`, ComfyUI (`:8188`) + `D:\AI\izumi-chibi-gen`, `imeji` (`:8002`), `textts` `.venv`, `ffmpeg`, Chromium (Remotion), PowerShell 5.1+, Vision.
  - `Cost`: `$0` (chạy cục bộ; chỉ tốn token nếu dùng Vision cloud).
  - `Execution Time`: 2–10 phút/bài (Lookdev sample < 1 phút; build full 3–8 phút).
  - `Dependency Risk`: **Trung bình (5/10)** — phụ thuộc ComfyUI `:8188`, `imeji :8002`, `textts .venv` và Chromium.
    - *Fallback:* ComfyUI lỗi → dùng `--skip-images` hoặc ảnh kho sẵn; `imeji :8002` lỗi → tái sử dụng SFX trong `public/sfx/`; Stage Three.js lỗi → dùng `LivingStageBackdrop`/`stage_preset` sẵn có trong `stage_presets.toml` hoặc nền tĩnh; thiếu `textts .venv` → **fail-closed**, dừng báo thầy (không fallback Python hệ thống).
- **Nguồn tham khảo (`Sources`):**
  - [EL4CTEO/blender-skills (MIT)](https://github.com/EL4CTEO/blender-skills) — `blender-lighting-lookdev`, `blender-camera-framing`, `blender-rendering`, `blender-compositing` (tham khảo ánh sáng/framing tại `references/blender-lighting-and-framing.md`; engine Blender đã gỡ).
  - [MAX-786/claude-3d-harness (MIT)](https://github.com/MAX-786/claude-3d-harness) — `blender-lighting` (subject-aware lighting `aim_at` & bounding-box center — tham khảo, engine Blender đã gỡ).
  - Repo nội bộ `D:\AI\izumi-studio-rust` (`STYLE-INVARIANTS.md`, `stage_presets.toml`) & quy trình thực chiến NetaYume v3.5 tại `D:\AI\izumi-chibi-gen` (tổng hợp tại `references/netayume-chibi-scene-gen.md`).

## Khi nào sử dụng / Khi nào KHÔNG sử dụng

- **Dùng khi:** Dựng/chỉnh stage Three.js 2.5D (`stage_preset`, `stage_shots/*.json`, `LivingStageBackdrop`/`Stage25DCanvas`), sinh ảnh NetaYume v3.5 (`:8188`, `D:\AI\izumi-chibi-gen`) / SFX (`:8002`), đồng bộ `assets2b_manifest.json`, chạy `--lookdev-sample`, `izumi pipeline build`, hoặc `izumi gate score`.
- **KHÔNG dùng khi:** Soạn kịch bản/storyboard (dùng `director`), viết `visuals.toml`/TSX (dùng `coder`), rig `.p2lrt` (dùng `rigger`), hoặc nghiệm thu thực họa 3 tầng sau xuất (dùng `visual-render-qc`).
- **Ví dụ Input:** `Chạy lookdev và build preview cho apps/opencut/lessons/minna-23 (kiểm tra gate coder và xả VRAM R12 trước khi render).`
- **Ví dụ Output:**
  - `Pre-flight`: `izumi gate director` PASS, `--dry-run` PASS.
  - `Assets & VRAM`: `assets2b_manifest.json` khớp 1-1; đã kill `:8002/:8188` (`nvidia-smi` xác nhận VRAM trống).
  - `Lookdev & Build`: xuất 3 frame `_preview_lookdev/` + video preview + `izumi gate score` kèm điểm từng hạng mục.

## Quy trình chuẩn 6 bước (chạy từ thư mục gốc repo/worktree hiện hành)

Trên Windows PowerShell 5.1, **KHÔNG dùng `;` thay cho `&&`** (vì `;` nuốt lỗi `$LASTEXITCODE`). Luôn tách từng lệnh trên một dòng và kiểm tra `if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` sau lệnh CLI ngoài; luôn bọc ngoặc kép `"..."` quanh mọi đường dẫn có `<ten>`.

### 1. Pre-flight & Kiểm tra đầu vào

- Xác minh thư mục bài học `apps/opencut/lessons/<ten>/` đã có đủ `project.yaml` (có pin `content_pack_version`, `style_version`), `storyboard.json`, `<ten>.script.vi.txt`, `visuals.toml` (`izumi.visuals.toml/2`) và các file `custom_scenes/*.tsx` (nếu có). Có thể dùng `izumi-mcp` v2 (13 tool qua gateway thống nhất `izumi hub mcp`: `get_studio_brief`, `get_lesson_status`, `search_assets`, `list_shot_cards`, `get_shot_spec`, `list_rigs_and_stages`, `izumi_doctor`, `izumi_preflight`, `izumi_validate_visuals`, `izumi_gate_check`, `render_preview_frames`, `get_anime_kit`, `izumi_db_list_jobs`) hoặc `izumi catalog brief --format md` để kiểm tiến độ từ `opencut.db`, soi sức khỏe môi trường (`izumi_doctor`) và đối chiếu 2 catalog SSOT (`catalog/assets.manifest.json`, `catalog/shot_registry.json` — 28 Shot Cards) mà không chạm trực tiếp file DB.
- Kiểm tra đồng bộ 2 catalog SSOT trước khi dựng: `izumi catalog sync --check --tracked-only` (`git add` asset mới trước, vì lệnh chỉ đối chiếu file git theo dõi). Cờ này có từ IZUMI_STUDIO_RUST#280; nếu `izumi.exe` báo không nhận cờ thì build lại.
- Kiểm tra mọi `custom_scenes/*.tsx` đều có `export default`:

```powershell
Get-ChildItem "apps\opencut\lessons\<ten>\custom_scenes\*.tsx" -ErrorAction SilentlyContinue | Where-Object { !(Select-String -LiteralPath $_.FullName -Pattern '^\s*export\s+(default\b|\{[^}]*\bas\s+default\b\})' -Quiet) }
```

- Chạy `izumi gate director "apps/opencut/lessons/<ten>"` và `izumi pipeline build "apps/opencut/lessons/<ten>" --visuals toml --stage preview --dry-run` để kiểm tra plan sạch trước khi đụng GPU.

### 2. Stage Three.js 2.5D (`Stage25DCanvas` / `LivingStageBackdrop` / `stage_preset`)

- **Engine:** Engine Blender 3D đã gỡ (Wave 3, PR #246): không chạy `izumi pipeline blender-shots`, không dựng crate `izumi-stage-assets`, không còn prop `useBlenderAssets`. Stage 2.5D dựng trực tiếp trong Remotion bằng Three.js qua `custom-kit.ts`.
- **Stage preset dùng chung (`stage_presets.toml` + `stage/presets/*.json`):** `stage_preset` hiện có `sunny_city_park`, `cozy_podcast_studio`, `night_tokyo_lounge` (`stage_time_of_day`: `0.15` sáng, `0.65` hoàng hôn, `0.92` đêm); 8 preset 2.5D (`office_dialogue`, `daily_japan_props`, `business_desk_mail`...) nằm ở `apps/opencut/apps/intro/src/stage/presets/presets.json`. Chỉ dùng `stage_preset` cho cảnh bối cảnh (`vn`, `dialogue`, Intro/Outro); cấm dùng trên bảng ngữ pháp (`grammar`, `compare`, `chart`, `GrammarTeardown`, `VerdictSlamPanel`). Lưu ý Advisory `CODER_STAGE_PRESET_UNKNOWN` của `izumi gate coder` hiện vẫn chỉ chấp nhận `sunny_city_park` — kiểm lại trước khi chọn preset khác.
- **`stage_shots/<shot>.json` (`Stage25DSpec`):** Xác minh đúng schema (`background: { image, depth, cover }`, `layers[]`, `props[]`, `camera: { preset, dof }`, `duration`), `camera.preset` chỉ thuộc 6 giá trị (`dolly_in`, `low_angle`, `top_down`, `dutch_tilt`, `whip_pan`, `dolly_zoom` — **CẤM dùng `dolly_zoom` cho shot làm nền bảng / outro board**, đổi sang `dolly_in`), nhân vật mặc định đặt nửa phải (`x >= 0.42`, `height <= 1.0`) để không đè `dockLeft` (trừ khi cảnh đi kèm dùng `right_panel_640px` với `custom_props.dock = "right"`), và không đặt prop 3D lên ảnh nền 2D đã vẽ sẵn bàn/đồ vật. `asset_contract.stage_shots` khớp 1-1; legacy `blender_shots/*.json` chỉ còn đọc tương thích cho 10 bài acceptance cũ.
- **Ràng buộc Three.js & tham chiếu phụ (`threejs`):** Tối đa 1 `<ThreeCanvas>`/cảnh, 0 `useFrame()`, tất định; `LivingStageGlslLayer` (opt-in `twinkle`/`noiseFlow`, mặc định tắt) và `TwinklePlane` trong `Stage25DCanvas` khi cần hạt sáng lặp. Khi cần tinh chỉnh `stage/presets/*.json`, kiểm lỗi hiển thị hoặc hiểu 6 GLSL shader sẵn có (`SkyGradientShader`, `WindFoliageShader`, `GridTwinkleShader`, `UvNoiseFlowShader`, `GodRaysShader`, `PainterlyBackdropShader`), gọi `lookup_skills` cho **`threejs`** làm tài liệu tham chiếu phụ (còn viết/thêm shader mới thuộc `code-implementer` hoặc `coder`).

### 3. Sinh ảnh AI (`imeji_v2` / NetaYume v3.5) & SFX

- **Ảnh minh họa Chibi đa cảnh (NetaYume v3.5 / ComfyUI `:8188`):** Đọc `references/netayume-chibi-scene-gen.md` trước khi sinh. Dùng checkpoint `NetaYumev35_pretrained_all_in_one.safetensors`, `864×1536` (`9:16` Short) hoặc `1280×720` (`16:9` Long), `30 steps / CFG 4.5 / res_multistep / linear_quadratic / shift 4.0`, khuôn prompt 3 phần + mô tả cảnh 4 bước (bối cảnh cố định → vị trí trái/phải + ngoại hình lặp y hệt → hành động + số lượng vật thể + `Exactly one/two characters` → chừa vùng trống trên/dưới cho Remotion), negative prompt cấm `text, letters`. Sinh **3 biến thể/cảnh** (seed `+100`) qua bộ script `D:\AI\izumi-chibi-gen`, **vision-QC 100% ảnh trên khung gốc full-res** (không kết luận lỗi chữ từ contact sheet `640×360`; chốt sạch toàn bộ ảnh **trước khi** build lần đầu dù PR #200 đã hash ảnh AI trong cache `scenes`), sửa prompt và chạy lại **riêng `id` hỏng**, rồi chép ảnh đạt chuẩn vào `apps/opencut/apps/intro/public/imeji-images/` đúng tên `visuals.toml` gọi. Sau khi turn bị ngắt/orphan recovery, luôn kiểm `curl http://127.0.0.1:8188/system_stats` trước khi chạy tiếp. Khung đơn giản chỉ có nhân vật đứng giải thích → dùng sprite + nền sẵn, không sinh AI thừa.
- **SFX:** Kiểm tra kho `apps/opencut/apps/intro/public/sfx/` để tái sử dụng trước. Với cue còn thiếu, gọi `POST /audio/sfx` (`imeji :8002`, `dsp_synth`) hoặc chạy:

```powershell
izumi pipeline assets2b "apps/opencut/lessons/<ten>" --skip-images
```

### 4. Đồng bộ `visuals.toml`, `assets2b_manifest.json` & Duyệt Hash

- Tìm toàn bộ `# NOTE(Izumi/imeji_v2): imeji-images/<ten_file>.png` trong `visuals.toml` (luôn neo theo từng block `[[scene]]` để không lem sang cảnh kế), đổi `bg` sang đường dẫn ảnh thật `imeji-images/<ten_file>.png`, và chỉ đổi `props.bgImage` nếu component `.tsx` đó có khai báo prop ảnh.
- Ghi đầy đủ 1-1 ảnh và SFX thật vào `build/assets2b_manifest.json` (theo schema bài mẫu đã build như `minna-22`) để giải `CODER_ASSET_CONTRACT_EARLY`, và cập nhật khóa `asset.lock.json` (`sha2`) bằng `izumi migrate "apps/opencut/lessons/<ten>" --update-lock` (lệch/thiếu lockfile là Warning ở `preview` và **Error cứng** ở `final`).
- Chỉ sau khi thầy đã duyệt kịch bản, ghi `build/.approved_hash` bằng lệnh chuẩn `izumi gate approve "apps/opencut/lessons/<ten>" --yes` (PR #199, không tự ghi tay), rồi chạy `izumi gate coder "apps/opencut/lessons/<ten>"` xác nhận 0 Blocker (gồm cả cổng chống lặp `shot_card`/`continuity_group` trên 28 Shot Cards — gồm 4 Shared Diagram Primitives PR #222 — và 5 mã Advisory: `CODER_BGM_DUCK_OUT_OF_RANGE`, `CODER_SFX_SNAP_INVALID`, `CODER_CJK_READCHECK_SHORT`, `CODER_STAGE_PRESET_UNKNOWN`, `CODER_STAGE_ON_GRAMMAR_BOARD`).

### 5. Kỷ luật VRAM R12 & Khởi động `textts`

- **R12 (Bắt buộc trước mọi bước render / Chromium):** Không chỉ gọi `POST /system/unload` hay `/free`, phải **kill cả cây process giữ cổng `:8002` (`imeji`) và `:8188` (`ComfyUI`)**, sau đó xác minh lại VRAM bằng `nvidia-smi`:

```powershell
Get-NetTCPConnection -LocalPort 8002,8188 -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.OwningProcess -gt 0 } | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { taskkill /PID $_ /T /F 2>$null }
nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
```

- **Khởi động `textts`:** Chạy từ thư mục gốc repo bằng `& ".\services\textts\.venv\Scripts\python.exe"` (Windows) hoặc `./services/textts/.venv/bin/python` (Linux/macOS). Nếu `.venv` chưa tồn tại thì dừng báo thầy (fail-closed), không fallback Python hệ thống.

### 6. Lookdev nhanh, Build Preview & Chấm điểm trực tiếp

- **Soi nhanh Lookdev (PR #170 / #200):** Chạy trước khi render bản đầy đủ; `--lookdev-sample` mặc định xuất frame mở đầu (`0`) + 1 frame settled cho **mỗi** `custom_scene` vào `_preview_lookdev/` (fail-closed, không ghi đè preview chính; vẫn hỗ trợ `--lookdev-sample <N>` hoặc lọc cảnh `--lookdev-scenes <id1,id2>`):

```powershell
izumi pipeline build "apps/opencut/lessons/<ten>" --visuals toml --stage preview --lookdev-sample
```

- **Build Preview (khi đã có manifest và `models/image/` trống):** Mọi lệnh build kéo dài `> 600s` bắt buộc chạy nền (`background=true, notify=true`) để tránh timeout kill giữa chừng. Kiểm tên bước sau `imeji assets` rồi chạy `--from`:

```powershell
izumi pipeline build "apps/opencut/lessons/<ten>" --list-steps
izumi pipeline build "apps/opencut/lessons/<ten>" --visuals toml --stage preview --from <step_name>
```

- **Soi thị giác & Chấm điểm trực tiếp (PR #200 — TẮT `gemini-4-hydrogen` mặc định):** Gọi `lookup_skills` cho **`visual-render-qc`** và chạy đủ 3 tầng nghiệm thu trên ảnh **khung gốc full-res** (kiểm `01-title`, cắt `<rt>`, tràn chữ, tỷ lệ vùng cháy sáng/luma vượt ngưỡng ở cả 16:9 và 9:16). Sau đó chạy `izumi gate score "apps/opencut/lessons/<ten>"` **từ thư mục gốc repo/worktree hiện hành**: lệnh mặc định chạy Tier-1 kỹ thuật & hợp đồng tài sản, **không gọi `gemini-4-hydrogen`**, trả `PENDING_HUMAN_REVIEW`. Sau khi thầy xem `_preview/`, chốt kết quả trực tiếp bằng:

```powershell
izumi gate score "apps/opencut/lessons/<ten>" --human-pass --score 90 --note "..."
# hoặc: izumi gate score "apps/opencut/lessons/<ten>" --human-fail --score 60 --note "..."
```

  Lệnh sẽ tự ghi `PASS`/`FAIL` + `inputs_hash` vào `quality_scores` để mở khóa `--stage final`.

## Các bẫy cần tránh

- **Không chạm trực tiếp `opencut.db`:** Không mở, sửa hoặc xóa tay `workspace/opencut.db`; mọi thao tác đi qua `izumi` CLI.
- **Không dùng lệnh Python hoặc `vislib.ops` cũ:** Tuyệt đối bỏ qua `make_visuals.py`, `vislib.ops`, `2_gate_director.py`, `3_gate_coder.py`, `--visuals make`, `npx remotion render`.
- **Không dùng `bunx tsc --noEmit` trần ở `apps/opencut/apps/intro` để chứng nhận `custom_scenes/*.tsx`:** Dùng `izumi gate coder` (`CODER_TSX_TSC`).
- **Môi trường Windows & Git:** Dùng đường dẫn `D:/...` cho `ffmpeg` native, không giả định `PIL` có sẵn, không dùng bash heredoc `<< 'EOF'` khi shell chặn; khi gặp `Access is denied` ở `git`/`gh pr checks`/`tasklist`, chuyển sang `"C:\Program Files\Git\cmd\git.exe"`, `gh api` và PowerShell `Get-Process`; tuyệt đối không push sang remote `imeji` (luôn đẩy `origin`).
- **Dọn rác 2 lớp (`R08`):** Không bao giờ chạy `git clean -fdx`.
