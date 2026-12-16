---
name: izumi-sprite-generator
description: "Sinh bộ ảnh sprite PNG nửa thân (biểu cảm, cử chỉ tay, trang phục) trên nền trắng #FFFFFF cho nhân vật chibi Izumi dùng trong video visual novel. Sử dụng khi người dùng yêu cầu tạo sprite nhân vật Izumi, sinh tổ hợp biểu cảm/cử chỉ/trang phục, viết prompt tạo ảnh nhân vật theo brief chuẩn, hoặc xử lý tách lớp body/outfit và kiểm toán chất lượng alpha từ ảnh tham chiếu."
---
# Izumi Sprite Generator

Skill chuẩn hóa quy trình sinh ảnh sprite nửa thân (từ thắt lưng trở lên) trên **nền trắng thuần `#FFFFFF`** cho nhân vật chibi Izumi, đảm bảo đồng nhất nhận diện nhân vật từ ảnh gốc, tách được lớp trang phục và đạt chuẩn kiểm toán alpha của IMEJI.

## Khi nào sử dụng
- Người dùng yêu cầu tạo ảnh sprite, biểu cảm, cử chỉ tay hoặc trang phục mới cho nhân vật Izumi.
- Người dùng muốn tạo prompt chuẩn để sinh ảnh sprite từ ảnh tham chiếu (`assets/anchor-7.png`).
- Người dùng cần hướng dẫn hoặc quy trình hậu xử lý, đặt tên file, tách nền trắng, tách lớp `body` / `outfit` và chạy kiểm toán chất lượng sprite (`imeji.audit_sprites`).

## 1. Ảnh tham chiếu (Identity Anchor)
- **Anchor chính:** `assets/anchor-7.png` (nhân vật chibi tóc nâu ngang vai gợn sóng, mắt nâu to, mặc đồng phục blazer xanh navy, cà vạt xanh sọc, ôm sách đỏ).
- **Quy tắc bắt buộc:** Mọi lần sinh ảnh đều phải đính kèm ảnh tham chiếu `assets/anchor-7.png` để giữ nguyên khuôn mặt, kiểu tóc, màu mắt và tỉ lệ đầu. Không sinh ảnh chỉ từ văn bản thuần túy.
- Lưu ý: Dù ảnh gốc có nền đen, toàn bộ ảnh đầu ra mới bắt buộc dùng **nền trắng thuần `#FFFFFF`** để dễ tách nền và không bị ám viền tối lên tóc nâu.

## 2. Thông số kỹ thuật & Bố cục
- **Kích thước canvas:** 1024 x 1024 px (không bao giờ cắt phóng từ sprite sheet JPEG phân giải thấp).
- **Nền:** Nền trắng đặc thuần nhất (`#FFFFFF`), không họa tiết, không đổ bóng nền.
- **Đường cắt (Crop line):** Cắt ngang tại thắt lưng (`y = 700 px` tính từ đỉnh canvas sau khi chuẩn hóa). Tuyệt đối không để lộ chân hoặc phần váy dưới thắt lưng.
- **Tỉ lệ nhân vật:** Chiếm khoảng 60% đến 65% chiều cao khung tính từ đỉnh tóc tới đường cắt thắt lưng; đầu hơi lệch lên trên, căn giữa theo trục dọc, giữ đúng tỉ lệ đầu so với thân như ảnh anchor.
- **Định dạng xuất cuối cùng:** PNG RGBA không nén mất dữ liệu (hoặc WebP lossless khi tối ưu dung lượng).

## 3. Hệ thống mã hóa tổ hợp (O × E × G)

Đặt tên file theo chuẩn `{O}_{E}_{G}.png` (ví dụ: `O01_E04_G02.png`) và lưu ánh xạ vào `manifest.json`.

### Danh sách Biểu cảm (E)
| Mã | Tên tiếng Anh | Mô tả chi tiết đưa vào prompt |
|---|---|---|
| E01 | neutral | neutral calm expression, closed mouth |
| E02 | smile | gentle cute cat-like smile (ω mouth), soft eyes |
| E03 | happy | bright cheerful open-mouth smile, sparkling eyes |
| E04 | angry | angry expression with furrowed brows, sharp eyes, pursed lips |
| E05 | sad | sad expression with drooping eyebrows, teary downcast eyes |
| E06 | shy | shy blushing cheeks, averted eyes, embarrassed small smile |
| E07 | surprised | surprised expression, wide open eyes, small round open mouth |
| E08 | worried | worried expression, slightly knitted brows, uneasy frown |
| E09 | thinking | thoughtful expression, eyes looking upward, slightly pursed lips |
| E10 | wink | playful wink with one eye closed, cheerful smile |

