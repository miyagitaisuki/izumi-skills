---
name: nagi-3d
description: "Nhân vật Nagi 3D dáng người lớn cho podcast: thiết kế, quyết định đã chốt, chuỗi dựng lại, bản sao lưu và giấy phép. Dùng khi mở, sửa, dựng lại hoặc diễn Nagi 3D. KHÔNG dùng cho chibi (dùng `chibi`) hay sprite Nagi 2D."
---

# nagi-3d

## Bản nào đang dùng

Các bản nằm ở `workspace/backups/nagi3d-v<N>-20261224/` (git bỏ qua, chỉ có trên máy này). Lấy số lớn nhất **có `CACH-CHAY.md`**; thư mục chưa có file này là bản đang làm dở. File đó ghi trạng thái duyệt, lệnh dựng và lỗi còn lại, và thắng skill này khi trái nhau.

Tính đến 2026-12-24: mới nhất là bản 11 (đã gửi, **chưa được duyệt**); bản 10 đã duyệt. Việc còn lại: `docs/HANDOFF_NAGI-3D.md`.

## Thiết kế

Tóc vàng dài **nửa buộc** (không phải buộc đuôi ngựa hết), mái mềm, lộ tai, một lọn dài trước tai; nơ đỏ sẫm to có đuôi nơ; mắt xanh; blazer nâu nhạt, sơ mi trắng, dây thẻ navy, chân váy bút chì navy ngang gối, tất đen, giày navy gót thấp; khoảng 6 đầu.

Mẫu ở `workspace/backups/ref-3d/nagi/`: `nagi_toan-than.png` (mặt trước), `nagi_xoay-360_ban2.mp4` (tóc các góc), `nagi_dau-troc_xoay-360.mp4`, `nagi_toc-rieng_3goc.png`, `nagi_nghieng-90.jpg`.

## Đã chốt với người dùng

- Đầu và tóc là hai mô hình riêng.
- Shader theo 7 luật của skill `3d-npr`.
- **Một kiểu tóc cho mọi góc**, chấp nhận không giống hẳn ảnh 2D (chốt sau bản 8; các bản từ 8 trở về trước còn hai kiểu).
- Môi có răng và lưỡi 3D; không có biểu cảm giận.
- Tay được phép xuyên qua lọn tóc: không làm va chạm tóc với bàn tay.
- Sau này đổi được trang phục.

## Dựng lại

Theo mục "Dựng lại" trong `CACH-CHAY.md`. Đổi đường dẫn `S` cũ trong `scripts/*.sh` và `kiem/*.sh` trước khi chạy. Làm trong scratchpad, không làm trong thư mục sao lưu. Đổi `n5.py`, `bieucam.py`, `co_ao.py` thì chạy bước cuối (`kiem/dung.sh`, khoảng 30 giây); đổi `npr.py` thì chạy cả chuỗi (`kiem/het.sh`, khoảng 1 phút).

## Skill theo phần

Vật liệu và viền: `3d-npr`. Tóc: `3d-toc`. Mặt và miệng: `3d-bieu-cam`. Kiểm và giao: `3d-kiem`.

## Giấy phép và giới hạn

- Thân nền: "【Anime Character】Janna" của alex94i60 (https://sketchfab.com/3d-models/675f02504f0848baba20bd125b7863a7), CC BY 4.0: phải ghi công. Metadata VRM lại ghi `OnlyAuthor`, `Redistribution_Prohibited`: **hỏi tác giả trước khi đăng công khai**.
- Mẫu trích từ game chỉ để đo và học. Không tải hình Nagi lên dịch vụ ngoài khi chưa được phép.
- Luôn mặc đủ quần áo khi render.
- `E:\rig` là của người dùng: không ghi, không xóa ở đó.
- Chưa được phép đưa vào `src/stage/` hay `izumi pipeline build`. Chưa xuất GLB.
