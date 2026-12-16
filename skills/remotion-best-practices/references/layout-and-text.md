# Layout & Typography trong Remotion (`IZUMI_STUDIO_RUST`)

## 1. Thiết kế khung hình video (không phải trang web)
- Mỗi cảnh tập trung 1 tiêu điểm chính; tránh nhồi nhét thừa chi tiết hoặc để trống quá lớn (`EXCESS_EMPTY_SPACE`).
- Cỡ chữ tối thiểu trên 1080p: **`>= 28px`** cho mọi nội dung đọc (cảnh báo `FONT_TOO_SMALL` nếu `< 28px`), tiêu đề chính `44–52px`, chữ Nhật trong thẻ `28–36px`.
- Tương phản màu chữ / nền đạt WCAG `>= 4.5:1` (đồ họa/gạch chân `>= 3.0:1`), lấy màu **duy nhất từ `C` trong `DESIGN.md` / `custom-kit`** (chi tiết ở Mục 5).

## 2. Vùng an toàn bắt buộc (`16:9` & `9:16`, đồng bộ với `coder/references/tsx-motion-and-safety.md`)
Luôn đọc `const { width, height } = useVideoConfig(); const isPortrait = height > width;`:
- **16:9 có sprite 2D hiện** (không gắn `hide_sprite = true`):
  - Khóa container vào đúng `safe_zone` `1320×752`: `paddingLeft: 60`, `paddingRight: 540`, `paddingTop: 36`, `paddingBottom: 292`.
  - Header thụt lề trái thêm `>= 170px` (tổng `>= 230px` từ mép trái) để né logo góc trên trái.
  - Bảo đảm không chạm `vn-sprite-right` (`x ≈ 1406`) hay hộp thoại phụ đề (`y ≈ 797`).
- **16:9 đã gắn `hide_sprite = true`**: được bỏ `paddingRight: 540`, nhưng **vẫn giữ `paddingBottom: 292`** nếu cảnh có hộp thoại/phụ đề ở đáy (và giữ thụt trái header `>= 230px` từ mép trái nếu có logo). Riêng layout `right_panel_640px` trên Blender shot: đặt bảng nội dung ở dải phải `width <= 640px`, giữ `paddingBottom: 292`, chừa trống nửa trái cho nhân vật Blender.
- **9:16 Shorts:** `paddingTop >= 204`, `paddingBottom >= 644`, `paddingRight >= 204`, `paddingLeft >= 40`.

## 3. Chống tràn cột, chống thẻ mồ côi & chống rớt ký tự đơn
- Mọi cột trong `flexDirection: "row"` bắt buộc có `minWidth: 0` và `overflowWrap: "break-word"`.
- **Chống rớt ký tự đơn tiếng Nhật (orphan wrap):** Bật `lineBreak: "strict"` (kết hợp cỡ chữ vừa phải `28–34px` cho văn bản dài trong thẻ) trên tiêu đề và khối chữ tiếng Nhật để tránh rớt lẻ 1 ký tự kana (như `い`, `の`, `に`) sang dòng mới.
- Với danh sách 4 lựa chọn (như câu trắc nghiệm 4 đáp án trong `Practice`) hoặc 4–8 thẻ: **ưu tiên CSS Grid** (`display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))"`) thay vì `flexWrap: "wrap"` để tránh tình trạng 3 thẻ hàng trên + 1 thẻ mồ côi hàng dưới. Nếu có đồng hồ đếm ngược đi kèm, giữ slot cố định (`flexShrink: 0`) bên cạnh grid để không gây giật chiều rộng.
- Chuỗi tiếng Nhật có `{furigana}` luôn render qua `<RubyText />` từ `custom-kit` (tránh đặt chữ số ASCII ngay trước `{kana}` trong dữ liệu vì parser không nhận, ví dụ dùng `第一{だいいち}` thay cho `第1{だいいち}`).

## 4. Đo & co chữ tự động (`@remotion/layout-utils`, CHỈ khi đã xác minh có trong `apps/intro/package.json`)
Khi code `custom_scenes/*.tsx` trên Cloud (không đọc được `package.json`), ưu tiên co chữ bằng bậc `fontSize` theo độ dài chuỗi thay vì tự ý import `@remotion/layout-utils`. Chỉ dùng `fitText`/`measureText` khi sửa trực tiếp `apps/intro` hoặc đã xác nhận gói có sẵn:

```tsx
import { fitText } from "@remotion/layout-utils";

const plainTitle = title.replace(/\{[^}]+\}/g, ""); // Strip {furigana} trước khi đo
const { fontSize } = fitText({
  text: plainTitle,
  withinWidth: 1100,
  fontFamily: "Noto Sans JP",
  fontWeight: "bold",
});
const clampedSize = Math.max(28, Math.min(fontSize, 52));
```

- Chỉ gọi `measureText` / `fitText` sau khi font đã nạp xong, dùng cùng `fontFamily`, `fontWeight`, `letterSpacing` với phần render, và luôn strip `{furigana}` trước khi đo.

## 5. Ràng Buộc Màu `DESIGN.md` (`1A + 2A`, Chống Nền Cam Chữ Đỏ)
Nguồn chân lý duy nhất là object `C` trong `apps/intro/src/lesson/theme.tsx` (`01_QUY-TAC/DESIGN.md` Mục 2.1):
- **Cấm cứng:** Không dùng nền cam/vàng ấm/hoàng hôn cho toàn cảnh hay thẻ lớn; không đặt chữ đỏ lên nền ấm; không tạo bảng HEX song song ngoài `C`.
- **Tách màu ngữ pháp vs lỗi sai (2A):** Highlight ngữ pháp chính (`EC-01` & `[[...]]`) dùng `C.navy` (`#1e3a8a`) trên `C.sky` (`#dbeafe`, 8.49:1 AAA) + gạch chân `C.navySoft` (`#1d4ed8`, 5.49:1); đỏ (`#b91c1c` trên `#fee2e2`, 5.30:1 AA + `×`) chỉ dùng cho lỗi sai (`EC-03`).
- **Ký hiệu phụ CUD & trần diện tích:** Pill ngữ nghĩa nóng (`EC-03`, `EC-05`) chiếm `<= 10%` diện tích `safe_zone` và luôn kèm `×` / `○` (hoặc `✓`) / `▲`. Mọi chữ có `<RubyText />` đè ảnh/mây sáng bắt buộc lót frosted card `rgba(248, 250, 252, 0.90)` + viền `C.pink` (`EC-06`). Chi tiết đầy đủ `EC-01..EC-08` (gồm cảnh tối `C.ink` và bảng phấn `C.chalk`) xem tại `01_QUY-TAC/DESIGN.md`.
