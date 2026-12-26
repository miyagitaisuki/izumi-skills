# Hiển thị bằng Three.js trong Remotion

Three r180, `@remotion/three` 4.0.540. Mỗi lớp một `ShaderMaterial`: Body, Face, Hair, EyeMouth, EyeWhite, Iris, Eyebrow, Accessory. Đặt trong `apps/opencut/apps/intro/.tmp/` (git bỏ qua) với `index3.tsx` riêng; không sửa `src/` khi chưa được phép.

## Morph trong ShaderMaterial

- Thêm `#include <morphtarget_pars_vertex>` và `#include <morphtarget_vertex>` (sau `begin_vertex`, trước `skinning_vertex`). `USE_MORPHTARGETS` tự bật khi hình có morph.
- Lưới viền là `SkinnedMesh` thứ hai dùng chung `geometry`, `skeleton` và **chung mảng** `morphTargetInfluences`, nếu không viền đứng yên khi mặt cử động.

## Tô bóng

- Hai tông với ngưỡng mềm hẹp (0,016–0,022), dùng `_SN` thay pháp tuyến thật. Màu bóng nhân riêng từng lớp: da ngả cam hồng, tóc ngả tím.
- Má hồng, nét má, chấm mũi vẽ trong shader theo vị trí trên mặt sau biến hình: luôn sắc, không cần texture.
- Vệt sáng tóc là texture có răng, dời nhẹ theo góc nhìn.
- Texture còn lại: tóc và tròng mắt. glTF lật V: `vUv = vec2(uv.x, 1.0 - uv.y)`.

## Mắt nhìn đúng ở góc nghiêng

Tròng nằm sâu trong hốc nên ở góc gần nghiêng bị khuất, chỉ còn lòng trắng. Cách xử lý: tính vị trí trên màn hình từ điểm đã đẩy ra ngang mặt da (0,0095 theo pháp tuyến mảng mắt), nhưng giữ độ sâu của vị trí thật:

```glsl
vec3 rec = transformed;                       // vị trí thật trong hốc
transformed += normalize(vec3(sign(position.x) * 0.39, 0.0, 0.92)) * 0.0095;
// ... skinning, gl_Position = projection * view * wp
// rồi skinning lại từ rec, lấy r = projection * view * wp_rec
gl_Position.z = r.z / r.w * gl_Position.w;    // mi vẫn che đúng
```

Mày hiện qua mái cùng một ý: kéo độ sâu về phía máy quay 0,10, giảm dần khi mặt quay đi; vẽ sau cùng, trong suốt 85%.

## Viền

- Vỏ lật mặt (`BackSide`), dày theo kênh A của màu đỉnh, co giãn theo khoảng cách máy quay, đẩy sâu thêm 0,0012 để không lấn nét trong.
- Màu viền trộn từ màu mặt, không dùng đen thuần.

## Render

- Đóng gói một lần, chụp nhiều khung: `node run3.mjs <ra> turn@0 expr@0 ...`; `CLIP=1` xuất mp4. Ảnh kiểm và clip chạy song song được.
- 324 khung 1080p khoảng 20 giây với 3 tab.
- Các tấm kiểm: `turn` (xoay vòng), `head` (0 = trọc, 1 = có tóc), `expr` (0 = thẳng, 1 = 3/4), `hands`, `walk`, `squat`, `raise`.
