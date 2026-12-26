# Bảng duyệt và lệnh QA

## Chuẩn bị

blender-skills nằm ở `workspace/backups/blender-skills-2.1.2/` (git bỏ qua). Mất thì tải lại đúng bản đã đọc: `git clone https://github.com/EL4CTEO/blender-skills` rồi `git checkout 04fbfe6`. Đổi phiên bản thì đọc lại mã trước khi chạy.

```bash
export BLENDER_EXE="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
BS=workspace/backups/blender-skills-2.1.2/skills
RUN="python $BS/blender-core/scripts/run_in_blender.py"
L="Body Face Hair EyeWhite Iris EyeMouth Eyebrow Accessory_sakura Outfit_casual"
```

Cờ của bộ chạy đứng trước `--`, cờ của công cụ đứng sau. `ok` là chạy được, `pass` mới là đạt; `--require-pass` trả mã 3 khi rớt. Dùng đường dẫn tuyệt đối cho file ra.

## Lệnh theo mốc

```bash
# M1
$RUN --blend hana.blend --require-pass chibi_check.py -- casual
$RUN --blend hana.blend --tool review_shots -- --objects Body Face Hair Outfit_casual --mode solid --views front right back three_quarter --out <ảnh.png>
# M2
$RUN --blend hana.blend --tool shapekeys -- --mesh Face --report
# M3
$RUN --blend hana.blend --tool qa_check -- --objects $L --profile game --no-uv
$RUN --blend hana.blend --tool rig_check --require-pass -- --armature hana_rig
$RUN --blend hana.blend --tool stress_poses -- --armature hana_rig --save <stress.blend>
$RUN --blend <stress.blend> --tool garment -- --body Body --check Outfit_casual --frames 1,10,20,30,40,50
$RUN --blend hana.blend --tool check_export --require-pass -- --file <hana.glb> --source-objects $L Outfit_office --require skin materials morphs
```

M4 đo bằng script chuyển động trong `3d-model/references/chuyen-dong.md`: chuyển động là hàm thời gian ở phía web, GLB không có clip nên `loop_check` không áp dụng.

### Các thế phải thử ở M3

`stress_poses` có sẵn: giơ tay (khung 10), gập khuỷu (20), nhấc gối (30), ngồi xổm (40), xoay thân và đầu (50). Phải tự thêm bốn thế:

- **Cúi đầu 15–20°:** cằm không chạm ngực, cổ áo. Chạm thì nâng khớp `head` lên trong hộp sọ trước khi sửa cổ áo.
- **Tay chạm má:** tay chibi ngắn, phải với tới má và miệng.
- **Dang chân** và **xoay cổ tay.**

Xem ảnh phối cảnh (tiêu cự 85 mm), không chỉ ảnh trực giao.

## Đọc kết quả QA cho chibi

| Công cụ báo | Xử lý |
|---|---|
| `no UV map` | Bỏ qua: các lớp tô bằng màu đỉnh. Riêng `Hair` và `Iris` phải có UV |
| `floating` ở `Accessory_`, `Eyebrow`, nếp mi, môi | Bỏ qua nếu là mảnh rời có chủ ý và nhìn ảnh không thấy hở |
| `floating` ở `Body`, `Outfit_` | Xem từng chỗ; hai ống chân nằm trong giày là bình thường |
| `z-fighting` | Phải sửa, trừ khi chứng minh được là không nhìn thấy |
| `garment` báo rớt ở bàn tay, ngón tay | Xem ảnh: tia đo bắn từ tay trúng cổ tay áo hoặc váy bên cạnh |
| `garment` báo rớt ở đùi, hông, ngực, bắp tay | Lỗi thật: xóa da bị che hoặc sửa trọng số |
| `check_export` lệch số tam giác | Thường do liệt kê thiếu bộ trang phục |

## Bảng duyệt, đã chấm v1–v3 (2026-12-24)

✔ đạt, ✘ rớt, – chưa đo. Bản mới thêm một cột, không xóa cột cũ.

### A. Tỉ lệ (`chibi_check.py`, bộ casual)

| Mục | Ngưỡng | v1 | v2 | v3 |
|---|---|---|---|---|
| Số đầu | 2,85–3,05 | ✘ 2,29 | ✘ 2,68 | ✔ 2,96 |
| Tóc ngang mắt | 1,15–1,40 | ✔ 1,17 | ✘ 1,09 | ✘ 0,91 |
| Tóc ngang cằm | 1,45–1,80 | ✘ 1,15 | ✘ 1,07 | ✘ 0,98 |
| Mặt | 0,68–0,80 | ✔ 0,78 | ✘ 0,88 | ✔ 0,72 |
| Khoảng cách tròng | 0,32–0,39 | – | – | ✔ 0,36 |
| Hông ÷ cao | 0,35–0,39 | ✘ 0,34 | ✘ 0,40 | ✔ 0,37 |
| Vai ÷ tóc | ≤ 0,60 | ✔ 0,48 | ✔ 0,41 | ✘ 0,79 |
| Gấu váy ÷ tóc | ≤ 0,85 | ✔ 0,58 | ✔ 0,63 | ✘ 1,15 (office 0,88) |

