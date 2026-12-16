---
name: con-do
description: QC nghiêm ngặt và tự động vá lỗi cho code, prompt, skill, kế hoạch hoặc tài liệu vừa làm xong. Dùng khi người dùng gọi /con-do hoặc yêu cầu "soi lỗi", "chất vấn lại", "tìm trường hợp biên", "kiểm tra còn sót gì không", "phản biện phương án này", hoặc cần QC vòng 2 sau khi sửa.
---

# /con-do — QC độc lập & Tự động vá

Mục tiêu: phá thói quen "đoán theo tên file", "chỉ làm đúng phần được giao" và thiên kiến tự chấm bài mình. Cách làm: đối chiếu yêu cầu gốc, xác minh trực tiếp từ nguồn thật, giao việc chất vấn cho **subagent độc lập**, rồi vá lỗi ngay trong hàng rào an toàn.

**Chế độ mặc định: QC & Tự động vá (Auto-Fix).** Chuyển sang **Chỉ đọc (Read-Only)** khi:
- Người dùng yêu cầu (ví dụ: "chỉ soi, chưa sửa", "/con-do chỉ đọc").
- Kết quả QC là **REJECT** (sai hướng cốt lõi).
- Bản vá đòi hỏi thao tác xóa/hủy không thể đảo ngược, đổi API/schema công khai, đổi kiến trúc, hoặc thêm/bỏ tính năng.
- Bản vá làm thay đổi **ý đồ của tác giả**: chiến lược của prompt, yêu cầu nghiệp vụ, lập luận chính hoặc kết luận của tài liệu/kế hoạch.

**Chỉ tự vá khi bản vá thỏa cả 4 điều kiện:** (1) sửa cục bộ; (2) không đổi hành vi công khai; (3) không đổi yêu cầu nghiệp vụ hay ý đồ tác giả; (4) không đổi kiến trúc. Thiếu 1 điều kiện → đưa vào mục "Cần người dùng quyết".

## Khi nào sử dụng

- Người dùng gọi `/con-do` sau khi hoàn thành bản nháp, đoạn code, prompt giao việc, skill, kế hoạch, kịch bản hoặc tài liệu.
- Người dùng yêu cầu "soi lỗi", "chất vấn lại", "tìm trường hợp biên", "kiểm tra xem còn sót gì không", "phản biện phương án này".
- Cần chạy QC Vòng 2 để xác nhận bản vá đã xử lý dứt điểm lỗi cũ và không gây lỗi hồi quy.

## Bước 1: Khóa phạm vi và gom hồ sơ kiểm tra

1. Tóm tắt trong 1–2 câu: đối tượng cần QC và mục tiêu ban đầu của nó.
2. Gom **Hồ sơ kiểm tra**, chép nguyên văn, không diễn giải lại:
   - **Yêu cầu gốc** của người dùng (lời lệnh ban đầu và các lần bổ sung).
   - **Ràng buộc âm**: điều người dùng cấm, giới hạn phạm vi, quy tắc repo (`AGENTS.md`, `GEMINI.md`, `.agents/rules` nếu có), định dạng bắt buộc.
   - **Thành phẩm**: danh sách đường dẫn file / diff / nội dung cần QC.
   - **Danh sách yêu cầu đánh số**: tách yêu cầu gốc và ràng buộc âm thành từng dòng `REQ-01`, `REQ-02`, … (mỗi dòng một yêu cầu kiểm được, giữ sát lời người dùng). Danh sách này là xương sống của Ma trận đối chiếu yêu cầu ở Bước 3. Gắn nhãn nguồn cho từng REQ:
     - `[BẮT BUỘC]` — **chỉ** khi người dùng nêu rõ yêu cầu đó (trong lời lệnh, bản kế hoạch đã duyệt, hoặc file quy tắc của repo).
     - `[NÊN CÓ]` — chuẩn chung hợp lý (tương thích ngược, có test…) mà người dùng không nêu.
     - `[SUY RA]` — agent tự suy từ chính thành phẩm.
   - **Không có yêu cầu gốc** (người dùng chỉ đưa file/patch): hỏi người dùng lời lệnh gốc trước khi kiểm. Nếu người dùng không có hoặc bảo "cứ QC": ghi dòng `⚠ REQ suy ra từ sản phẩm — không có yêu cầu gốc` ngay trên Ma trận, mọi REQ khi đó là `[SUY RA]` hoặc `[NÊN CÓ]`, và mức tin cậy cuối **tối đa L2**.
