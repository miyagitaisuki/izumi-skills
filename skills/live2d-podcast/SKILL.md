---
name: live2d-podcast
description: "Chỉnh nhân vật Live2D (.p2lrt) của podcast: sửa tranh rig, mắt giật, khẩu hình, nét mặt theo câu, ký hiệu manga, tư thế tay và chuyển động đổi tư thế, tóc bay theo đầu, bóng tóc, nơ; đo và soi clip trước khi gửi duyệt. Dùng khi người dùng nhờ sửa Nagi, Izumi, Hana trong podcast, thêm biểu cảm, thêm tư thế, tóc bị đơ hoặc cử động bị giật. KHÔNG dùng cho nhân vật 3D (`nagi-3d`, `3d-bieu-cam`), sprite bài giảng (`kho-asset`) hay soạn kịch bản podcast (docs/PODCAST-SERIES.md)."
---

# live2d-podcast

Luật series và bảng mã nét mặt: `docs/PODCAST-SERIES.md`. Đồ nghề: `D:\AI\izumi-podcast-work\exports\cong-cu-live2d\README.md` (ngoài repo, chỉ có trên máy này).

## Sửa ở đâu

| Việc | Chỗ sửa |
|---|---|
| Tranh, lưới, warp của nhân vật | file `.p2lrt` (vá bằng `probe`, xuất file mới) |
| Miệng khi nói | gói `models/mouth/<nhân vật>/` + `crates/izumi-pipeline/src/mouth_rig.rs` |
| Nét mặt, tốc độ đổi nét | bảng trong `face.rs` |
| Ký hiệu cạnh mặt | `symbols.rs` |
| Tư thế tay, chuyển động đổi tay | gói `models/pose/<nhân vật>/` + `gesture.rs` |
| Tóc hai bên và mái theo đầu, phối cảnh lọn tóc, nơ | `hair_sway` và `ribbon` trong `pose.json` + `hair_sway.rs` |
| Bóng mái trên trán, lông mày thấy qua mái | `bangs` trong `pose.json` + `bangs.rs` |
| Gật đầu, liếc, chớp mắt, quay đầu | `talk_motion.rs` |
| Mốc `beats` trong lượt thoại | `PodcastBeat` ở `schema.rs`, đọc ở `p2l_avatar.rs` |