### Danh sách Cử chỉ tay (G)
| Mã | Tên tiếng Anh | Mô tả chi tiết đưa vào prompt |
|---|---|---|
| G01 | hands at sides | both arms relaxed naturally at sides |
| G02 | arms crossed | arms crossed firmly in front of chest |
| G03 | wave | one hand raised up waving cheerfully |
| G04 | hug book | holding a red hardcover book close to chest with both arms |
| G05 | hold book | holding a red hardcover book on one side with one arm |
| G06 | point up | raising one hand with index finger pointing upward |
| G07 | point side | extending one arm pointing to the side |
| G08 | thumbs up | giving an encouraging thumbs up gesture |
| G09 | hand on chest | placing one open hand gently over chest |
| G10 | shrug | both hands open outward in a light shrug gesture |
| G11 | clap | clapping both hands together in front of chest |

### Danh sách Trang phục (O)
| Mã | Tên trang phục | Mô tả chi tiết đưa vào prompt |
|---|---|---|
| O01 | uniform_navy | navy blue blazer uniform, white collared shirt, striped blue tie |
| O02 | uniform_grey | charcoal grey blazer uniform, white collared shirt, striped blue tie |
| O03 | casual_white | crisp white button-up collared shirt without blazer |

## 4. Quy trình sinh ảnh & Mẫu Prompt chuẩn

Khi người dùng yêu cầu sinh một hoặc nhiều sprite:
1. Xác định mã tổ hợp `O`, `E`, `G` tương ứng từ bảng trên.
2. Đính kèm ảnh tham chiếu `assets/anchor-7.png` cùng prompt tiếng Anh theo đúng cấu trúc sau:

```text
Same chibi anime girl as the reference image: same face, same brown wavy shoulder-length hair, same big brown eyes, same proportions and head size.
Upper body only, cropped cleanly at the waist. No legs or lower skirt visible.
Expression: {MÔ_TẢ_E}.
Hand gesture: {MÔ_TẢ_G}.
Outfit: {MÔ_TẢ_O}.
Flat clean anime style, soft cel-shaded colors, thin dark-brown outline, solid pure white background (#FFFFFF), centered composition, same scale as reference.
```

**Negative prompt (nếu công cụ hỗ trợ):**
`black background, dark background, grey background, gradient background, shadows on background, legs, feet, full body, text, watermark, extra fingers, fused fingers, distorted hands, different hair, different face, cropped head`

## 5. Phân lớp, Hậu xử lý & Kiểm toán Alpha (IMEJI Pipeline)
- **Tách lớp trang phục:** Sinh ảnh đầy đủ với đồng phục `O01` trên nền trắng `#FFFFFF`, sau đó tách lớp `outfit` (vùng áo khoác, sơ mi, cà vạt) bằng ngưỡng màu; phần còn lại (tóc, mặt, cổ, bàn tay) giữ làm lớp `body` dùng chung.
- **Chuẩn hóa & làm sạch kênh alpha (`services/imeji/imeji/alpha_clean.py`):**
  1. Xóa nền trắng `#FFFFFF` thành kênh trong suốt RGBA, sau đó chạy `clean_sprite_alpha(img, despill_green=False)` (3 bước: `despeckle_alpha` → `decontaminate_edges` bảo vệ vùng trắng nội bộ/áo trắng → `despeckle_alpha` vòng 2) để triệt tiêu đốm rời và viền trắng/răng cưa quanh tóc nâu.
  2. Căn chỉnh vị trí đầu khớp với anchor và cắt ngang tại `y = 700 px`.
  3. Lưu vào thư mục `sprites/` theo định dạng `{O}_{E}_{G}.png` kèm file `manifest.json` ghi lại mã và prompt đã dùng.
  4. Chạy kiểm toán tự động trước khi đưa vào `public/` của Remotion (theo quy chuẩn Drive `01_QUY-TAC/QUY-CHUAN-KIEM-TOAN-VA-LAM-SACH-SPRITE.md`):
     ```powershell
     $env:PYTHONPATH = "services\imeji"
     python -m imeji.audit_sprites --roots <thư_mục_sprite> --mode audit
     ```

## 6. Danh sách kiểm tra chất lượng (Checklist bắt buộc)
- Nền ảnh sinh ra là trắng thuần `#FFFFFF` (không giữ nền đen như ảnh anchor gốc).
- Khuôn mặt, tóc nâu gợn sóng và tỉ lệ đầu khớp hoàn toàn với `assets/anchor-7.png`.
- Bố cục nửa thân cắt ngang thắt lưng, không thấy chân, không bị mất chỏm đầu.
- Bàn tay đủ 5 ngón tự nhiên, không biến dạng, mép áo tách bạch với phần da tay/cổ.
- **Đạt chuẩn `imeji.audit_sprites` (profile `vn_sprite`):** `min(width, height) >= 512 px`, `0.01 <= opaque_ratio <= 0.96`, `stray_islands == 0`, `white_fringe_ratio <= 0.008`, `low_alpha_ratio <= 0.015`.
