---
name: izumi-layered-sprite
description: "Sinh bộ ảnh sprite PNG nửa thân dạng tách lớp (base trống mặt + các lớp biểu cảm mắt, lông mày, miệng và trang phục) cho nhân vật chibi Izumi dùng trong video visual novel và Remotion. Sử dụng khi người dùng yêu cầu tạo base trống mặt cho Izumi, sinh lớp biểu cảm rời (E01-E10), lập bảng tọa độ slots.json, viết prompt sinh sprite/layer theo brief chuẩn, hoặc hậu xử lý tách nền/ghép lớp và kiểm toán alpha nhân vật."
---
# Izumi Layered Sprite

Skill chuẩn hóa quy trình sinh sprite nửa thân (từ thắt lưng trở lên) cho nhân vật chibi Izumi theo kiến trúc **tách lớp module (base trống mặt + lớp biểu cảm rời + lớp trang phục)** để ghép linh hoạt, chạy lip-sync trong Remotion và đạt chuẩn kiểm toán alpha của IMEJI.

## Khi nào sử dụng

- Người dùng yêu cầu tạo ảnh `base` trống mặt (không mắt, không lông mày, không miệng) cho nhân vật Izumi.
- Người dùng yêu cầu sinh các lớp biểu cảm rời (`expr_brow_L/R`, `expr_eye_L/R`, `expr_mouth`) theo mã `E01` đến `E10`.
- Người dùng cần tạo cấu trúc file `slots.json`, viết prompt chuẩn từ ảnh tham chiếu `assets/anchor-7.png`, hoặc thực hiện quy trình tách nền, làm sạch alpha, căn tọa độ và ghép lớp trong Remotion.

## 1. Ảnh tham chiếu & Thông số nền

- **Anchor chính:** `assets/anchor-7.png` (nhân vật chibi tóc nâu ngang vai gợn sóng, mắt nâu to, mặc đồng phục blazer xanh navy, cà vạt xanh sọc, ôm sách đỏ).
- **Quy tắc bắt buộc:** Mọi lần sinh ảnh đều phải đính kèm `assets/anchor-7.png` để giữ nguyên kiểu tóc, màu da, viền nâu mảnh và tỉ lệ đầu. Không sinh từ văn bản thuần túy.
- **Kích thước & Đường cắt:** Canvas **1024 x 1024 px**, cắt ngang tại thắt lưng (`y = 700 px`), không lộ chân. Mọi lớp sinh ra phải giữ nguyên kích thước canvas 1024 x 1024 px để khóa tọa độ.
- **Nền:** Sinh trên nền trắng thuần `#FFFFFF` phẳng (không đổ bóng, không gradient) để tách nền sạch bằng phương pháp loang màu (flood-fill) từ mép ảnh mà không làm mất chi tiết sáng màu (như lòng trắng mắt hay răng).

## 2. Cấu trúc phân lớp chuẩn (Thứ tự từ dưới lên)

1. `base_body` - Thân, tay, cổ, váy/áo (không có đầu/mặt).
2. `base_hair_back` - Tóc sau.
3. `base_face` - Khuôn mặt trống (da, má hồng nhẹ, tai), tuyệt đối không có mắt, lông mày, miệng hay mũi.
4. `expr_brow_L`, `expr_brow_R` - Lông mày trái và phải.
5. `expr_eye_L`, `expr_eye_R` - Mắt trái và phải (mở, nhắm, hoặc nhắm một bên).
6. `expr_mouth` - Miệng (đóng, cười, mở, tròn, hoặc theo khẩu hình nguyên âm).
7. `base_hair_front` - Tóc mái và tóc mai (nằm trên cùng để che tự nhiên một phần lông mày và mắt khi cần).

*Lưu ý thay trang phục:* Khi đổi đồng phục, chỉ cần thay lớp `outfit` tương ứng trên phần thân và giữ nguyên phần đầu cùng hệ thống lớp biểu cảm.

## 3. Quy trình 1: Sinh Base trống mặt

1. Đính kèm `assets/anchor-7.png` cùng prompt chuẩn sau:

```text
Same chibi anime girl as the reference: same brown wavy hair, same head size, same outfit, same proportions.
Upper body, cropped at the waist. The face is completely blank: no eyes, no eyebrows, no mouth, no nose. Smooth skin, soft pink cheeks only.
Hands at sides. Flat clean anime style, thin dark-brown outline, plain solid white background #FFFFFF, no shadow, no gradient.
```

**Negative prompt:**
`eyes, eyelashes, eyebrows, mouth, nose, lips, teeth, face features, text, watermark, legs, black background`

2. **Kiểm tra & Đo tọa độ (`slots.json`):**
   - Đảm bảo khuôn mặt trống hoàn toàn (nếu AI vẫn vẽ mờ mắt/miệng, dùng inpaint xóa sạch trước khi đo).
   - Đo chính xác tâm `(cx, cy)` và kích thước `(w, h)` của vùng đặt mắt, lông mày, miệng trên base đã duyệt và điền vào `slots.json` (không điền số ước đoán):

