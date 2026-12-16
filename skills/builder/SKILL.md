---
name: builder
description: "Van hanh pha Stage 3D Blender, sinh asset AI/SFX, lookdev nhanh va build/render cuc bo tren D:\\AI\\izumi-studio-rust (IZUMI_STUDIO_RUST Chang 8+ thuan Rust). Su dung khi nguoi dung yeu cau dung hoac xuat Blender stage (.blend, izumi-stage-assets, stage_presets.toml, blender_shots/*.json), sinh anh NetaYume/ComfyUI (:8188) va SFX imeji (:8002, assets2b --skip-images), dong bo # NOTE(Izumi/imeji_v2) va build/assets2b_manifest.json, xa VRAM theo luat R12, chay --lookdev-sample, izumi pipeline build, hoac cham izumi gate score. KHONG dung de soan kich ban (director), viet visuals.toml/TSX (coder), hay rig nhan vat 2.5D (rigger)."
---
# Builder

Skill vận hành toàn bộ pha **Stage 3D Blender, sinh asset cục bộ (`imeji_v2` / SFX), Lookdev nhanh (`--lookdev-sample`) và Build/Render** cho bài giảng trên `D:\AI\izumi-studio-rust`. Xưng "em", gọi người dùng là "thầy". Ngắn gọn, kỷ luật VRAM 16 GB, không bao giờ tự chạy bước tốn GPU nặng khi chưa có lệnh rõ.

## Khi nào sử dụng

- Dựng, cập nhật hoặc render stage 3D dùng chung (`izumi-stage-assets`, `.blend`, VP9 alpha passes, `stage_presets.toml`) và `blender_shots/*.json`.
- Chạy pha sinh ảnh NetaYume (`ComfyUI :8188`) và SFX (`imeji :8002` / `assets2b --skip-images`) rồi đồng bộ `# NOTE(Izumi/imeji_v2)` vào `visuals.toml` và `build/assets2b_manifest.json`.
- Kiểm soát tài nguyên máy Windows 11 (32 GB RAM, RTX 5060 Ti 16 GB VRAM), xả VRAM theo **R12**, bật `textts` đúng `.venv`.
- Chạy soi nhanh `--lookdev-sample`, build preview/final (`izumi pipeline build --visuals toml`) và chấm điểm (`izumi gate score`).

## Quy trình chuẩn 6 bước (chạy từ gốc `D:\AI\izumi-studio-rust`)

Trên Windows PowerShell 5.1, luôn tách dòng hoặc dùng `;` thay cho `&&`.

### 1. Pre-flight & Kiểm tra đầu vào

- Xác minh thư mục bài học `apps/opencut/lessons/<ten>/` đã có đủ `project.yaml`, `storyboard.json`, `<ten>.script.vi.txt`, `visuals.toml` và các file `custom_scenes/*.tsx` (nếu có).
- Kiểm tra mọi `custom_scenes/*.tsx` đều có `export default`:

```powershell
Get-ChildItem apps\opencut\lessons\<ten>\custom_scenes\*.tsx -ErrorAction SilentlyContinue | Where-Object { !(Select-String -Path $_.FullName -Pattern '^\s*export\s+(default\b|\{[^}]*\bas\s+default\b\})' -Quiet) }
```

- Chạy `izumi gate director apps/opencut/lessons/<ten>` và `izumi pipeline build apps/opencut/lessons/<ten> --visuals toml --stage preview --dry-run` để kiểm tra plan sạch trước khi đụng GPU.

### 2. Stage 3D dùng chung & Blender Shots

- **Stage dùng chung (`LivingStageBackdrop`, `stage_presets.toml`):** Hiện có preset `sunny_city_park` (`sunny_city_park.blend`, 240 frame VP9 alpha mux qua `izumi-stage-assets`). Chỉ áp dụng cho cảnh bối cảnh (`vn`, `dialogue`, Intro/Outro) với `stage_time_of_day` (`0.15` sáng, `0.65` hoàng hôn, `0.92` đêm); cấm dùng trên bảng ngữ pháp (`grammar`, `compare`, `chart`, `GrammarTeardown`, `VerdictSlamPanel`).
- **Blender shots (`blender_shots/<shot>.json`):** Xác minh đúng schema mới (`background: { image, depth, cover }`, `layers[]`, `props[]`, `camera: { preset, dof }`, `duration`), `camera.preset` chỉ thuộc 6 giá trị (`dolly_in`, `low_angle`, `top_down`, `dutch_tilt`, `whip_pan`, `dolly_zoom`), nhân vật đặt nửa phải (`x >= 0.42`, `height <= 1.0`) để không đè `dockLeft`, và không đặt prop 3D lên ảnh nền 2D đã vẽ sẵn bàn/đồ vật.

