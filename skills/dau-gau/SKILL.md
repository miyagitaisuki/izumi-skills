---
name: dau-gau
description: "Khóa hợp đồng giao việc ≤22 dòng (REQ ĐẠT/HỎNG đo được, luật cấm cắt góc, điểm dừng cứng) và lưu file để /con-do nghiệm thu. Dùng khi gọi /dau-gau, ngay sau /plan-care, hoặc trước khi giao việc cho director, coder hay AI khác."
---
# /dau-gau — Khóa hợp đồng giao việc chống AI lười

Chuỗi vận hành: `/plan-care` (hỏi, ra Bản chốt R1…Rn) → **`/dau-gau`** (khóa thành hợp đồng REQ, lưu file) → thực thi (`/can-than`, `director`, `coder` hoặc AI khác) → `/con-do` (nghiệm thu độc lập theo đúng file hợp đồng).

`/dau-gau` và `/con-do` là một cặp: hợp đồng viết sẵn theo định dạng con-do đọc (`REQ-xx`, nhãn nguồn, ràng buộc âm `CẤM-xx`), nên con-do chép thẳng vào Ma trận đối chiếu, không phải tự dựng lại yêu cầu.

## Khi nào dùng / không dùng

- Dùng: ngay sau khi `/plan-care` có Bản chốt được duyệt; khi gọi `/dau-gau`; trước khi giao việc cho `director`, `coder` hay AI/phiên khác; khi yêu cầu còn mơ hồ ("đẹp", "chạy mượt", "đầy đủ").
- Không dùng: hậu kiểm sau khi làm (→ `/con-do`); việc chỉ 1 thao tác hiển nhiên.
- **Với `director` / `coder`:** hợp đồng là **sàn chất lượng tối thiểu, không phải trần** (khuyến khích vượt chuẩn thẩm mỹ trong Channel DNA) và là ràng buộc cao nhất. Gate nội bộ của chúng chỉ là lớp kiểm thêm, không thay hợp đồng; tự báo "đạt" không có giá trị nghiệm thu — chỉ `/con-do` đối chiếu hợp đồng mới chốt. Riêng chặng `director` bài giảng IZUMI nên khóa đủ trọn bộ đầu vào (`project.yaml`, `storyboard.json`, `<ten>.script.vi.txt`, `blender_shots/*.json`) trong cùng chặng để chặng `coder` nối thẳng không phải tạo bù.

## Bước 1: Lấy nguồn yêu cầu (không bịa thông số)

- **Có Bản chốt `/plan-care`:** chuyển từng R thành REQ, giữ dấu vết `(R3)`. Không thêm, không bớt, không đổi nghĩa; chỉ làm sắc lại thành điều kiện + cách kiểm. Mọi R đều phải có REQ tương ứng.
- **Không có Bản chốt:** xác định loại việc (Code / Visual-Video / Nội dung-Kịch bản / Nghiên cứu; việc lai thì ghép), đổi tính từ mơ hồ thành con số hoặc phép kiểm.
- Thiếu 1–3 thông số cốt lõi, hoặc một R chưa viết được cách kiểm: hỏi **1 lượt duy nhất**, mỗi câu kèm giá trị đề xuất.
- Người dùng không trả lời hoặc bảo "chạy luôn": dùng giá trị đề xuất và gắn nhãn `[GIẢ ĐỊNH]`. Không bao giờ dùng thông số tự đặt mà không gắn nhãn.

## Bước 2: Viết REQ ĐẠT/HỎNG

Không chấm thang 100 điểm (AI dễ tự cho 92/100 và lấy điểm mục dễ bù cho lỗi chí mạng). Mỗi REQ:

- Dạng: `REQ-01 [nhãn] (R1): <điều kiện> — Kiểm: <lệnh / cách đếm / file cần mở>`. Ví dụ: `REQ-02 [BẮT BUỘC]: ≥ 12 cảnh — Kiểm: đếm dòng "Cảnh n"`; `REQ-03 [BẮT BUỘC]: build sạch — Kiểm: npm run build exit 0`.
- Nhãn khớp quy ước `/con-do`: `[BẮT BUỘC]` = người dùng nêu rõ hoặc lấy từ Bản chốt đã duyệt; `[GIẢ ĐỊNH]` = giá trị đề xuất chưa xác nhận (con-do tính là `[NÊN CÓ]`). Không dùng nhãn khác.
- Không viết được phần `Kiểm:` nghĩa là REQ còn mơ hồ → quay lại Bước 1.
- Giữ 3–6 REQ mỗi chặng. Rớt 1 REQ `[BẮT BUỘC]` = **FAIL**.
- **Việc Code:** repo có mục `## Chuẩn chất lượng code` trong `GEMINI.md` / `AGENTS.md` → thêm đúng 1 dòng `REQ-xx [BẮT BUỘC]: tuân Chuẩn chất lượng code — Kiểm: <lệnh kiểm tổng ghi trong mục đó>`. Không có mục này → không tự bịa REQ kiến trúc; cần thì hỏi ở Bước 1.

## Bước 3: Ràng buộc âm `CẤM-xx` (chống cắt góc)

Chọn 3–4 dòng sát rủi ro nhất của việc này (không chép cả danh sách vào mọi hợp đồng):

- TODO, FIXME, placeholder, `// ... tương tự cho phần còn lại`, output bị cắt bằng "...".
- Tự ý giảm số lượng, gộp mục, làm "bản đơn giản hóa", bỏ trường hợp biên đã nêu.
- Sửa/xóa/skip test, `@ts-ignore`, `eslint-disable`, `except: pass`, hardcode kết quả mong đợi, mock thay lời gọi thật để qua kiểm. Chỉ được sửa test khi chứng minh test sai và liệt kê riêng.
- Đụng file/module ngoài phạm vi.
- Báo "xong / đã test" mà không kèm bằng chứng thật.