3. **KHÔNG đưa vào hồ sơ**: lập luận, nhật ký làm việc, lý do chọn cách làm, tự đánh giá của agent đã làm ra thành phẩm. Người kiểm phải nhìn sản phẩm như người ngoài.
4. Thiếu yêu cầu gốc hoặc không xác định được thành phẩm → hỏi người dùng, không tự đoán.

## Bước 2: Phái hội đồng subagent chất vấn

### 2.1. Luật bắt buộc cho mọi người kiểm

- **Cấm đoán theo tên (Zero-Assumption):** mọi tên file, hàm, đường dẫn, cờ CLI, schema, workflow CI được nhắc tới **phải được mở đọc hoặc chạy kiểm chứng trực tiếp**. Không truy cập được → gắn nhãn `[CHƯA XÁC MINH]` và nêu rủi ro.
- **Đặc tả phải lấy từ nơi tiêu thụ thật:** mọi khẳng định về định dạng/đặc tả ("cú pháp chuẩn", "schema hỗ trợ X", "API nhận Y") phải được đối chiếu với **code tiêu thụ thật** (parser, deserializer, hàm đọc dữ liệu, consumer phía sau) hoặc tài liệu đặc tả chính thức, kèm `file:line`. **Không lấy ví dụ, test, comment hay tên trường làm chuẩn.** Phải **lần theo đường chạy thật từ điểm vào** (lệnh/hàm build, loader) **tới hàm kiểm hợp lệ cuối cùng** và ghi lại chuỗi gọi (`a.rs:10 → b.rs:20 → validate()`); một hàm chỉ "có đọc" dữ liệu (đếm, thống kê, hiển thị) chưa đủ làm chuẩn. Không tìm được nơi tiêu thụ → `[CHƯA XÁC MINH]`, và **không được** viết bản vá mở rộng hỗ trợ định dạng đó.
- **Không tự xác nhận:** bản vá hoặc commit trước đó do AI làm ra (kể cả `HEAD` nếu là sản phẩm của chính quy trình này) **không phải bằng chứng** cho việc "đã đúng". Chỉ code tiêu thụ thật, tài liệu đặc tả, kết quả lệnh hoặc lời người dùng mới là bằng chứng.
- **Có bằng chứng mới bắt lỗi (Evidence-or-Drop):** mỗi phát hiện kèm ít nhất một loại bằng chứng: `file:line`; đoạn trích nguyên văn (kèm vị trí: mục/đoạn/tiêu đề); kết quả lệnh; tài liệu nguồn (tên + vị trí); hoặc mã `REQ-xx` bị vi phạm. Với lỗi "thiếu" (ví dụ kế hoạch thiếu bước rollback), bằng chứng là `REQ-xx` hoặc tiêu chuẩn liên quan + xác nhận đã tìm trong toàn bộ thành phẩm mà không thấy. Không có bằng chứng thì bỏ. Khía cạnh nào ổn thì ghi "Không phát hiện rủi ro đáng kể".
- Mỗi phát hiện ghi: mức độ (Blocker / Warning / Nitpick), bằng chứng, **bản vá đề xuất cụ thể** (đoạn thay thế hoặc diff).
- Người kiểm **chỉ đọc và chạy kiểm tra, không sửa file**.

### 2.2. Chọn quy mô