Bản đang dùng: `D:\AI\izumi-podcast-work\_seed\models\`. **Rig và `mouth/` của cùng nhân vật luôn chép cùng nhau.** Bản cũ nằm trong `exports\nagi-len-v*` và `exports\_seed-truoc-*`.

## Quy trình

1. Đo hiện trạng trước: `probe info`, `probe tree`, vẽ vài tư thế đầu. Có ảnh mẫu thì đặt cạnh ảnh mẫu ở cùng tỉ lệ.
2. Làm trên bản sao trong scratchpad; mã Rust làm ở worktree riêng. Không đụng `_seed`, tập đã dựng hay file `.final.mp4` khi chưa được duyệt.
3. Thử bằng `podrig2` trên một đoạn thoại thật có tiếng, không chỉ ảnh tĩnh. Ghép thử **kèm khung thoại**: nó che từ ngang ngực xuống và quyết định cái gì nhìn thấy.
4. Kiểm (mục dưới), gửi clip, chờ duyệt.
5. Được duyệt: sao bản cũ, chép vào `_seed`, chạy kiểm toàn repo, ghi giờ render vào `nhat-ky-toc-do-render.md`. Hỏi trước khi dựng lại tập cũ hoặc chép lên Drive.

## Luật giữ nguyên

- Kịch bản không có `beats` phải ra hình y như trước: tham số và gói mới chỉ bật khi tập dùng tới, và phải vào khóa cache.
- Mọi thứ tính theo khung hình và seed, không theo đồng hồ.
- Không dùng nét giận (`E06`). Máy khóa, thân không rung.

## Bài học

**Mắt giật khi nói:** warp mí mắt bám theo `ParamMouthForm`. Lệnh `probe calm-eyes` gỡ ràng buộc đó. Đo độ giật *trong lúc nói*; chỉ so với bản trước sẽ bỏ sót lỗi có sẵn.

**Nét mặt:** nhắm mắt chậm (0,34 giây) cho hồi tưởng, nét khác 0,18 giây. Người nghe cũng cần `beats`. Hai mã liền nhau cùng ký hiệu phải nối liền, không tắt rồi hiện lại.

**Tư thế tay từ ảnh:**
- Xin ảnh vẽ cùng thân áo với rig, không đầu, nền trong suốt, đủ lớn. Khớp bằng một phép co giãn đều; lệch khoảng 2 px là đạt.
- Rig vẫn nằm dưới, chỉ hai tay của rig bị thay. Thu thân rig vào một chút để viền không ló ra.
- Tay chống cằm, che miệng vẽ trên tóc; tay khác vẽ dưới mặt.

**Đổi tư thế:**
- **Không chồng mờ:** thân, tay và thẻ tên bị nhân đôi. Tay cũ hạ xuống khuất sau khung thoại, đổi hình trọn trong một khung, tay mới vung lên quanh khuỷu.
- Cắt cẳng tay thành lớp riêng. Vùng tay che cổ áo phải xóa rộng khỏi ảnh thân, nếu không sẽ sót nét ngón tay khi tay rời đi.
- Hạ hết tay cũ và giơ tay mới trong cùng một lần cập nhật, để không lóe một khung tay nghỉ.
- Rút ngắn cẳng tay ở giữa đường, nếu không tay dang ngang quá rộng.
- Tay chạm mặt hoặc thân thì không đung đưa.

**Ảnh tư thế do Gemini vẽ:** dấu ngôi sao mờ nằm ở góc dưới phải. Chỉ lấy phần từ gấu áo trở lên là bỏ được cả dấu lẫn váy, không cần tô lại. Các ảnh cùng một thân thì gộp điểm khớp của mọi ảnh, tính chung một phép biến đổi: đều hơn khớp từng ảnh. Cân màu vải theo trung bình cả vùng áo, không theo một ô nhỏ.

**Tóc theo đầu** (`hair_sway`, mỗi số là một mức, bỏ trống là tắt):

| Trường | Việc | Nagi | Hana | Izumi |
|---|---|---|---|---|
| `side` | lọn hai bên trễ và đung đưa | 0.4 | 0.5 | 0.45 |
| `bangs` | mái đung đưa | 0.5 | 0.5 | 0 |
| `follow` | lọn hai bên dịch theo mặt | 0.9 | 0.9 | 0 |
| `depth` | quay bên nào, lọn bên đó hẹp lại, bên kia rộng ra | 0.14 | 0.14 | 0.14 |

- Tóc "bị đơ" thường do rig: mặt dịch 12–20 px mà lọn bên chỉ dịch khoảng 3 px. Đo bằng `probe verts` ở `ParamAngleX=±16` trước khi tăng độ đung đưa; `follow` mới là thứ chữa.
- Izumi rẽ ngôi, không có lưới `side hair`, tóc vốn đã dịch theo mặt: để `follow` 0, mã tự coi phần ngoài của `front hair` là lọn bên.
- Một lọn vẽ trên hai lưới (`front hair` và `side hair`, hoặc `back hair`) phải uốn cả hai theo cùng một luật, nếu không lọn bị xé. Tai đi cùng lọn tóc, nếu không tai xa ló ra khi quay.
- Lọn mảnh cạnh cổ áo dễ rách gốc khi uốn: vá thêm tranh ở gốc.

**Mái dính vào trán:** thiếu bóng. `bangs.shadow` 0.5–0.55 đổ bóng mái lên trán theo góc đầu; `bangs.brow` cho lông mày hiện qua mái. Rig đã vẽ sẵn bóng trán (Izumi) thì không bật.

**Nơ và cổ áo:** lớp trong `ribbon` nằm trên thân, dưới tóc và tay trước. Tách nơ thì phải có một mảnh áo sạch che chỗ nơ cũ. Cùng cách đó để che cổ áo răng cưa.

**Thứ tự lớp mỗi rig một khác** (thân 60 hay 70, mặt 70 hay 100): xem `probe tree` trước, đừng đoán.

## Kiểm trước khi gửi

- Phóng to từng khung liên tiếp ở mỗi chỗ đổi nét hoặc đổi tay, có vạch mép khung thoại. Lỗi một khung không thấy trên bảng tổng.
- `m.py`: nhân vật không sửa phải giữ nguyên số đo. Khung nhảy nhất phải rơi đúng vào động tác cố ý.
- `flick.py`: độ giật mắt khi nói.
- Đổi mã Rust thì xóa thư mục `p2l_frames` cũ: khung được cache, dễ xem nhầm bản cũ.
- Số đo tương quan pha sai khi có bóng hoặc tóc đi qua vùng đo: kiểm lại bằng tâm tròng mắt.
- Xem đầu quay hết hai phía, chớp mắt, miệng đủ nguyên âm.
- Báo rõ phần bị khung thoại che, lỗi còn lại, và clip dùng nền thử hay cảnh thật.
