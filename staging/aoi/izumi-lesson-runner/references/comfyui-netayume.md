# ComfyUI NetaYume fallback (khi imeji thiếu weights)

Dùng khi `services/imeji/models/image/` trống và config đã đánh dấu Illustrious OBSOLETE — đừng tải weights cũ.

## Chuẩn bị server

- Env đúng: `D:/AI/ComfyUI-Personal/.venv/Scripts/python.exe` (torch + CUDA), cwd PHẢI là `D:/AI/ComfyUI-Personal` (thư mục `comfy/` chỉ import được từ cwd đó).
- Checkpoint: `models/checkpoints/NetaYumev35_pretrained_all_in_one.safetensors`.
- Chạy nền: `main.py --listen 127.0.0.1 --port 8188`, đợi `system_stats` 200.
- Đừng convert blueprint UI (`Text to Image ...json`): nó đòi custom nodes không có sẵn (StringConcatenate, LLM enhancer...). Dựng workflow API tối giản bằng node core.

## Workflow API tối thiểu (đã kiểm chứng ra ảnh 1024x576)

`CheckpointLoaderSimple(ckpt)` → `CLIPTextEncode`(+, −) → `EmptySD3LatentImage(1024, 576, batch 1)` → `ModelSamplingAuraFlow(shift 4.0)` → `KSampler(res_multistep, simple, steps 24, cfg 3.5–4.0)` → `VAEDecode` → `SaveImage`. Submit `POST /prompt`, poll `/history/{id}`, tải qua `/view`.

## Prompt chống lỗi AI

NEG chung: `blurry, worst quality, jpeg artifacts, signature, watermark, text, letters, words, car, van, bus, vehicle, overexposed, burnt highlights`. Nếu vẫn ra chữ giả to: thêm `no signs, boards, labels, paper` + `plain solid placards`, hạ cfg còn 3.5.

## QC và dọn dẹp (R12)

- Soi mắt từng ảnh trước khi nhận: loại ngay nếu có chữ giả cỡ to, watermark, vật thể vô lý (ô tô trong tàu...). Tối đa 2 lần regen rồi dừng báo thầy.
- Cập nhật `visuals.toml`: NOTE đứng ngay trước `[[scene]]` thì áp cho đúng block scene đó (`bg` + `bgImage`); scene `practice` không có bg — ai của nó gán cho scene custom gần nhất dùng ảnh đó, mập mờ thì hỏi thầy.
- Xong việc: `POST /free` (`{"unload_models": true`), kill tiến trình ComfyUI, kiểm `nvidia-smi` trước khi build/render tiếp.
- Vẽ sfx bằng endpoint audio của imeji (`POST /audio/sfx`, provider dsp_synth) — đừng đợi bản image, hai đường độc lập.