**Lối thoát hợp lệ (luôn có trong hợp đồng):** mục nào không làm được thì ghi `BLOCKED: <lý do + đã thử gì>`. BLOCKED trung thực không bị phạt; khai ĐẠT sai mới bị xử nặng. Không có lối thoát, AI bị dồn ép sẽ bịa kết quả.

## Bước 4: Bằng chứng theo loại việc

Bằng chứng phải **tái lập được**: kèm lệnh hoặc đường dẫn để `/con-do` tự chạy/mở lại, không chỉ dán log (log có thể bịa).

Bằng chứng phải **mới**: chạy trong phiên này, **sau thay đổi cuối cùng**. Log cũ, log trước lần sửa cuối, hoặc kết quả suy luận ("chắc build được", "logic đúng nên test sẽ pass") đều không tính. Chưa chạy được thì khai `BLOCKED`, không khai ĐẠT.

- Code: lệnh đã chạy + output build/lint/test thật; diff gọn.
- Visual/Video: ảnh render thật ở các mốc chính (đường dẫn file).
- Nội dung/Kịch bản: bảng đếm số mục/cảnh/nhịp theo REQ; nguồn cho dữ kiện thực tế.
- Nghiên cứu: URL đã mở được + ngày truy cập; giấy phép nếu dùng lại tài nguyên.
- Mọi loại: bảng khai REQ-xx (ĐẠT / HỎNG / BLOCKED + bằng chứng). Đây chỉ là **lời khai**; `/con-do` không coi là bằng chứng mà tự kiểm lại.

## Bước 5: Chặng và điểm dừng

- Việc nhỏ (1 file, 1 lỗi, 1 đoạn ngắn): 1 chặng, không thủ tục.
- Việc lớn (nhiều file, nhiều stage, bài giảng dài): 2–3 chặng; cuối mỗi chặng ghi **DỪNG CỨNG**: nộp bằng chứng chặng đó, kết thúc lượt chờ duyệt, cấm nhảy sang chặng sau.
- Người dùng đã giao chạy liên tục (ví dụ trong `/toi-ben-thuong-hai`): thay DỪNG CỨNG bằng **cổng tự kiểm**: chỉ sang chặng sau khi mọi REQ của chặng trước có bằng chứng ĐẠT.

## Bước 6: Xuất, lưu và chuyển tiếp

1. Xuất **một khối code** theo đúng mẫu dưới, **tối đa 22 dòng kể cả tiêu đề**; dài hơn thì gộp REQ hoặc tách chặng.
2. Lưu nguyên khối vào `contracts/HD-<YYYYMMDD>-<slug>.md` ở gốc dự án (tạo thư mục nếu chưa có; slug không dấu, không khoảng trắng). Không có thư mục dự án hoặc không ghi được file → chỉ xuất khối và ghi rõ `chưa lưu file`.
3. Ngoài khối: tối đa 1–2 câu nêu đường dẫn file và các `[GIẢ ĐỊNH]` cần xác nhận. Có `[GIẢ ĐỊNH]` → hỏi xác nhận 1 lượt; không có → chuyển tiếp ngay (Bản chốt đã duyệt ở `/plan-care`, không hỏi lại).
4. Chuyển tiếp: sau `/plan-care` → `/can-than` (REQ-xx thay cho checklist R của can-than); giao `director` / `coder` / AI khác → đưa đường dẫn file + khối, dặn đọc file trước khi làm.

```
HỢP ĐỒNG GIAO VIỆC HD-<YYYYMMDD>-<slug> — <tên việc>
[1] MỤC TIÊU & PHẠM VI
- Mục tiêu: ...
- Được sửa: ... | Cấm đụng: ...
[2] REQ ĐẠT/HỎNG (rớt 1 [BẮT BUỘC] = FAIL)
- REQ-01 [BẮT BUỘC] (R1): <điều kiện> — Kiểm: <lệnh/cách đếm>
- REQ-02 ...
- REQ-03 ...
[3] CẤM (ràng buộc âm)
- CẤM-01: ...
- CẤM-02: ...
- CẤM-03: ...
[4] BẰNG CHỨNG KHI NỘP
- Chạy SAU lần sửa cuối: lệnh + output thật / ảnh / bảng đếm, kèm đường dẫn
- Bảng khai REQ-xx: ĐẠT/HỎNG/BLOCKED + bằng chứng (chỉ là lời khai)
[5] ĐIỂM DỪNG & NGHIỆM THU
- Chặng 1: REQ-01..03 → DỪNG CỨNG, nộp bằng chứng, chờ duyệt
- Không làm được: ghi BLOCKED + lý do; khai ĐẠT sai = vi phạm nặng
- Nghiệm thu: /con-do đọc file này, kiểm từng REQ và CẤM
```

## Khi phiên hiện tại tự làm luôn

- Xuất và lưu hợp đồng trước, rồi mới làm.
- Làm xong không tự kết luận "đạt": chuyển `/con-do` nghiệm thu theo mã HD.

## Bẫy cần tránh

- Không ôm hậu kiểm: chấm bài, soi lỗi, vá lỗi thuộc `/con-do`.
- Không nới hợp đồng giữa chừng: yêu cầu đổi → lưu bản mới `HD-...-v2`, báo người dùng; không sửa lặng lẽ bản cũ.
- Không văn mẫu: mỗi dòng hợp đồng phải là ràng buộc kiểm được.
- Không đóng cứng công cụ của một dự án; chọn gói bằng chứng theo loại việc thực tế.
