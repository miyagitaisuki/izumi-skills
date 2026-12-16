# Kinh nghiệm thực chiến: PSD2Live MCP, Bezier Keys & Giải phẫu `.p2lrt` v2.0

Tài liệu đúc kết từ thực nghiệm trực tiếp trên `PSD2Live 3.11.0`, `IZUMI_RIG` (`p2l-runtime` MIT) và đối chiếu clean-room với:
- [fifteen42/live2d-from-art](https://github.com/fifteen42/live2d-from-art) — No explicit license / All Rights Reserved (**CHỈ tham khảo quy trình/ý tưởng clean-room, CẤM copy code**).
- [RevStudio/Rev2D](https://github.com/RevStudio/Rev2D) — No explicit license / All Rights Reserved (**CHỈ tham khảo tư duy đo dịch chuyển tọa độ/bounding-box số học clean-room, CẤM copy code**).

## 1. Streamable HTTP `/mcp` & Vận hành bộ nhớ
- **Handshake chuẩn:** Endpoint là `POST http://127.0.0.1:<port>/mcp` (không phải `/`), bắt buộc kèm `Authorization: Bearer <token>` và `Accept: application/json, text/event-stream`. Gọi `initialize` lấy header `Mcp-Session-Id`, sau đó gửi `notifications/initialized` (trả `202`).
- **Ngân sách RAM:** Luôn **kill tiến trình `PSD2Live` / MCP ngay sau khi export xong** trước khi chạy `izumi build` hoặc `IZUMI_TALK_RUST`.

## 2. CLI vs. MCP trong `PSD2Live 3.11.0`
- **CLI `--mesh-spacing`:** Preset nội bộ gán `interiorDensity` riêng từng layer (`18/26/40`), nên đổi `--mesh-spacing 24` hay `64` ở CLI có thể cho `.moc3` byte-identical. Tuy nhiên CLI giữ chuẩn **`atlas 2048`**, **`physics: true`**, và **0 `IdTruncated`**.
- **MCP `settings_update` & `modifier stack`:** Project import qua MCP dùng `modifier stack` nên `settings_update` sẽ bị chặn (`invalid_argument`). Dùng `workspace_apply_edits` với `layer_mesh_update` theo từng source layer (tránh đưa ID `modifier:m20:...` vào batch).
- **Cảnh giác khi export từ MCP:** Bản MCP mặc định có thể xuất **`atlas 4096`**, **`physics flag false`** và **`MOC3 IdTruncated`** do ID modifier dài. Luôn kiểm tra `TEXR` (**Studio offline `IZUMI_STUDIO_RUST`: `<= 2048px`**; **Live `IZUMI_TALK_RUST`: `<= 1024px`** để giữ ngân sách RAM WebView2 `< 50 MB` theo `RT-08`) và `PHYS` (`> 0` groups) ngay sau `project_export_target`.

## 3. Công thức chuyển `motion3.json` ↔ `MotionClip` keys (Cubic Bezier)
`PSD2Live` không tự sinh tiếp tuyến khi nhận key thiếu handle (sẽ mặc định phẳng `[1/3, 0]`). Phải tính tường minh từ segment Cubic Bezier (`1`) của `.motion3.json`:
- Key `(t, v)` lấy tại hai đầu mút segment.
- `in  = [(t - c2x) / dt_prev, c2y - v]`
- `out = [(c1x - t) / dt_next, c1y - v]`
- Các curve param rig không có (ví dụ `ParamArmR` khi dùng `hand_variants` swap) có thể bỏ qua an toàn (`clip.rs` skip missing slot); các giá trị vượt min/max rig (ví dụ `ParamBodyAngleX -12` vs `-10`) phải clamp trước khi `motion_put`.

## 4. Giải phẫu `.p2lrt` v2.0 (15 chunks) & Khớp tên Runtime
- **15 chunks chuẩn:** `STRS / CANV / PARM / DEFM / PART / MESH / DRAW / TEXR / PHYS / CLIP / ROLE / EXPR / HITA / PGUI / META`.
- **Cẩn thận chunk `POSE`:** Nếu source bake không có `poseGroups`, `.p2lrt` sẽ thiếu chunk `POSE` → `p2l_pose_show` rơi fallback `hand_rest`.
- **Khớp tên `STRS`:**
  - Clip builtin `Idle / Blink / Nod / Shake` phải map/rename sang `idle_breath / EyeBlink / head_nod / head_shake` để khớp đủ 15/15 `CoreClip::ALL`.
  - Expression `smile / sad / angry / surprised / shy` phải map sang `E02 / E05 / E04 / E07 / E06`.

## 5. Lỗi Art phổ biến khiến Rig khỏe nhưng Video vẫn "đơ"
1. **Miệng không thấy há dù `ParamMouthOpenY = 0.95` & mesh dịch `> 10 px`:**
   - Nguyên nhân: Bộ cutout 24–27 lớp từ `see-through` mặc định thiếu **`oral-cavity` (khoang miệng tối), `teeth`, `tongue`**. Khi mở hàm chỉ kéo giãn mảng da mặt, nhìn như nét mảnh.
   - Cách xử lý: Bổ sung art khoang miệng + răng + lưỡi (giữ môi trên ổn định, mở môi dưới + khoang miệng; ưu tiên `see-through` / ComfyUI local inpaint khi tiết kiệm credit `Nano Banana 3`).
2. **`E02` (smile) không thấy cười:**
   - Nguyên nhân: `.exp3.json` của `E02` chỉ chứa 10 param mắt/má (`EyeLSmile`, `Cheek`, `Squint`), thiếu `ParamMouth*` (khóe miệng).
3. **Thứ tự `update()` khi đo Rasterizer:**
   - Trong `p2l_backend.rs`: `CLIPS → expressions → overrides (lipsync) → behaviors → physics → evaluate → poses`. Mọi test hoặc renderer đều phải gọi `update(dt)` **sau** `set_parameter_override` trước khi `render()`.