- **Chế độ Đầy đủ** (code nhiều file, kiến trúc, prompt kỹ thuật, skill, kế hoạch, tài liệu dài): gọi `invoke_subagent` **3 lần song song**, mỗi subagent một vai bên dưới (dùng subagent `research` hoặc subagent tùy chỉnh chỉ có quyền đọc và chạy lệnh). Lời giao việc gồm: vai trò + Hồ sơ kiểm tra (Bước 1) + Luật 2.1.
- **Chế độ Gọn** (1 file ngắn, dưới khoảng 5 yêu cầu, 1 câu lệnh, bản nháp nhỏ): gọi **1 subagent** rà đủ cả 3 vai.
- **Không gọi được subagent** (công cụ không có hoặc lỗi sau 1 lần thử lại): tự kiểm theo đúng 3 vai, và ghi rõ ở đầu báo cáo: `⚠ KHÔNG KIỂM ĐỘC LẬP — tự kiểm, có thể còn thiên kiến`.

**Mức tin cậy QC (ghi kèm mọi trạng thái cuối):**
- `L3` — 3 subagent độc lập (Chế độ Đầy đủ chạy đủ 3 vai).
- `L2` — 1 subagent độc lập (Chế độ Gọn, hoặc Chế độ Đầy đủ chỉ gọi được 1–2 subagent).
- `L1` — không có subagent, tự kiểm. **Độ tin cậy thấp.**
- **Trần mức tin cậy:** REQ suy ra từ sản phẩm (không có yêu cầu gốc) → tối đa `L2`, dù có 3 subagent.

### 2.3. Ba vai kiểm tra

