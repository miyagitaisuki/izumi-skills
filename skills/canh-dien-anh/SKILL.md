---
name: canh-dien-anh
description: "Dựng cảnh minh họa điện ảnh cho bài giảng: MossYume vẽ tấm gốc đủ nhân vật, đổi tư thế và nét mặt theo từng câu, tách lớp, AnyPaint vẽ bù nền, chuyển tư thế mượt, máy quay Three.js. Dùng khi người dùng nhờ làm cảnh cao trào, tranh dán đổi cử chỉ, góc qua vai, minh họa slide có chiều sâu như anime, vẽ lại nền sau lưng nhân vật (AnyPaint), hoặc chuyển hai nét mặt cho mượt. KHÔNG dùng cho clip Wan (lam-clip-wan), ảnh và clip Google Flow (tao-anh-flow), nhân vật Live2D (live2d-podcast), phim trường 2.5D dùng chung (san-khau-25d), hay dựng cả video (izumi pipeline build)."
---

# canh-dien-anh

Cách làm thầy khen ngày 2027-01-02 ("có chiều sâu, giống anime") với clip thử 22 giây của Minna 32.
Dùng cho **mở đầu, cao trào và phần kết** của video (thầy duyệt 2027-01-02). Luật và lý do: `D:\AI\izumi-studio-rust\docs\mau-bai\CANH-DIEN-ANH.md`, đọc trước.
Mẫu chạy được (chỉ có trên máy thầy, git bỏ qua): `D:\AI\izumi-studio-rust\apps\opencut\lessons\minna-32\thu-dien-anh\`.

## Luật của thầy

1. **Hết câu thì đổi tư thế.** Mỗi câu (tách ở 。！？), kể cả 「もちろん！」, có một hình hợp cảm xúc. Một câu một hình, không đổi giữa câu.
2. **Chuyển mượt, không thay ảnh đột ngột:** 6 hình trung gian (0,2 giây), xong trước khi câu sau cất tiếng. Không để lộ hai khuôn mặt chồng nhau.
3. **Không nhún, không phập phồng khi nói.** Đây không phải sprite chibi; chuyển động do máy quay lo.
4. **Hai người phải nhìn nhau.** Vẽ tấm gốc đủ cả hai rồi mới tách; không vẽ rời từng người rồi ghép, mắt sẽ nhìn ra chỗ khác.
5. **Tránh góc ngang hai người đối mặt.** Dùng qua vai, góc thấp, góc cao, cận mặt.
6. Giới hạn zoom, ánh sáng, sticker của `DESIGN.md` mục 3.3 không áp cho cảnh này (mục 3.3.1). Chữ Nhật vẫn phải rõ.

Skill chỉ làm cảnh, không thay `izumi pipeline build`. Đưa vào bài thật thì theo các mốc duyệt của `video-pipeline.md`.
Không tắt ComfyUI của thầy (:8188); chỉ xả VRAM bằng `/free`.

## Chuẩn bị

Thư mục làm việc nằm trong `apps/opencut/lessons/<bài>/` (git bỏ qua), có sẵn `goc/`, `public/`, `src/`. Chép `mau/canh.json` vào rồi sửa. Chạy mọi lệnh **từ thư mục đó**:

```bash
S=/d/AI/izumi-skills/skills/canh-dien-anh/scripts; export PYTHONUTF8=1; mkdir -p goc public src
```

## 1. Đo câu thoại

```bash
ffmpeg -hide_banner -i public/dap.wav -af silencedetect=n=-38dB:d=0.12 -f null - 2>&1 | grep silence_
```

Chỗ nghỉ giữa hai câu thường 0,4–0,6 giây. Khung bắt đầu chuyển = (giây câu sau cất tiếng × 30) − 9. Lập bảng: câu → cảm xúc → tư thế.

## 2. Vẽ tấm gốc và các tư thế

| `kieu` | Dùng khi | Thời gian |
|---|---|---|
| `goc` | Tấm đầu tiên của mỗi góc máy, đủ hai người và nền | khoảng 40 giây |
| `sua` | Đổi tay và mặt; nền gần như y nguyên (lệch khoảng 4–9/255) | khoảng 37 giây |
| `mat` | Chỉ đổi nét mặt: vẽ lại ô bầu dục quanh mặt, còn lại không đổi. Chuyển mượt đẹp nhất | khoảng 28 giây |

```bash
python $S/ve.py A 42 77            # goc/A-42.png, goc/A-77.png; chọn xong chép thành goc/A.png
python $S/ve.py A-b 42             # chép bản đạt thành goc/A-b.png
```

- Tấm gốc đặt **tay cao hơn 20% đáy khung**, không thì phụ đề che mất.
- Tả rõ từng tay và chỗ chạm. Tả hướng mắt: `looking up at the foreground woman on the left`.
- Cười tít mắt: `sua` hay ra mắt mở, dùng `mat` với `both eyes closed in two happy upward curves`. Soi khe mắt: hay còn vệt vàng, tô lại màu mi.
- LoRA: một người 0,70; hai người 0,5 mỗi bên (script tự đặt). Có sẵn `hana`, `izumi`, `fumi`. Nhân vật mới: thêm vào `NV` trong `chung.py`.
- Nền xanh phẳng rồi khóa màu chỉ dùng cho cảnh không tách được từ tấm gốc (ôm nhau, ngồi quay lưng). Khi đó tên ảnh, mép xanh trong kẽ tóc và cà vạt xanh cần soi kỹ.

## 3. Tách lớp

```bash
python $S/tach.py A 0,0,545,768 840,420 a b c
```

Tham số: tấm gốc, ô chứa cái lưng ở tiền cảnh (`-` nếu không có), một điểm nằm trên người chính, các tư thế.
Ra `public/A-a.png`…, `public/A-lung.png` và `goc/vung-A.png` (vùng nền cần vẽ bù). Mọi lớp cùng khung 2688×1536 nên đặt trùng nhau là khớp.

## 4. Vẽ bù nền bằng MOSS AnyPaint

Chép `mau/bu-nen.json`, viết `cau` tả **căn phòng trống** (không nhắc tới người), rồi:

```bash
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}'
/d/AI/ComfyUI-Personal/.venv/Scripts/python.exe $S/anypaint.py bu-nen.json
```

Khoảng 27 giây mỗi tấm. Chạy 2 seed, chọn tấm không mọc thêm cửa sổ hay đồ lạ, phóng lên 2688×1536 lưu `public/A-nen.jpg`.

- LoRA `moss_anypaint_rank32_comfy.safetensors` (nguồn `yijunwang2/moss-anypaint`, Apache-2.0) **không chạy đúng bằng node LoRA và ReferenceLatent thường**: model chép luôn mảng màu che người. Script kéo vị trí ảnh tham chiếu 384 px ra khắp khung nên mới đúng.
- Lấy thẳng ảnh giải mã, chỉ cân màu. Dán ngược lên tấm gốc sẽ lộ đường viền bóng người.
- Máy chưa có LoRA: tải file gốc (xin phép trước), rồi `python $S/doi_lora_anypaint.py <file gốc> <ComfyUI>/models/loras/moss_anypaint_rank32_comfy.safetensors`.
- Dùng được cho việc khác: xóa đồ vật, sửa một vùng, thay cảnh ngoài cửa sổ.

## 5. Chuyển tư thế mượt

```bash
python $S/chuyen.py 6 A-b:A-c B-c:B-d
```

Ra `public/A-b__A-c_1.png`…`_6.png`. Ba trường hợp:
- **Dịch nhỏ** (miệng, chân mày): chạy thẳng.
- **Mắt nhắm ↔ mở (cách chuẩn, từ 2027-01-02):** hai tranh vẽ riêng luôn khác tóc mái, viền mặt, màu da, nên trộn vào nhau là lộ hai khuôn mặt; thầy chê đúng lỗi này. Phải vẽ các nấc **trên cùng một khuôn mặt**:
  ```bash
  python $S/mat.py B-d nac-izumi.json tit 42 77     # soi goc/B-d-tit-42.png
  python $S/mat.py B-d nac-izumi.json tit --dan 42  # ra public/B-d-tit.png
  ```
  Làm đủ ba nấc: cười tít, hé mắt (`he`), mở mắt. Rồi `chuyen.py 2 tit:he he:mở`, đánh số lại thành 5 hình liên tiếp. Bàn tay khác nhau thì chuyển riêng vùng tay và dán vào (`mau/noi_izumi.py`).
  Ô `vung` phải trùm hết mi, nước mắt và miệng cũ, không chạm viền mặt. Ghi `gently open, large irises touching both eyelids`; ghi `wide open` thì ra mắt giật mình.
- **Điểm neo `diem` trong `neo.json`** chỉ dùng khi cả thân người xoay hay dịch chỗ, không dùng cho mặt nhìn gần.
- **Giơ tay cao, ảnh đầu không có cánh tay đó:** khai `tay` để cánh tay xoay lên quanh vai, dùng 12 hình. Hiện mờ dần trông như bóng ma.

Ghép bảng 6 hình trung gian để soi trước khi render.

## 6. Dựng bằng Three.js

Mẫu `mau/index.tsx` (composition `DienAnh`, dùng `Stage25DCanvas` có sẵn). Các điểm đã chốt:
- Nền sâu 8, người 5, lưng 4,2; ba lớp cùng `KHUNG`. Máy đẩy chậm 0,4, trượt ngang ±0,14.
- `dan: [[0, "B-c"], ...doi(25, "B-c", "B-d", 6)]`: khung tính từ đầu cảnh.
- `breathe: 0` cho mọi nhân vật.
- Cao trào: cắt cận mặt (`dolly` 1,7–2,0), im lặng, nhạc dâng, rồi mới tới cảnh ôm hay cảnh rộng.
- Chừa khoảng trống trên đầu; đặt phụ đề ngoài vùng tay và mặt.

Render theo `mau/cuoi.sh`, chạy từ `apps/opencut/apps/intro` (sửa biến `D`). 22 giây 1080p mất khoảng 30 giây.

## 7. Soi trước khi gửi

- Từng khung trong lúc chuyển: mắt, tay, viền tóc.
- Ánh mắt hai người, lưng tiền cảnh không viền trắng, nền không nhòe.
- `freezedetect=n=0.0005:d=0.4`, `blackdetect=d=0.3`, `volumedetect` (đỉnh ≤ −1 dB).
- Nói rõ với thầy nếu chưa xem clip chạy liên tục.
