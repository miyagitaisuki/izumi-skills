---
name: san-khau-25d
description: "Thêm hoặc sửa phim trường 2.5D (preset JSON của Stage25DCanvas) và prop .glb: nền, lớp nhân vật, đồ vật 3D, bóng tiếp xúc, góc máy. Dùng khi người dùng nhờ làm preset sân khấu, bối cảnh mới hoặc thêm đồ vật 3D vào cảnh 2.5D. KHÔNG dùng cho shader GLSL (dùng `threejs`), phòng 3D đầy đủ (đọc docs/HANDOFF_PHIM-TRUONG-3D.md) hay nhân vật 3D."
---

# san-khau-25d

Danh sách preset, góc máy và prop hợp lệ: `director/references/assets-and-presets.md` mục 1–2. File này chỉ nói cách thêm mới.

## Thêm preset

1. Chép `src/stage/presets/ramen_shop_set.json`. Mỗi preset phải có **ảnh nền riêng**, không trùng preset khác (test chặn).
2. Khai báo trong `presets.json`: `name`, `title`, `safe_zone`, `mood_packs`, `duration`, `camera_preset`, `template`; nối trong `stage25d-presets.ts`.
3. Sửa số lượng ở `stage25d-presets.test.ts`, bảng preset trong skill `director`.
4. Góc máy chỉ nhận: `dolly_in`, `low_angle`, `top_down`, `dutch_tilt`, `whip_pan`, `dolly_zoom`.

## Thêm prop `.glb`

- Dựng bằng Blender, đặt vào `public/stage-props/` (git bỏ qua). `Stage25DCanvas` tự đưa cạnh dài nhất về 1 và tâm về gốc.
- Thêm khóa vào `STAGE_PROP_GLBS`. Tên không có trong bảng sẽ bị vẽ thành cái cốc (`mug`) mà không báo lỗi.
- `contactShadow` 0–1 cho bóng dưới đáy; thiếu nó đồ vật trông lơ lửng.
- Nạp file phải giữ khung bằng `delayRender`, nếu không khung đầu bị trống.
- Đăng ký và đẩy lên Drive theo skill `kho-asset`. Bảy file `.glb` từng mất vì chỉ nằm trên máy.

## Luật hình

- Nền đã vẽ sẵn bàn hoặc đồ vật thì để `"props": []`.
- Cảnh đủ người dùng sprite toàn thân; `hana_uniform` là nửa người, chỉ hợp góc trung và cận.
- Podcast: máy đứng yên, mép bàn ngang rốn, không dùng biểu cảm giận.
- Tất định: cấm `useFrame`, `Math.random`, `Date.now`. Không thêm thư viện npm.

## Kiểm

Render một khung đầu, một khung giữa của từng preset và xem bằng mắt: phối cảnh, bóng, vật che mặt, vùng phụ đề. Rồi `bunx tsc --noEmit`, `bun test src/stage`, `izumi catalog sync --check --tracked-only`.