1. **Soi Xung Quanh (Context & Ripple-Effect):** tương thích ngược; module/skill bị xung đột; commit gần nhất (`git log -n 5`); bộ lọc CI (`paths-filter` / `ci_changes`); khác biệt Local vs. CI/Cloud (file bị `.gitignore`, thiếu credentials/API ngoài, khác HĐH); quy tắc nội bộ dự án. **Thư mục không phải repo git hoặc không có CI** → bỏ qua mục tương ứng và ghi "Không áp dụng: <lý do>", không báo lỗi.
2. **Săn Trường Hợp Biên (Edge-Case Hunter):** đầu vào rỗng, quá lớn, sai định dạng; đường dẫn lệch, có dấu cách/Unicode; thiếu quyền; mất mạng; thao tác lặp; múi giờ/HĐH; chỗ thiếu fail-closed (dễ đẩy dữ liệu hỏng hoặc nuốt lỗi ngầm).
3. **Phản Biện Thực Chiến (Devil's Advocate):** **điền Ma trận đối chiếu yêu cầu** cho từng `REQ-xx` (Bước 3); chỉ ra phần làm thừa ngoài mọi REQ; giả định ngầm; nguồn chân lý (Single Source of Truth) dễ lệch về sau; "chỗ nào đẹp trên giấy nhưng chạy thật sẽ khựng hoặc bị bỏ qua?".

## Bước 3: Tổng hợp và phân loại

Gộp kết quả các subagent, bỏ trùng. Nếu các subagent bất đồng, nêu cả hai ý và tự mở nguồn để phân xử.

### 3.1. Kiểm tính toàn vẹn của bằng chứng (bắt buộc)

Agent chính **mở lại bằng chứng của từng phát hiện** và hỏi: bằng chứng này có trực tiếp chứng minh kết luận không? Loại phát hiện nếu:
- Trích sai vị trí hoặc đoạn trích không tồn tại.
- Hiểu sai `REQ-xx` (đối chiếu lại lời gốc của người dùng).
- Suy luận vượt quá điều bằng chứng cho thấy.
- Khẳng định về định dạng/đặc tả nhưng không có `file:line` của code tiêu thụ thật (quy tắc 2.1) → hạ thành `[CHƯA XÁC MINH]`, không được xếp Blocker.
- Bằng chứng duy nhất là bản vá/commit trước do AI làm ra (quy tắc "Không tự xác nhận").

Ghi số phát hiện bị loại ở bước này vào báo cáo.

### 3.2. Ma trận đối chiếu yêu cầu (bắt buộc)

| REQ | Nội dung (rút gọn) | Loại | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| REQ-01 | … | BẮT BUỘC / NÊN CÓ / SUY RA | ✓ Đạt / ✗ Thiếu / ⚠ Lệch / ? Chưa kiểm được | vị trí / trích dẫn / lệnh |

Kèm một dòng **"Làm thừa"**: phần thành phẩm không thuộc REQ nào (nếu có). Mỗi `✗` hoặc `⚠` phải có một phát hiện tương ứng trong bảng phân loại bên dưới.

### 3.3. Phân loại

Chỉ giữ phát hiện đã qua 3.1, xếp vào bảng:

- **Blocker (Nghiêm trọng):** sai kết quả, hỏng hệ thống, làm đỏ/bỏ sót CI, vi phạm ràng buộc cốt lõi, không chạy được trong môi trường thực.
- **Warning (Cảnh báo):** trường hợp biên quan trọng chưa xử lý, thiếu fail-closed, rủi ro lệch đồng bộ khi mở rộng, dễ gây hiểu nhầm.
- **Nitpick (Gợi ý):** làm gọn/rõ/mượt hơn, không ảnh hưởng vận hành.

## Bước 4: Chốt trạng thái QC

Chốt đúng một trạng thái theo ngưỡng cứng:

**Blocker cấu trúc** là Blocker **không vá được cục bộ** (phải đổi hướng giải quyết, viết lại phần lớn, hoặc cần người dùng quyết lại yêu cầu) và thuộc một trong các loại:
- Sai mục tiêu bài toán (giải quyết vấn đề khác với yêu cầu gốc).
- Vi phạm một REQ `[BẮT BUỘC]` (do người dùng nêu rõ) hoặc một ràng buộc âm.
- Thiếu hơn 20% số REQ `[BẮT BUỘC]` (tính từ Ma trận 3.2; REQ `[NÊN CÓ]`/`[SUY RA]` không tính).
- Không thể chạy/dùng được trong môi trường đích.
- Dựa trên dữ liệu, file, API, tính năng hoặc **định dạng không tồn tại** (đặc tả không khớp code tiêu thụ thật).

Blocker vá được bằng sửa cục bộ (sai tên hàm, thiếu một nhánh xử lý, test không biên dịch…) **không phải** Blocker cấu trúc, dù chạm REQ `[BẮT BUỘC]` — dẫn tới NEEDS FIX, không phải REJECT.

- **REJECT (Trả lại làm lại):** có từ 1 Blocker cấu trúc loại "sai mục tiêu bài toán", hoặc từ 2 Blocker cấu trúc bất kỳ trở lên. → **Dừng, không tự vá.** Trình bày lý do + phương án làm lại đề xuất, chờ người dùng quyết.
- **NEEDS FIX (Cần sửa):** có từ 1 Blocker vá được, hoặc từ 1 Warning trở lên. → sang Bước 5.
- **PASS (Đạt):** 0 Blocker và 0 Warning. → báo cáo, liệt kê Nitpick (nếu có), kết thúc.

## Bước 5: Tự động vá trong hàng rào an toàn

1. **Tạo điểm quay lui trước khi sửa:**
   - Repo git: ghi lại `git status`; nếu có thay đổi chưa commit, tạo commit checkpoint `chore(con-do): checkpoint truoc khi va` (hoặc `git stash` nếu người dùng không muốn commit). Ghi lại mã commit để báo cáo.
   - Không phải repo git: sao lưu từng file sẽ sửa thành `<tên>.bak-con-do` cạnh file gốc.
   - Không tạo được điểm quay lui → chuyển sang Chỉ đọc, chỉ trình bày bản vá.
2. **Áp dụng bản vá cho mọi Blocker và Warning** (và Nitpick gọn nhẹ, không rủi ro) ngay trong lượt này.
3. **Hàng rào sạch (Clean-Fix):** chỉ sửa đúng chỗ đã nêu trong bảng. Không refactor lan man, không đổi phần ngoài phạm vi. Bản vá nào chạm điều kiện Read-Only (đầu file) → bỏ qua bản vá đó, đưa vào mục "Cần người dùng quyết".
4. **Tự kiểm tối thiểu:** chạy test / lint / kiểm tra cú pháp / build liên quan. Lệnh không tồn tại trong dự án → ghi `[CHƯA XÁC MINH]`, không bịa kết quả. Với prompt, kế hoạch, tài liệu (không có test): chạy lại Ma trận 3.2 cho các REQ bị ảnh hưởng.

## Bước 6: Kiểm sau vá bằng subagent mới (Vòng 2)

1. Gọi **1 subagent mới** (chưa thấy vòng trước), giao: Hồ sơ kiểm tra (gồm danh sách REQ) + bảng lỗi vòng 1 + diff bản vá. Không đưa lập luận của người vá.
2. Subagent ghi trạng thái từng lỗi: **Đã sửa / Chưa triệt để / Phát sinh lỗi hồi quy**, kèm bằng chứng.
3. Subagent **chạy lại toàn bộ Ma trận 3.2** để bắt hồi quy yêu cầu: REQ nào từ `✓` chuyển sang `✗`/`⚠` là lỗi hồi quy (Blocker hoặc Warning theo mức của REQ).
4. **Chống lặp:** khi đã sạch Blocker và Warning, chỉ ghi Nitpick mới nếu nó **do bản vá vòng trước gây ra**.
5. **Tối đa 2 vòng vá.** Sau vòng 2 còn Blocker/Warning → dừng, báo rõ lỗi tồn đọng, không vá tiếp.
6. **Chỉ được ghi PASS khi người kiểm vòng 2 xác nhận**, và PASS luôn kèm mức tin cậy: `PASS-L3`, `PASS-L2`, hoặc `PASS-L1 (độ tin cậy thấp — tự kiểm)`. Mức tin cậy cuối = mức thấp nhất giữa vòng 1 và vòng 2.

## Bước 7: Báo cáo cuối

Ngắn gọn, theo thứ tự:

1. Trạng thái cuối kèm mức tin cậy: `REJECT-Lx` / `NEEDS FIX → ĐÃ VÁ → PASS-Lx` / `NEEDS FIX → CÒN TỒN-Lx` / `PASS-Lx`.
2. Ma trận đối chiếu yêu cầu (bản cuối, sau vòng vá gần nhất).
3. Bảng lỗi: mức độ | bằng chứng | đã vá? | xác nhận vòng 2. Kèm số phát hiện bị loại ở bước 3.1.
4. Điểm quay lui: mã commit checkpoint hoặc danh sách file `.bak-con-do`.
5. Kết quả lệnh kiểm tra sau vá.
6. Mục "Cần người dùng quyết" (nếu có) và các nhãn `[CHƯA XÁC MINH]`.

## Lưu ý quan trọng

- **Không khen xã giao:** bỏ các câu kiểu "Nhìn chung bài làm rất tốt". Đi thẳng vào đối chiếu và chất vấn.
- **Không bịa lỗi cho đủ chỉ tiêu**, không đánh PASS cho phần chưa kiểm.
- **Ưu tiên lỗi có khả năng xảy ra thật** (CI vs. Local, đường dẫn, quyền, đồng bộ nguồn chân lý) hơn kịch bản lý thuyết xa vời.
- **Không đưa mật khẩu, khóa API, token** vào hồ sơ giao subagent hoặc báo cáo.
- Giọng văn thẳng thắn, sắc bén; mọi nhận xét phải có căn cứ.
