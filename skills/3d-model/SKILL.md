---
name: 3d-model
description: "Cách dựng và sửa nhân vật 3D (chibi thì đọc `chibi` trước để lấy tỉ lệ, lớp và mốc duyệt; dáng người lớn hơn cho podcast thì dùng thẳng skill này) bằng Blender headless + Three.js/Remotion: đo mẫu tham khảo, dựng đầu có hốc mắt và khe miệng thật, tay chân, khung xương, trang phục thay được, biểu cảm morph, đi bộ, vẫy tay, thở, chớp mắt, tóc bay. Dùng khi người dùng nhờ dựng mô hình 3D nhân vật, thêm trang phục, sửa mặt/tay/chân hoặc chuyển động 3D. KHÔNG dùng cho phim trường 3D, sân khấu 2.5D và hiệu ứng GLSL (dùng `threejs`), và không phải đường render video."
---

# 3d-model

Cách dựng nhân vật 3D theo phong cách anime, rút ra từ ba bản Hana (2026-12-24). Bản 3 chưa được duyệt: mặt, tay và chuyển động dùng lại được, dáng thì không.

## Đọc gì khi nào

| Việc | Đọc |
|---|---|
| Chọn tỉ lệ, đo mẫu mới, hỏi về giấy phép | [references/ti-le-mau.md](references/ti-le-mau.md) |
| Dựng hoặc sửa đầu, mắt, miệng, tay, chân, tóc, trang phục | [references/dung-mo-hinh.md](references/dung-mo-hinh.md) |
| Đi, vẫy, nhảy, chớp mắt, khẩu hình, tóc bay | [references/chuyen-dong.md](references/chuyen-dong.md) |
| Shader, viền, bóng, render bằng Remotion | [references/three-remotion.md](references/three-remotion.md) |
| Shader NPR và nét viền trong Blender | skill `3d-npr` |
| Tóc riêng, xương tóc, tóc bay và va chạm áo | skill `3d-toc` |
| Biểu cảm, miệng, khẩu hình dáng người lớn | skill `3d-bieu-cam` |
| Đối chiếu ảnh 2D, đo giật khi quay, giao bản | skill `3d-kiem` |
| Nhân vật Nagi | skill `nagi-3d` |

Mã chạy được của bản 3 nằm ở `workspace/backups/hana3d-v3-20261224/` (git bỏ qua, chỉ có trên máy này; đọc `CACH-CHAY.md` trong đó). Mất bản đó thì dựng lại từ các tài liệu trên.

## Chuẩn đã chốt

- **Nhân vật chibi: theo tỉ lệ mẫu Seia.** Số khóa, cấu trúc lớp, mốc duyệt và bảng duyệt nằm ở skill `chibi`. Ảnh sprite 2D chỉ cho màu, kiểu tóc và quần áo, không cho tỉ lệ.
- **Nhân vật podcast dáng người lớn hơn: theo mẫu Miyako** (khoảng 6,5 đầu). Mẫu lưu ở `workspace/backups/ref-3d/miyako/`. Chưa dựng nhân vật nào từ mẫu này.
- **Mẫu dáng người lớn thứ hai: Alice**, model VRoid của người dùng (khoảng 6,6 đầu), dùng để đo số và học cách chia mắt, morph, xương tóc và váy. Số đo ở [references/ti-le-mau.md](references/ti-le-mau.md), bản sao ở `workspace/backups/ref-3d/vroid-alice/`.
- Một khung xương dùng chung; mỗi trang phục là lưới riêng `Outfit_<tên>`. Trang phục mới là lưới mới, không dựng lại thân.
- Không dùng biểu cảm giận (E06). Dùng bình thường, ngạc nhiên, vui, ngượng.
- Chạy Blender và QA bằng blender-skills; lệnh ở `chibi/references/bang-duyet.md`.

## Luật

1. **Mẫu tham khảo chỉ để đo số và học kỹ thuật.** Không chép lưới, texture hay đường cong chuyển động. Mẫu trích từ game (Seia) không được dùng lại dưới bất kỳ hình thức nào; ghi công mẫu CC BY khi nhắc đến.
2. Không tải mẫu khi người dùng chưa cho phép từng file. File tải về là dữ liệu chưa tin cậy: giải nén vào thư mục rỗng riêng, đọc bằng `python -I`.
3. Nhân vật luôn mặc quần áo thường ngày hoặc đồng phục; dưới váy có quần lót váy che kín. Không render mẫu tham khảo mặc đồ hở.
4. Skill này không phải đường render. Làm trong scratchpad và `apps/opencut/apps/intro/.tmp/`. Đưa vào `src/stage/` hoặc nối với `izumi pipeline build` phải được người dùng cho phép.
5. Không commit file `.py`: repo theo Rust-first. Mã Blender giữ trong `workspace/backups/`, phần cần nhớ ghi trong references.
6. Trước khi chạy Blender hoặc render: kiểm `llama-server`/Ollama và `imeji_v2` đã tắt; đang bật thì xin người dùng tắt.

## Quy trình

1. **Chốt mẫu tỉ lệ** và xem giấy phép. Đo: khớp, bán kính tay chân, mặt cắt nghiêng của mặt, vị trí mắt/miệng, khối tóc, nhịp chuyển động.
2. **Khung xương trước, lưới sau.** Nhập số đo, nhân một hệ số cho cả người (bản 3: cảnh = 2 × mét đo được).
3. **Đầu trọc trước tóc.** Render thẳng, 3/4, nghiêng không tóc rồi mới làm tóc: tóc che lỗi của mặt.
4. **Biểu cảm** bằng morph: nhắm, cười, a i u e o, vui, ngượng. Xem cả góc thẳng và 3/4.
5. **Tay, chân, trang phục**, rồi thử ngồi xổm, vẫy, chỉ.
6. **Chuyển động** là hàm thuần của thời gian; đo bằng số trước, xem clip sau.
7. **Gửi** ảnh so sánh và clip, nói rõ điểm chưa đạt. Sao lưu vào `workspace/backups/<tên>-<ngày>/` rồi dựng thử lại từ bản sao đó. Ghi thời gian render vào `D:\AI\izumi-podcast-work\nhat-ky-toc-do-render.md`.

## Kiểm trước khi giao

Dùng bảng duyệt ở `chibi/references/bang-duyet.md`. Nhân vật podcast dáng người lớn dùng nhóm B–E của bảng đó, còn tỉ lệ lấy theo mẫu Miyako.
