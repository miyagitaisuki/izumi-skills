---
name: 3d-kiem
description: "Kiểm và đối chiếu nhân vật 3D trước khi gửi duyệt: so với ảnh 2D, xem đủ góc và hướng đèn, đo cú nhảy hình khi quay, soi khung clip, dựng lại từ bản sao lưu. Dùng khi hỏi 'có giống ảnh không', 'sao quay bị giật', hoặc trước khi giao một bản 3D. KHÔNG dùng để chấm video bài giảng (izumi gate)."
---

# 3d-kiem

Script nằm trong `kiem/` và `scripts/` của bản sao Nagi mới nhất (skill `nagi-3d`).

## Bộ kiểm

| Việc | Lệnh | Đạt |
|---|---|---|
| So mặt trước với hình 2D | `scripts/xem.sh <tên>` | Không tụt ngoài ý muốn so với bản trước |
| Đủ góc | `scripts/v.sh`: 0, 4, 8, 15, 30, 60, 90, −60, sau, trên, dưới cằm | Xem bằng mắt |
| 4 hướng đèn | góc kèm `@CD @T45 @P45 @NG` | Bóng mặt sạch |
| Dáng giơ tay | tư thế `talk` | Tóc không lẫn vào áo |
| Biểu cảm | `kiem/bc.sh` ở 0° và 30° | Xem bằng mắt |
| Chớp mắt từng mức | `kiem/bc.sh "0,30" "thuong,n15,n30,nua,n70,n90,nham" 1.27 .13 400` | Mí không thủng, không lòi tròng ở mức giữa |
| Đầu trọc | `kiem/xemtroc.sh` | Không thủng |
| Cú nhảy khi quay | `kiem/doxoay.sh -8 0.5 33 <thư mục> nagi_moi` | Tỉ lệ mỗi bước gần 1 |
| Tóc nảy | dòng `NAY` khi chạy `dien.py -- x 0 1 --tinh` | Không chùm nào giật trội hẳn |
| Clip | `kiem/clip.sh`, so từng khung liền nhau | Không có khung nhảy đơn lẻ |
| Tam giác | `scripts/dem.sh` | Ghi lại |

## Công cụ soi

Nằm ở `workspace/backups/cong-cu-3d/` (git bỏ qua, chỉ có trên máy này; nguồn và giấy phép ở `DOC-TRUOC.md`). Chỉ đọc `.blend`, không lưu. Ba lệnh đầu chạy trong Blender: `blender -b --factory-startup <file>.blend --python-exit-code 5 --python <script> -- <tham số>`.

| Cần biết | Lệnh |
|---|---|
| Lọn nào ở đâu, hở chỗ nào | `soi_toc.py -- lon 0,45,90 <tiền tố ảnh>` (mỗi lọn một màu); `vung` là mỗi nhóm một màu |
| Nét do hình khối hay do vật liệu | `soi_toc.py -- net 0,45 <tiền tố ảnh> 1.27 .40 700`: nét có ở đây là do lưới, không có là do bóng, viền hoặc vệt sáng |
| Hai phần có đâm nhau không | `va_cham.py -- "Hair_*:Outfit_office_blazer;Hair_bow_*:Hair_tail" .5 - 1.36`; số cuối là độ cao bỏ qua phía trên, vì chân lọn chôn trong đầu là chủ ý |
| Một nét lệch ảnh gốc bao nhiêu | `python -I -X utf8 chong_net.py net.json model.png ra.png do.json` (Python thường, cần ffmpeg); mẫu file ở `vi-du/` |

Cách so một nét:

1. Ảnh gốc và ảnh model cùng góc, cùng biểu cảm. Vẽ nét **từ ảnh gốc**, theo chiều gốc đến ngọn; đoạn bị che thì ngắt, không đoán.
2. Điểm neo là chỗ không đổi trong lần sửa này (sửa mái thì neo hai đồng tử và chấm mũi). Neo lệch gần bằng độ lệch đang đo thì kết quả không dùng được.
3. Cả bộ nét chỉ dời, xoay, phóng đều một lần. Không dời riêng từng nét cho khớp. Bản sau dùng lại đúng file nét đó.
4. Sửa ở đoạn **bắt đầu** lệch, không sửa ở ngọn.
5. Đo thêm điểm khe mở, chỗ lộ da và ngọn lọn, rồi xem lại ảnh màu cả đầu và một góc nghiêng.

## Bài học

- **Độ khác màu cả ảnh không nói lên hình dáng.** Bản v14 đầu tiên nhìn bảng so sánh thấy ổn, đo nét mới lộ khe trán bên phải mở cao hơn ảnh gốc 36% khoảng cách hai mắt.
- `va_cham.py` ghi `[B ho]` khi lưới không kín (áo, mặt): số chỉ để tìm chỗ nghi, phải xem lại bằng mắt. Không cắt nhau không có nghĩa là hết xuyên khi cử động: thử cả khung nguy hiểm nhất.
- Nhiều ảnh mẫu mâu thuẫn nhau thì tìm một khối hợp với tất cả trước, không nắn theo từng góc. Mỗi góc chỉ nhận một ảnh làm chuẩn.

- **Ảnh tĩnh đẹp không chứng minh clip đẹp.** Tóc giật chỉ lộ khi đo hai khung liền nhau. Bản 7 có bước đổi gấp 2,9 lần các bước cạnh nó.
- Dáng nghiêng (mũi, sống mũi) phải chồng viền lên ảnh mẫu cùng góc, không đoán bằng mắt.
- Kiểm lại tên file đang đo: từng báo số của một file `.blend` cũ.
- So với bản trước ở **cùng góc, cùng khung, cùng cỡ**. Ghép trước/sau cạnh nhau để gửi.
- Lưu bản đang chạy tốt trước khi thử hướng mới; hướng mới xấu hơn thì trả lại và ghi lý do.

## Chạy nhanh

- Mỗi góc một tiến trình Blender, chạy song song (6 là ổn). Mở nhiều cùng lúc có lần sập ở `nvoglv64.dll`: chạy lại phần lỗi.
- Trước khi chạy: `llama-server`/Ollama và `imeji_v2` phải tắt.
- Ghi thời gian render clip vào `D:\AI\izumi-podcast-work\nhat-ky-toc-do-render.md`.

## Giao

1. Sao lưu `workspace/backups/<tên>-v<N>-<ngày>/`: blend, scripts, dữ liệu, ảnh, `CACH-CHAY.md`.
2. Dựng lại từ bản sao trong thư mục trống, so từng điểm ảnh: số điểm khác nhau phải bằng 0.
3. Báo cả lỗi còn lại và mục chưa kiểm. Đạt số không thay được người dùng duyệt.
