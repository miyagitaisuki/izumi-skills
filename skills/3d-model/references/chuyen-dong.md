# Chuyển động

Mọi tư thế là hàm thuần của thời gian `t` (giây), không giữ trạng thái giữa các khung: Remotion render khung nào trước cũng ra cùng kết quả. Tóc dùng lò xo thì tính lại từ 0 tới `t` với bước cố định 1/96 giây (dưới 1 ms mỗi khung ở clip 13,5 giây).

Quy ước: `world[xương]` là góc xoay so với thế nghỉ, tính trong khung nhân vật; `local[xương]` tính so với xương cha.

## Đi

- **Đặt chân theo danh sách cố định:** mỗi lần đặt có lúc chạm, lúc nhấc, vị trí thật trên sàn. Chân trụ không trượt vì vị trí là hằng số.
- Lăn bàn chân: chạm gót (ngửa 0,26 rad) → đặt phẳng trong 0,085 giây → nhấc gót 0,27 giây trước khi rời. Cổ chân tính từ điểm tựa (gót hoặc gốc ngón), không phải ngược lại.
- Chân bay: vòng ra ngoài 3–4 cm, nhấc 7 cm.
- **Hông tự hạ:** tính độ cao lớn nhất mà cả hai chân còn với tới (99% chiều dài chân) rồi lấy min mềm. Không có bước này thì chân sau bị kéo lê (đo được 0,32 m/s ở bản đầu, còn 0,008 sau khi sửa).
- Ngực xoay ngược hông, đầu hướng theo điểm nhìn nên gần như đứng yên, cẳng tay trễ 0,09 vòng.
- IK hai đoạn với hướng gối `pole` hơi mở ra ngoài.

## Tay

- Đặt cổ tay bằng IK, hướng bàn tay bằng hai trục (hướng ngón, phía lòng bàn tay). Chia nửa góc xoắn cổ tay cho cẳng tay.
- **Chuyển thế tay theo đường cong của cổ tay** qua một điểm trước ngực. Trộn thẳng góc xoay làm tay dang ngang cứng đờ giữa chừng.
- Vẫy: khuỷu dao động, bàn tay trễ 0,75 rad. Đặt tay ngang má, ngoài khối tóc và hoa cài.
- Ngón luôn hơi cong khi thả lỏng (0,28 / 0,36 / 0,46 rad từ trỏ tới út); không để ngón thẳng song song.

## Nhảy, xoay, đổi trang phục

- Nhún 0,3 giây → bật → xoay đủ 360° trong 0,62 giây → nén khi đáp → nảy nhẹ. Đổi trang phục ở giữa cú xoay, khi lưng hướng về máy quay.
- Sau khi xoay phải đưa góc bàn chân về [−π, π]; thiếu bước này đùi giật một khung khi đáp.
- Nén khi đáp nông (0,06) để váy không bị kéo cao.

## Mặt

- Chớp: đóng 0,067, giữ 0,033, mở 0,11 giây; mày hạ 0,22. Khoảng cách giữa các lần không đều, có lúc chớp đôi.
- Khẩu hình: danh sách `[bắt đầu, dài, âm]`, vào trước tiếng 0,05 giây; tổng trọng số miệng không vượt 1.
- Cười, nháy một mắt, chớp loại trừ nhau trên cùng một mắt.
- Mắt liếc trước, đầu quay sau.

## Thở và đứng

- Thở 3,4 giây một nhịp: ngực nở 1,6%, vai nhấc nhẹ. Dồn trọng tâm sang một chân bằng dời hông, nghiêng hông và nghiêng ngực ngược lại.

## Tóc

- 3 đốt mỗi chuỗi, tần số giảm và biên độ tăng về ngọn, cản 0,34. Lực vào: vận tốc người, tốc độ xoay đầu, gió, nhún.
- Bù nghiêng đầu để tóc vẫn rủ thẳng xuống; chặn góc để tóc không chui vào lưng, vai.

## Đo bằng số (script chạy vài giây)

Quét 48 mẫu/giây và in: tốc độ trượt của gót và gốc ngón khi đang chịu lực, phần chân bị với quá, gối nhỏ nhất/lớn nhất, điểm chân thấp nhất, xương xoay nhanh nhất kèm thời điểm, số giá trị lỗi. Bản 3: trượt 0,008 m/s; với quá 0; gối 9–73°; điểm thấp nhất 0; nhanh nhất 640°/s; lỗi 0.