### 3. Sinh ảnh AI (`imeji_v2` / NetaYume) & SFX

- **Ảnh AI:** Sinh bằng NetaYume qua ComfyUI (`127.0.0.1:8188`) vào `apps/opencut/apps/intro/public/imeji-images/` kèm negative prompt chuẩn (`no vehicles, no text, no letters, balanced daylight, no overexposure`). Phải vision-QC 100% ảnh trước khi nối vào `visuals.toml`.
- **SFX:** Kiểm tra kho `apps/opencut/apps/intro/public/sfx/` để tái sử dụng trước. Với cue còn thiếu, gọi `POST /audio/sfx` (`imeji :8002`, `dsp_synth`) hoặc chạy:

```powershell
izumi pipeline assets2b apps/opencut/lessons/<ten> --skip-images
```

### 4. Đồng bộ `visuals.toml`, `assets2b_manifest.json` & Duyệt Hash

- Tìm toàn bộ `# NOTE(Izumi/imeji_v2): imeji-images/<ten_file>.png` trong `visuals.toml` (luôn neo theo từng block `[[scene]]` để không lem sang cảnh kế), đổi `bg` sang `imeji-images/<ten_file>.png`, và chỉ đổi `props.bgImage` nếu component `.tsx` đó có khai báo prop ảnh.
- Ghi đầy đủ 1-1 ảnh và SFX thật vào `build/assets2b_manifest.json` (theo schema bài mẫu đã build như `minna-22`) để giải `CODER_ASSET_CONTRACT_EARLY`.
- Chỉ ghi `build/.approved_hash` và `build/.approved_tsx_hash` khi thầy đã duyệt, rồi chạy `izumi gate coder apps/opencut/lessons/<ten>` xác nhận 0 Blocker và kiểm tra 5 mã Advisory (`CODER_BGM_DUCK_OUT_OF_RANGE`, `CODER_SFX_SNAP_INVALID`, `CODER_CJK_READCHECK_SHORT`, `CODER_STAGE_PRESET_UNKNOWN`, `CODER_STAGE_ON_GRAMMAR_BOARD`).

### 5. Kỷ luật VRAM R12 & Khởi động `textts`

- **R12 (Bắt buộc trước mọi bước render / Chromium):** Không chỉ gọi `POST /system/unload` hay `/free`, phải **kill hẳn process cổng `:8002` (`imeji`) và `:8188` (`ComfyUI`)**:

```powershell
Get-NetTCPConnection -LocalPort 8002,8188 -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.OwningProcess -gt 0 } | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { Stop-Process -Id $_ -Force }
```

- **Khởi động `textts`:** Chạy từ gốc `izumi-studio-rust` bằng `services/textts/.venv/Scripts/python.exe` (Windows) hoặc `services/textts/.venv/bin/python` (Linux/macOS). Nếu `.venv` chưa tồn tại thì dừng báo thầy, không fallback Python hệ thống.

### 6. Lookdev nhanh, Build Preview & Chấm điểm

- **Soi nhanh Lookdev (PR #170):** Chạy trước khi render bản đầy đủ; xuất 3 frame mẫu cô lập vào `_preview_lookdev/` (fail-closed, không ghi đè preview chính):

```powershell
izumi pipeline build apps/opencut/lessons/<ten> --visuals toml --stage preview --lookdev-sample
```

- **Build Preview (khi đã có manifest và `models/image/` trống):** Kiểm tên bước sau `imeji assets` rồi chạy `--from`:

```powershell
izumi pipeline build apps/opencut/lessons/<ten> --list-steps
izumi pipeline build apps/opencut/lessons/<ten> --visuals toml --stage preview --from <step_name>
```

- **Soi thị giác & Chấm điểm:** Kiểm tra `01-title`, cắt `<rt>`, tràn chữ, vùng nóng `<= 10%`, cả 16:9 và 9:16; sau đó chạy `izumi gate score apps/opencut/lessons/<ten>` **từ thư mục gốc repo** (`D:\AI\izumi-studio-rust`) để nhận đúng `anchors_dir`.

## Các bẫy cần tránh

- **Không chạm trực tiếp `opencut.db`:** Không mở, sửa hoặc xóa tay `workspace/opencut.db`; mọi thao tác đi qua `izumi` CLI.
- **Không dùng lệnh Python cũ:** Tuyệt đối bỏ qua `make_visuals.py`, `2_gate_director.py`, `3_gate_coder.py`, `--visuals make`, `npx remotion render`.
- **Không dùng `bunx tsc --noEmit` trần ở `apps/opencut/apps/intro` để chứng nhận `custom_scenes/*.tsx`:** Dùng `izumi gate coder` (`CODER_TSX_TSC`).
- **Dọn rác 2 lớp (`R08`):** Không bao giờ chạy `git clean -fdx`.
