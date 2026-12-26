# Dựng mô hình trong Blender headless

Chạy: `blender.exe -b --factory-startup --python build.py -- <thư mục ra>` (khoảng 5 giây). Cả mô hình sinh bằng mã, không điêu khắc tay, nên sửa một số rồi chạy lại là đủ. Trong Blender: z lên, mặt nhìn về −y.

## Đầu

1. **Khối nền** từ bảng hàng ngang `(z, nửa ngang, trước, sau)`, nội suy Catmull–Rom, tiết diện siêu elip (số mũ 2,0 ở cằm → 2,6 ở trán để mặt phẳng hơn tròn).
2. **Độ sâu mặt trước** `Fe(x, z)` = nền, trộn 80% với một mặt phẳng nghiêng 23° tại mỗi mắt, cộng bướu mũi Gauss. Mọi thứ trên mặt (da, mi, mày, môi) đều lấy độ sâu từ cùng hàm này nên không bao giờ lệch nhau.
3. **Lưới có lỗ thật:** đặt vòng điểm quanh hai mắt và khe miệng (cách viền 0 / 0,007 / 0,017 / 0,030), điểm lưới thưa cho phần còn lại, rồi `mathutils.geometry.delaunay_2d_cdt` trên mặt trải phẳng `(góc × 0,21, độ dài cung)`. Bỏ tam giác có tâm nằm trong lỗ.
4. **Biến hình:** `bend(viền cũ, độ dời, bán kính, điểm)` kéo da theo viền với trọng số nghịch đảo khoảng cách, tắt dần ở bán kính 0,062 (mắt) và 0,034 (miệng). Tính lại độ sâu bằng `Fe` sau khi dời, nên mi trượt trên mặt cong thay vì cắt xuyên qua.
5. **Trạng thái gốc** để dựng lưới là mắt mở và miệng hé; hình nghỉ (`Basis`) là miệng khép cười nhẹ.

### Mắt

- Lòng trắng: tấm lõm sau viền mắt, thành hốc nối từ viền vào.
- Tròng: đĩa riêng, đặt lùi sau mặt da khoảng 0,0055 so với điểm sâu nhất của mi ở **mọi** vị trí, để nhắm mắt không bị lòi. Không biến hình; liếc là dời đĩa.
- Mi trên, đuôi mi, mi dưới, nếp mi, mày là dải lưới có màu đỉnh, tính từ cùng hàm `lids(trạng thái)`. Nếp mi cho bề rộng bằng 0 khi nhắm.
- Cười là mi cong lên (∩), nhắm là mi cong xuống (∪): hai đường đích khác nhau, không dùng chung.

### Miệng

- Một hàm `lips(tên)` với 4 số: nửa rộng, mở trên, mở dưới, độ nhếch mép. Mọi khẩu hình cùng số điểm nên thành morph được.
- Khoang miệng, răng, lưỡi và nét môi biến hình cùng hàm. Hàm dưới hạ theo khẩu hình (`a` 0,010, `o` 0,007).

## Tay

- Lòng bàn tay là loft siêu elip; mỗi ngón là ống có 3 vòng quanh khớp; nối bằng Boolean `EXACT`, gộp đỉnh sát, làm mềm 3 lượt **chỉ quanh đường nối**.
- Thử lần lượt nhiều khoảng gộp đỉnh và lấy khoảng đầu tiên cho lưới kín. Một giá trị cố định sẽ hở khi đổi số cạnh.
- Xương: cái 2 đốt, trỏ 2, giữa 2, áp út + út chung 2. Trọng số theo ngón gần nhất.

## Chân và giày

- Ống chân lệch ra sau trục để có bắp chân; ống chân nhìn nghiêng không thẳng đứng.
- Có xương gốc ngón chân: giày gập khi nhấc gót.

## Tóc

- Chỏm đầu + mái từng lọn + lọn thái dương + lọn trước vai + mảng sau + lọn đuôi. Lọn là ống tiết diện hình thấu kính, thuôn về ngọn.
- Chia hàng chỏm đầu dày ở đỉnh (số mũ khoảng 1,9). Chia đều theo chiều cao làm đỉnh đầu bị gãy góc.
- Điểm điều khiển lượn sóng nhẹ và nhiều vòng (20–24); ít vòng thì lọn thành hình zíc zắc, ngọn thành móc.
- **Chỏm mỏng rồi phủ lọn lên trên**, không để cả mảng nhẵn: mảng nhẵn nhìn ra mũ bảo hiểm. Khoảng 25 lọn: 5 mái, 3 mỗi bên, 8 sau, 5 trên đỉnh, và một lọn đặc trưng làm nên dáng.
- Lọn to, ít: gốc rộng khoảng 0,4 bán kính đầu, giữ bề rộng rồi mới bo ở ngọn theo `(1 − t^1,8)^0,6`. Thuôn đều từ gốc ra ngọn thì thành gai hoặc rơm.
- Chia 3–5 cụm chính cong khác nhau trước, rồi mới tách lọn phụ. Lọn đều bề rộng, đều hướng nhìn ra tấm rèm.
- Lọn hai bên hơi xoắn vào trong để ôm má; nhìn thẳng vẫn thấy một vành tóc sau phía trên mái. Lọn nằm dưới tối hơn một bậc.
- 5 chuỗi × 3 xương (sau trái, sau giữa, sau phải, trước trái, trước phải) + 1 xương mái.
- Bóng tóc lên mặt: bắn tia từ mặt về phía đèn, lưu ảnh 512², làm mờ rồi cắt ngưỡng trong shader để mép sắc mà không răng cưa.

## Trang phục

- Áo, tay áo, cổ, nơ, váy, giày là hàm riêng nhận lưới `Outfit_<tên>`; đổi màu và số là ra bộ mới.
- **Váy xòe:** 60% theo đùi ở gấu. **Váy ôm:** 74% theo đùi, chuyển trái–phải trong ±0,12, gấu ngang gối. Ít hơn thì đùi xuyên váy, nhiều hơn thì váy bị kéo quá cao.
- Dựng quần lót váy đạt mọi thế trước, rồi mới chỉnh dáng váy ngoài; luôn chừa khe giữa váy và đùi. Gấu vẫn nhọn khi ngồi xổm thì thêm chuỗi xương riêng cho váy thay vì tô lại trọng số đùi.
- Vạt gi-lê phải rộng hơn cạp váy tại cùng độ cao, nếu không váy nuốt mất vạt và để lại vệt cúc áo.
- Tay áo: giảm viền quanh khuỷu (nếp gập sinh chấm đen).

## Xuất

- Màu đỉnh RGBA, kênh A là độ dày viền. Thuộc tính `_SN` là pháp tuyến tô bóng, đã đổi sang trục y lên.
- `_SN` của mặt = hướng từ tâm đầu; của tóc = trộn 72% hướng từ tâm khối tóc. Nhờ vậy bóng là mảng lớn gọn, không gãy ở hàm và tai.
- Gán `value = 0` cho mọi shape key trước khi lưu và xuất: Blender 5.3 tạo shape key mới với giá trị 1, nên GLB mở ở nơi khác sẽ méo mặt.
- `export_morph=True`, `export_morph_normal=False`, `export_attributes=True`, tối đa 4 xương mỗi đỉnh.