```json
{
  "canvas": [1024, 1024],
  "waist_y": 700,
  "eye_L":   {"cx": 0, "cy": 0, "w": 0, "h": 0},
  "eye_R":   {"cx": 0, "cy": 0, "w": 0, "h": 0},
  "brow_L":  {"cx": 0, "cy": 0, "w": 0, "h": 0},
  "brow_R":  {"cx": 0, "cy": 0, "w": 0, "h": 0},
  "mouth":   {"cx": 0, "cy": 0, "w": 0, "h": 0}
}
```

## 4. Quy trình 2: Sinh các lớp biểu cảm (`E01` - `E10`)

Mỗi biểu cảm gồm bộ file tách rời cho **mắt**, **lông mày** và **miệng**, đặt tên theo quy tắc `E{nn}_{brow|eye|mouth}_{L|R}.png` (ví dụ: `E04_brow_L.png`, `E03_mouth.png`).

| Mã | Biểu cảm | Mắt (`eye`) | Lông mày (`brow`) | Miệng (`mouth`) |
|---|---|---|---|---|
| E01 | neutral | mở | thường | khép |
| E02 | smile | nhắm cười (vòng cung) | thường | ω |
| E03 | happy | mở sáng | nhấc nhẹ | mở cười |
| E04 | angry | mở, mí nặng | nhíu vào trong | mím |
| E05 | sad | mở, mí cụp | cụp vào trong | hơi cong xuống |
| E06 | shy | mở, nhìn lệch | nhấc nhẹ | nhỏ, nghiêng |
| E07 | surprised | mở to | nhấc cao | tròn mở |
| E08 | worried | mở | nhíu nhẹ | méo nhẹ |
| E09 | thinking | nhìn lên | thường | mím nhẹ |
| E10 | wink | một mắt nhắm | thường | cười nhẹ |

**Mẫu prompt sinh từng bộ phận rời:**

```text
Only the {PART_DESCRIPTION} of a chibi anime girl, {EXPRESSION_DETAIL}, small, flat clean anime style, thin dark-brown outline, solid white background #FFFFFF, centered, no face, no skin.
```

## 5. Hậu xử lý Alpha, Kiểm toán & Tích hợp Remotion

- **Tách nền lớp biểu cảm:** Dùng thuật toán loang màu (flood-fill) từ mép ngoài ảnh vào để xóa nền `#FFFFFF`. Tuyệt đối không dùng ngưỡng màu toàn cục vì sẽ làm thủng phần lòng trắng mắt hoặc răng.
- **Làm sạch viền & đốm (`services/imeji/imeji/alpha_clean.py`):**
  - Với lớp `base` (`base_body`, `base_hair_*`, `base_face`, `outfit`): chạy `clean_sprite_alpha(img, despill_green=False)` (`despeckle_alpha` → `decontaminate_edges` có bảo vệ vùng trắng nội bộ → `despeckle_alpha`) và kiểm toán bằng `python -m imeji.audit_sprites --roots <thư_mục_base> --mode audit` theo quy chuẩn `01_QUY-TAC/QUY-CHUAN-KIEM-TOAN-VA-LAM-SACH-SPRITE.md`.
  - Với các lớp bộ phận nhỏ (`expr_eye_*`, `expr_brow_*`, `expr_mouth`): **không** chạy `despeckle_alpha` với ngưỡng mặc định vì chi tiết mắt/lông mày nhỏ có thể bị xem là đảo pixel rời; chỉ dùng flood-fill + `decontaminate_edges(trim_halo_px=1, despill_green=False)` để giữ trọn nét vẽ và lòng trắng mắt.
- **Đóng gói RGBA:** Lưu định dạng PNG RGBA, crop theo khung `slot` tương ứng (không crop sát theo nội dung pixel) và giữ nguyên offset `(left, top)` để chồng khít lên `base` mà không cần căn chỉnh thủ công bằng mắt.
- **Sử dụng trong Remotion:** Composition đọc `base` + các lớp `expr_*` theo mã biểu cảm trong kịch bản (ví dụ `E04`). Để làm lip-sync, chỉ cần hoán đổi lớp `expr_mouth` theo nguyên âm (あ, い, う, え, お, ん).

## 6. Danh sách kiểm tra chất lượng (Checklist bắt buộc)

- `base` không còn bất kỳ chi tiết mắt, mũi, miệng hay lông mày nào.
- Khi chồng lớp `expr_*` lên `base`, mắt, lông mày và miệng khớp đúng vị trí `slots.json`.
- Lớp `base_hair_front` nằm trên cùng và che đúng phần lông mày khi nhân vật cau mày (`E04`) hoặc buồn (`E05`).
- Độ dày nét vẽ và màu nâu viền của các lớp biểu cảm đồng nhất với `base`.
- Miệng đóng và miệng mở đều căn đúng vị trí cằm tự nhiên.
- **Đạt chuẩn `imeji.audit_sprites` cho lớp `base`:** `min(width, height) >= 512 px`, `stray_islands == 0`, `white_fringe_ratio <= 0.008`, `low_alpha_ratio <= 0.015`, và lòng trắng mắt/răng trên `expr_*` còn nguyên `alpha = 255`.
