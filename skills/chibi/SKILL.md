---
name: chibi
description: "Luật cố định cho nhân vật chibi 3D của Izumi (Hana, Fumi...): tỉ lệ đầu–thân, cấu trúc lớp, bốn mốc dừng xin duyệt và bảng duyệt đã chấm v1–v3. Đọc trước khi dựng, sửa, thêm trang phục hoặc duyệt một chibi 3D. Skill mỏng: vận hành Blender và QA dùng blender-skills, cách dựng chi tiết dùng `3d-model`. KHÔNG dùng cho nhân vật podcast dáng người lớn, phim trường 3D hay render video."
---

# chibi

| Tầng | Lo việc gì |
|---|---|
| **blender-skills** (EL4CTEO, MIT, bản 2.1.2) | Chạy Blender ngầm, QA lưới, xương, trang phục, file xuất |
| **`3d-model`** | Cách dựng mặt, tay, tóc, chuyển động, shader |
| **`chibi`** (file này) | Tỉ lệ, lớp, mốc duyệt. Khi trái nhau, file này thắng |

## 1. Tỉ lệ khóa cứng

`D` = đỉnh tóc − cằm. Mọi số chia cho `D`, đo ở thế nghỉ.

| Số đo | Đích | Cho phép | Nguồn |
|---|---|---|---|
| Cả người, kể cả tóc | 2,93 | 2,85–3,05 | mẫu Seia |
| Tóc ngang tầm mắt | 1,26 | 1,15–1,40 | mẫu Seia |
| Tóc ngang tầm cằm | 1,65 | 1,45–1,80 | mẫu Seia |
| Mặt, không kể tai | 0,71 | 0,68–0,80 | mẫu Seia |
| Khoảng cách hai tròng mắt | 0,35 | 0,32–0,39 | mẫu Seia |
| Khớp hông ÷ chiều cao | 0,37 | 0,35–0,39 | mẫu Seia |
| Vai kể cả tay áo ÷ tóc ngang cằm | ≤ 0,50 | ≤ 0,60 | đặt theo v1, v2 |
| Gấu váy ÷ tóc ngang cằm | ≤ 0,65 | ≤ 0,85 | đặt theo v1, v2 |

- **Đầu kể cả tóc luôn là khối rộng nhất.** Váy hoặc tay áo rộng hơn tóc là rớt, dù số đầu đúng.
- **Thiếu bề ngang thì nới tóc, không nới mặt.** Kéo mặt rộng ra cho đầy bộ tóc là lỗi của v2.
- Đổi trang phục không được đổi các số này. Trang phục phồng thì thu trang phục, không nới ngưỡng.
- Muốn đổi đích phải được người dùng duyệt, rồi sửa cả bảng này lẫn script đo.

## 2. Cấu trúc lớp

| Lớp | Nội dung | Morph |
|---|---|---|
| `Body` | Da thân, cổ, tay, chân. Bỏ da bị quần áo che | – |
| `Face` | Da mặt, tai, có lỗ mắt và khe miệng thật | 13 |
| `EyeWhite`, `Iris` | Lòng trắng; tròng rời, liếc bằng cách dời | – |
| `EyeMouth` | Mi, nếp mi, môi, khoang miệng, răng, lưỡi | 13, trùng tên với `Face` |
| `Eyebrow` | Mày, vẽ sau cùng để hiện qua mái | `browUp browSad` |
| `Hair` | Chỏm, mái, lọn, mảng sau | – |
| `Accessory_<tên>` | Hoa cài, kính... | – |
| `Outfit_<tên>` | Mỗi bộ một lưới, gồm cả giày | – |

- 13 morph: `blinkL blinkR smileL smileR wide a i u e o happy flat shy`. Không có biểu cảm giận.
- **Morph phải bằng 0 khi xuất.** Blender 5.3 đặt morph mới bằng 1, nên phải gán `value = 0` rõ ràng.
- Một khung xương `hana_rig` cho mọi bộ; tên xương `<phần>_L/_R`; tối đa 4 xương mỗi đỉnh.
- Không dùng `Halo`: đó là dấu riêng của Blue Archive.
- 8.500–20.000 tam giác, tính một bộ trang phục đang mặc.

## 3. Bốn mốc dừng xin duyệt

Làm xong mốc nào gửi ảnh mốc đó rồi **dừng**. Chưa được duyệt thì không làm mốc sau. v1–v3 đều dựng trọn gói rồi mới hỏi, nên sai tỉ lệ vẫn phải làm lại cả bộ.

| Mốc | Gửi | Đạt khi |
|---|---|---|
| **M1 Khối** | Khối xám đủ đầu, tóc, thân, váy: trước, nghiêng, sau, 3/4, đặt cạnh bản trước | Mục 1 đạt hết; thu nhỏ bằng con tem vẫn nhận ra Hana |
| **M2 Mặt** | Đầu trọc xám ba góc, rồi mới tới bản có màu và 12 biểu cảm | Nhóm B của bảng duyệt |
| **M3 Tóc, trang phục** | Bốn góc cho từng bộ, bản xám và bản màu; các thế thử ở bảng duyệt | Nhóm A, C, D |
| **M4 Chuyển động** | Clip 10–15 giây và số đo | Nhóm E |

Lệnh từng mốc và bảng duyệt đã chấm v1–v3: [references/bang-duyet.md](references/bang-duyet.md). Script đo mục 1 và 2: [references/chibi-check.md](references/chibi-check.md). Nguồn đã lọc, phần lấy và phần bỏ: [references/nguon.md](references/nguon.md).

**Xem bản xám trước bản màu ở mọi mốc.** Màu, viền và mắt to che lỗi khối; dáng của v3 lộ ngay khi bỏ màu.

**Người soi độc lập.** Người dựng dễ bỏ qua lỗi của chính mình. Trước khi gửi mỗi mốc, đưa ảnh cho một agent mới chỉ biết yêu cầu gốc và ảnh, không biết cách dựng; nó liệt kê từng lỗi, ghi *chặn* hay *nhỏ*. Còn lỗi chặn thì sửa rồi soi lại bằng agent khác. Việc này cần người dùng cho phép dùng agent phụ; chưa được phép thì tự soi theo bảng duyệt và ghi rõ là tự soi. Cùng một lỗi sửa hai lần không hết thì đổi cách dựng phần đó.

## 4. Luật

- Bản thử nằm trong scratchpad và `workspace/backups/`. Đưa vào `src/stage/` hay nối vào đường render phải xin phép.
- Mẫu tham khảo chỉ để đo số; giấy phép từng mẫu ở `3d-model/references/ti-le-mau.md`.
- Báo cáo phải ghi cả mục rớt và mục chưa đo. `pass` của công cụ không thay được mắt người dùng: đạt hết số vẫn chưa phải là được duyệt.
