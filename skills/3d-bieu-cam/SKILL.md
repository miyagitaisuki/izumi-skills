---
name: 3d-bieu-cam
description: "Biểu cảm và khẩu hình cho nhân vật 3D anime: mắt, mí, mày, môi thật có răng và lưỡi, má hồng, khẩu hình a i u e o, chớp mắt, cảnh diễn thử. Dùng khi thêm hoặc sửa biểu cảm, miệng, mắt, lời thoại của nhân vật 3D. KHÔNG dùng cho sprite 2D (dùng `kho-asset`)."
---

# 3d-bieu-cam

Mã mẫu trong bản sao Nagi mới nhất (skill `nagi-3d`): `bieucam.py`, `bc.py` (bảng biểu cảm), `bieu_cam.py` (render bảng), `dien.py` (cảnh diễn).

## Cấu trúc

- Mọi kênh là khóa hình trên `Face`; mí, mày, răng, lưỡi, nét viền theo bằng driver. Chỉ đặt giá trị ở một nơi.
- Kênh: `Fcl_EYE_*` (nhắm và cười có bản `_L`, `_R`), `Fcl_MTH_A/I/U/E/O/Joy/Fun/Sorrow/Surprised`, `Fcl_BRW_*`, `Nhin_trai/phai/xuong/len`, `Ma_do`.
- Mắt là lớp vẽ chiếu lên mặt cong trơn; nhìn và mở to là biến hình của lớp này. Mí và nét mi là lưới riêng.
- Miệng có vành môi nối liền mặt, khoang miệng, hai hàm răng, lưỡi. Mở miệng thì cằm hạ theo.
- Mỗi biểu cảm là một bộ khóa trong bảng, dễ trộn theo thời gian.

## Luật

- **Không có biểu cảm giận.** Dùng bình thường, cười, vui, ngạc nhiên, ngượng.
- Nhắm (mi cong xuống) và cười (mi cong lên) là hai đích khác nhau; không bật cùng lúc trên một mắt.
- Mắt liếc trước, đầu quay sau. Khoảng cách giữa các lần chớp không đều.
- Nhìn thẳng, nét mũi là chấm nhỏ; sống mũi khi nghiêng phải so với ảnh mẫu.

## Kiểm

Bảng 10 ô (thường, cười, vui, ngạc nhiên, ngượng, nhắm, a, i, u, o) ở 0° và 30°, thêm gần 90° khi sửa môi hoặc mũi: `bash kiem/bc.sh "0,30" "thuong,cuoi,vui,ngac,nguong,nham,a,i,u,o" 1.255 .19 400`. Góc ngăn bằng dấu phẩy.

Sửa mắt, mí hoặc mày thì xem thêm 7 mức chớp mắt (lệnh ở `3d-kiem`): nhắm hẳn và mở hẳn đều đẹp vẫn có thể thủng ở giữa. Hàm trên đứng yên theo đầu, hàm dưới đi theo cằm.

Viền da phải chạy liền qua môi khi nhìn nghiêng, nhưng tắt ở khóe miệng, nếu không sẽ lòi nét như râu.

Chỗ hay hỏng: khóe miệng khi gần nghiêng, nét môi hở gần 90°, bóng mặt rách sau khi đổi hình quanh miệng (tính lại tọa độ bóng mặt).
