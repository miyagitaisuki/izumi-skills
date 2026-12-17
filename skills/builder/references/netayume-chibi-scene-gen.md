# Quy trình Sinh Ảnh Minh Họa Chibi Đa Cảnh (NetaYume v3.5 / ComfyUI `:8188`)

Tài liệu thực chiến cho pha sinh ảnh minh họa bối cảnh + nhân vật chibi (không cần LoRA hay ảnh tham chiếu) bằng **NetaYume v3.5** trên ComfyUI cục bộ (`127.0.0.1:8188`) và bộ script bền tại `D:\AI\izumi-chibi-gen`, áp dụng cho cả **Short dọc (`9:16`)** và **Video dài ngang (`16:9`)**.

## 1. Thông số NetaYume v3.5 đã kiểm chứng

| Thông số | Giá trị chuẩn |
|---|---|
| **Checkpoint** | `NetaYumev35_pretrained_all_in_one.safetensors` |
| **Kích thước** | `864×1536` (Short dọc `9:16`) · `1280×720` (Video dài ngang `16:9`) |
| **Steps / CFG** | `30` / `4.5` |
| **Sampler / Scheduler** | `res_multistep` / `linear_quadratic` |
| **Shift** | `4.0` |
| **Seed & Biến thể** | Mỗi cảnh 1 seed gốc (vd `241001..241005`), sinh **3 biến thể/cảnh**, mỗi biến thể **cộng `100`** (`seed`, `seed+100`, `seed+200`) |
| **LoRA / Ảnh tham chiếu** | Không bắt buộc (giữ đồng nhất tương đối bằng chuỗi tả ngoại hình lặp y hệt; bù lệch nhẹ tóc/phụ kiện bằng chọn lọc đa seed) |

## 2. Khuôn Prompt 3 phần & Mô tả cảnh 4 bước

### Khuôn ghép 3 phần (bắt buộc cho Lumina / NetaYume v3.5)
```text
You are an assistant designed to generate anime images based on textual prompts. <Prompt Start> chibi anime style, super deformed, big head small body, clean lineart, flat cel shading, <mô tả cảnh>
```

### Thứ tự 4 bước viết `<mô tả cảnh>` (bằng câu tiếng Anh đầy đủ)
1. **Bối cảnh cố định:** Mô tả phòng/không gian lặp giống hệt giữa các cảnh thuộc cùng chuỗi (vd: tường xanh nhạt, rèm navy).
2. **Vị trí (trái/phải) & Khóa ngoại hình nhân vật:** Nêu rõ **ai đứng bên trái, ai đứng bên phải**, lặp **y hệt từng từ** chuỗi mô tả ngoại hình xuyên suốt mọi cảnh (tóc, màu mắt, phụ kiện đặc trưng, trang phục).
   - *Ví dụ mẫu (áp dụng tổng quát cho mọi dàn nhân vật):*
     - Nhân vật A: `very long dark brown hair, brown eyes, pink cherry blossom hair ornament, cream blouse with pink ribbon, brown pleated skirt`
     - Nhân vật B: `short black hair, brown eyes, beige open cardigan over white t-shirt, navy jeans`
3. **Hành động, biểu cảm, số lượng đồ vật & Khóa sĩ số:** Nêu rõ hành động, cảm xúc, số lượng chính xác đồ vật cầm/tương tác (vd: `one white gift box`) và **chốt cứng sĩ số**: `Exactly two characters.` hoặc `Exactly one character.`
4. **Bố cục chừa vùng an toàn cho Remotion:**
   - **Video dài `16:9`:** Chừa tường/nền trống phía trên đầu (để đặt nhãn `"Hình N"`, mũi tên, biểu tượng ✨/❗) và vùng dưới cho khung thoại furigana.
   - **Short `9:16`:** Chừa tường trống phía trên **và** sàn trống ở **1/4 dưới** để đặt tiêu đề và phụ đề.

### Negative prompt bắt buộc
- Luôn cấm chữ trên ảnh (`text, letters, watermark, speech bubble`) kết hợp nền sáng sạch (`no vehicles, balanced daylight, no overexposure`).
- **Tách lớp tuyệt đối:** Chữ, mũi tên, ô `?` che nửa khung, biểu tượng ✨/❗, nhãn `"Hình N"` và khung thoại furigana **KHÔNG để AI vẽ** — toàn bộ do Remotion phủ lên sau ở bước `izumi pipeline build`.

## 3. Quy trình 6 bước vận hành (`D:\AI\izumi-chibi-gen`)

Thư mục script bền ngoài repo: `D:\AI\izumi-chibi-gen` (gồm `comfy_short.py`, `prompts_short.json` cho `9:16`; `comfy24.py`, `prompts24.json` làm mẫu cho `16:9`; `README.md`).

1. **Lọc cảnh thật sự cần sinh AI từ `storyboard.json`:**
   - Lấy danh sách `image_prompt` (`id`, mô tả, `seed`).
   - Khung giải thích đơn giản chỉ cần nhân vật đứng nói chuyện trên hành lang/lớp học → **tái sử dụng sprite + nền có sẵn**, không sinh AI thừa.
2. **Chuẩn hóa prompt vào file JSON ghi đè (`prompts_*.json`):**
   - Viết lại theo đúng khuôn 3 phần + 4 bước ở mục 2, khóa trái/phải và lặp y hệt mô tả ngoại hình.
3. **Sinh hàng loạt 3 biến thể/cảnh (bật ComfyUI `:8188` trước):**
   - Short `9:16`: `python D:\AI\izumi-chibi-gen\comfy_short.py b 3`
   - Video dài `16:9`: `python D:\AI\izumi-chibi-gen\comfy24.py a 3`
4. **Vision-QC & Sinh lại cục bộ theo `id` lỗi:**
   - Soi lưới ảnh sinh ra, loại ngay ảnh dính: **thừa/thiếu người**, **hỏng tay/ngón**, **đảo vị trí trái–phải**, **lọt chữ**, hoặc **che mất vùng trống UI**.
   - Cảnh nào hỏng → chỉnh prompt rồi chạy lại **riêng `id` đó** (không chạy lại toàn bộ):
     `python D:\AI\izumi-chibi-gen\comfy24.py b 3 ai_03_moving`
5. **Đưa ảnh đạt chuẩn vào bài & Đồng bộ hợp đồng:**
   - Chép ảnh đã chọn vào `apps/opencut/apps/intro/public/imeji-images/` khớp đúng tên file mà `visuals.toml` (`# NOTE(Izumi/imeji_v2)`) gọi để đồng bộ cache `scenes`.
   - Ghi đủ 1-1 vào `build/assets2b_manifest.json` và chạy `izumi migrate "apps/opencut/lessons/<ten>" --update-lock`.
6. **Xả VRAM (Luật R12) & Dựng Remotion:**
   - Kill toàn bộ process giữ cổng `:8188` (`ComfyUI`) và xác nhận VRAM trống qua `nvidia-smi` trước khi chạy `izumi pipeline build`.
   - Các ô tổng kết thu nhỏ (grid 4–5 hình cuối bài) tái sử dụng trực tiếp chính các file ảnh nền đã chọn, không sinh thêm.
