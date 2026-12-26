---
name: 3d-toc
description: "Dựng tóc anime 3D thành bộ riêng úp lên đầu trọc, chia lọn kiểu VRoid, gắn xương từng chùm và mô phỏng tóc bay, tóc trượt trên áo. Dùng khi làm hoặc sửa tóc nhân vật 3D, tóc phồng, thừa, giật, xuyên vai, cần tóc chuyển động. KHÔNG dùng cho màu và nét viền (dùng `3d-npr`); chibi thì đọc `chibi` trước."
---

# 3d-toc

Mã mẫu trong bản sao Nagi mới nhất (skill `nagi-3d`): `bang_lon.py` (bảng lọn), `toc_rieng.py` (mặt cong nền), `n5.py` (ráp), `xuong_toc.py`, `vat_ly_toc.py`.

## Dựng

1. **Đầu trọc hoàn chỉnh trước**, có da đầu liền và tai. Tóc là bộ riêng úp lên. Cắt tóc từ hình vẽ mặt trước rồi uốn ra sau đã bị loại: xoay là phồng hoặc thừa dải.
2. Tám nhóm: `base`, `top`, `front`, `side_L`, `side_R`, `back`, `tail`, `extra`. Ba lớp: nền, lọn chính, sợi mảnh.
3. Mỗi lọn là một miếng kín giữa hai mép cong 3D; sửa dáng ở bảng lọn, không kéo từng đỉnh.
4. Chân lọn chui dưới lớp tóc đỉnh khoảng 2,4 mm. Nằm trên thì lộ mặt trong thành mảng nâu ở đường rẽ ngôi.
5. So từng góc với khung video xoay của mẫu ở cùng góc. Chỗ hay hỏng: thái dương phía xa ở 15°, dải ngoài ở 30°, đỉnh đầu nhìn từ trên.

## Sửa lọn

Trước khi sửa, tô màu từng lọn (`3d-kiem`, mục "Công cụ soi") và ghi cho mỗi lọn: chân, hai mép, chỗ rộng nhất, chỗ tách, chỗ lộ da, ngọn, và quan hệ với lọn bên cạnh.

- **Ba quan hệ khác nhau.** Chạm nhau: hai mép dùng chung một đường, không chồng hai lớp. Đè nhau: ghi rõ lọn nào ở trước, giữ thứ tự đó từ gốc đến ngọn. Hở: ghi thấy tóc dưới, da hay nền.
- **Chỗ tách khác chỗ lộ da.** Hai lọn có thể đổi hướng từ trên cao mà vẫn khép; khe chỉ mở ở đúng độ cao trong ảnh gốc. Thu mảnh lọn thì giữ bề rộng ở trên điểm lộ da, chỉ thu phía dưới.
- Mép lệch hoặc ngọn gãy thì sửa đường mép và mặt cắt ở phía trên, không kéo riêng ngọn.
- Vệt ngang chạy qua nhiều lọn: tìm thứ dùng chung (đường cong độ dày, phép ép, ranh giới vật liệu). Chỉ một lọn bị: tìm chỗ thắt hoặc xoắn đột ngột của lọn đó.
- Góc chéo hở mà nhìn thẳng thì khít: so độ sâu hai mép trước. Kéo dài lớp tóc dưới, không làm dày mọi lọn.
- Đỉnh đầu gồ khi nhìn nghiêng: lấy viền ngoài của cả khối tóc rồi hạ các lớp theo cùng một đường cong, không ấn riêng một chỗ.

## Xương

Mỗi chùm một chuỗi, con của xương đầu; trọng số theo độ cao của lọn. Nagi có 49 xương, 15 chùm: mái 3×2, bên ngắn 2×2, bên dài 2×4, sợi mảnh 2×3, sau 3×5, đuôi ngựa 6, đuôi nơ 2×2.

## Tóc bay

- Lò xo có cản, tính trước theo khung với bước con cố định: cùng đầu vào ra cùng kết quả.
- Tần số giảm dần về ngọn; mái cứng, đuôi ngựa mềm; có giới hạn độ lệch cho từng chùm.
- **Va chạm với áo đang biến dạng của từng khung**, không phải áo lúc nghỉ. Cảnh thử giơ tay: áo nghỉ thì tóc lẫn vào áo tới 6,7 mm, áo theo khung thì 0 mm.
- Tính một lần, lưu ra file, các tiến trình render cùng đọc (`dien.py --tinh`).
- Ảnh tĩnh: `vat_ly_toc.tha(arm)` thả tóc rơi theo tư thế trước khi chụp.
- **Tóc nảy trong clip** (người dùng báo ở bản 9): áo đang cử động hất chùm tóc ra rồi tóc bật lại từng khung. Cách sửa ở bản 10:
  - Cản tối thiểu 0,95 cho mọi chùm (`CAN`).
  - Làm mượt độ lệch theo thời gian bằng Gauss không trễ, sigma 3 khung (`lam_muot`), rồi đẩy lại phần còn lẫn ra khỏi áo và giữ độ dài đốt.
  - Gió và biên độ gật đầu nhỏ.
- Trước khi gửi clip, đọc dòng `NAY` của `dien.py --tinh`: `giat` của chùm nặng nhất từ 1,07 xuống 0,13 là hết nảy.
- Tay xuyên qua lọn tóc: người dùng đã chấp nhận.

Kiểm bằng skill `3d-kiem`, nhất là phần đo cú nhảy khi quay.
