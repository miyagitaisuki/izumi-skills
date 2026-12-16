# Blender Lighting, Camera Framing & EEVEE Lookdev Reference

Tài liệu tham chiếu kỹ thuật dựng ánh sáng, canh khung hình và lookdev cho sân khấu 3D Blender (`.blend`) trong `IZUMI_STUDIO_RUST`. Đây là SSOT cho các thông số chiếu sáng & camera Blender (được dẫn chiếu chéo từ `visual-render-qc`).

## Nguồn tham khảo (`Sources` — 100% MIT)
- [EL4CTEO/blender-skills (MIT)](https://github.com/EL4CTEO/blender-skills):
  - `skills/blender-lighting-lookdev/SKILL.md`
  - `skills/blender-camera-framing/SKILL.md`
  - `skills/blender-rendering/SKILL.md`
  - `skills/blender-compositing/SKILL.md`
- [MAX-786/claude-3d-harness (MIT)](https://github.com/MAX-786/claude-3d-harness):
  - `library/cc/blender-lighting/SKILL.md`

---

## 1. Chiếu sáng chủ động theo chủ thể (Subject-Aware Lighting)
*(Từ `MAX-786/claude-3d-harness` & `EL4CTEO/blender-skills`)*

- **Cấm hardcode góc xoay đèn cố định ở gốc tọa độ `(0,0,0)`** cho mọi vật thể kích thước khác nhau. Luôn viết helper tự tính tâm bounding-box thực tế của nhóm mesh mục tiêu (từ `obj.matrix_world @ Vector(corner)` trên `obj.bound_box` hoặc evaluated mesh — đây là helper tự viết, không phải hàm có sẵn của `bpy`), sau đó hướng đèn thẳng vào tâm bằng quaternion track:
  ```python
  direction = (target_pos - light_obj.location).normalized()
  light_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
  ```
- **Công thức đèn theo mục tiêu cảnh:**
  - **Nhân vật (Character / Talkshow):** Dùng *broad soft key* (trên cao, lệch một bên) + *gentle fill* + *hair separation (rim/backlight hẹp)* + *eye catchlight*. **Tránh đặt thêm đèn chính diện rộng thứ 2** vì sẽ xóa mất đường viền tách nhân vật khỏi nền.
  - **Ngoại cảnh (Exterior — ví dụ `sunny_city_park.blend`):** Canh đồng hướng giữa đèn `Sun` và bầu trời `Sky Texture`. Trong **Blender 4.x/5.x**, **tắt `sun_disc`** trên Nishita Sky khi đã có đèn `Sun` riêng để tránh bóng đổ kép (doubled shadows) hoặc cháy tương phản.
  - **Nội thất (Interior):** Bắt đầu từ cửa sổ và nguồn sáng thực tế (practical lights), bổ sung ánh sáng bật gián tiếp (indirect bounce) có kiểm soát; kiểm tra contact shadow ở chân đồ vật và độ ám màu (color spill) ở cùng mức exposure.
- **Kích thước nguồn phát:** Area light càng lớn và gần chủ thể thì bóng càng mềm và vệt sáng phản xạ càng rộng. Không quy đồng công suất điện (W) của bóng đèn dân dụng với năng lượng bức xạ phát ra trong Blender.

## 2. Camera Framing & Safe Area
*(Từ `EL4CTEO/blender-skills/blender-camera-framing`)*

- **Chốt tỷ lệ khung hình (`16:9` hoặc `9:16`) TRƯỚC khi canh camera.**
- **Tiêu cự (Focal length):** Bắt đầu quanh **`50–85 mm`** cho góc nhìn tự nhiên không méo khối; tiêu cự ngắn quá gần sẽ làm phồng mép gần, tiêu cự dài hơn + lùi xa sẽ nén phối cảnh phẳng hơn (hợp với phong cách anime).
- **Vùng an toàn (`Safe Area L B R T`):** Luôn chừa tối thiểu `5%` mỗi cạnh; với khung dọc `1080×1920` (9:16) cần chừa vùng phụ đề/UI phía dưới (ví dụ `B = 0.10`). Khi có khu vực bảng chữ bên trái (`dockLeft`), canh biên an toàn cho chủ thể sang nửa phải để không bị che.
- **Chống `underfilled`:** Kiểm tra tỷ lệ phủ tối thiểu (`min-fill`) của chủ thể trong safe area trên suốt chuỗi frame chuyển động; luôn render kiểm tra các khung **`tightest_frames`** (khung chủ thể tiến sát mép nhất) cộng khung đầu và khung cuối.

## 3. EEVEE Lookdev & Render Proof
*(Từ `EL4CTEO/blender-skills/blender-rendering` & `blender-compositing`)*

- **Chế độ mẫu EEVEE trong Blender:** Dùng **`16 samples`** khi render preview/lookdev nhanh trong Blender và **`128 samples`** cho bản final (`256` nếu cần alpha nền trong suốt sắc nét). *(Lưu ý: `izumi pipeline build --lookdev-sample` là cờ CLI riêng của `IZUMI_STUDIO_RUST` để xuất 3 frame mẫu, không phải cờ CLI của Blender).* Luôn kiểm tra độ ổn định bóng đổ và phản xạ phụ thuộc màn hình (screen-space reflection) khi camera chuyển động.
- **Cảnh báo màu & Bloom:** Giữ master ở không gian **scene-linear**, đặt `bloom threshold` cao hơn vùng diffuse thông thường để chỉ các nguồn phát sáng chủ đích mới tỏa hào quang.
- **Kiểm định 2 mức:** Soi ảnh ở kích thước thumbnail (kiểm bố cục tổng thể & tách nền), sau đó phóng **100%** để kiểm chi tiết quan trọng (mắt, đường viền tóc, bóng tiếp xúc, vùng alpha).