### B. Mặt

| Mục | v1 | v2 | v3 |
|---|---|---|---|
| Hốc mắt, khe miệng thật | ✘ ảnh dán | ✘ ảnh dán | ✔ |
| Mặt nghiêng có trán, mũi, cằm | ✘ | ✘ người dùng chê đầu phẳng | ✔ |
| Mắt xa còn thấy tròng ở góc 3/4 | – | ✔ | ✔ |
| Nhắm mắt không còn vệt trắng, nếp mi lơ lửng | – | – | ✔ |
| Đủ morph | ✘ | ✘ | ✔ |
| Morph bằng 0 trong file | – | – | ✘ tất cả đang bằng 1 |

### C. Tóc và trang phục

| Mục | v1 | v2 | v3 |
|---|---|---|---|
| Lọn mềm, ngọn thuôn, không zíc zắc | ✔ | ✘ gãy góc | ✘ thẳng, nhọn như gai |
| Nhìn sau và nghiêng ra tóc, không ra mũ bảo hiểm hay tấm rèm | – | ✘ mảng phẳng | ✘ mảng phẳng |
| Cúi đầu, tay chạm má, dang chân, xoay cổ tay | – | – | – |
| Vai, tay áo gọn hơn đầu | ✔ | ✔ | ✘ tay áo phồng |
| Lọn tóc không xuyên tay áo khi chắp tay | – | – | ✔ |
| Ngồi xổm: đùi không lộ qua váy | – | – | ✔ |
| Ngồi xổm: gấu váy không nhọn | – | – | ✘ bộ casual |
| Da bị che đã bỏ | ✘ | ✘ | ✘ đùi, bàn chân |

### D. Lưới và file

| Mục | Ngưỡng | v1 | v2 | v3 |
|---|---|---|---|---|
| Tam giác đang hiển thị | 8.500–20.000 | ✘ 119.810 | ✘ 20.260 | ✘ 21.584 |
| Tên lớp đúng mục 2 | đủ | ✘ | ✘ thiếu lòng trắng, tròng rời | ✔ |
| Mặt chồng mặt ở trang phục | 0 | ✘ 3.014 | ✘ 546 | ✘ 630, gần hết ở đế giày |
| Mặt chồng mặt ở tóc | 0 | ✘ 33 | ✘ 30 | ✘ 45, ở đỉnh đầu |
| Bàn tay kín, đủ 5 ngón | 0 cạnh hở | – | – | ✔ |
| `rig_check` | pass | ✔ | ✔ | ✔ |
| `check_export` đủ lớp | pass | – | – | ✔ |

### E. Chuyển động

| Mục | Ngưỡng | v1 | v2 | v3 |
|---|---|---|---|---|
| Chân trụ trượt | ≤ 0,01 m/s | – | – | ✔ 0,008 |
| Gối | không duỗi hẳn | – | – | ✔ 9–73° |
| Xương xoay nhanh nhất | ≤ 800°/s | – | – | ✔ 640 |
| Bàn chân thấp nhất | ≥ 0 | – | – | ✔ 0 |
| Đổi trang phục không lộ khung trống | – | – | – | ✔ |

### Kết luận

| Bản | Người dùng | Đọc từ số đo |
|---|---|---|
| v1 | Yêu cầu làm lại | Đầu quá to so với thân, mặt là ảnh dán, lưới quá nặng |
| v2 | Chê đầu phẳng | Mặt quá rộng, tóc hẹp dần, mắt và miệng vẫn là hình dán |
| v3 | Chưa đạt | Mặt và chuyển động đạt, **dáng rớt**: tóc hẹp hơn mẫu 28–41%, vai và váy phồng |

Người dùng chưa nói rõ lý do rớt của v3; cột phải là suy ra từ số đo. Khi có lý do thật thì ghi đè vào đây.

**Phải sửa ở v4:** nới khối tóc theo bảng khối tóc đầy đủ trong `3d-model/references/ti-le-mau.md`, thu tay áo và váy, bỏ da bị che, gộp đế giày, đặt morph về 0, giảm khoảng 1.600 tam giác. Khuôn mặt và phần chuyển động giữ lại.
