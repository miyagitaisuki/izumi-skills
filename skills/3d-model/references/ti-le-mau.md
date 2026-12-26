# Tỉ lệ mẫu, nhịp chuyển động và giấy phép

Trục: y lên, +z ra trước, x dương là bên trái của nhân vật.

## Giấy phép từng mẫu

| Mẫu | Nguồn | Được làm |
|---|---|---|
| Seia | https://sketchfab.com/3d-models/blue-archive-seia-swimsuit-animation-797b74823c0f47b78b9323942d86fb64, CC BY-NC-SA 4.0; tên xương và tên file cho thấy là dữ liệu trích từ game | Chỉ đo số và nhịp. Không chép gì |
| Miyako | "Blue Archive - Miyako" (https://skfb.ly/oMwwH) by Loyalists, CC BY 4.0 (http://creativecommons.org/licenses/by/4.0/) | Học kỹ thuật, đo số. Ghi công khi nhắc đến |
| Alice (VRoid) | Người dùng tự làm bằng VRoid Studio (xác nhận 2026-12-25). Bản sao ở `workspace/backups/ref-3d/vroid-alice/` | Đo số, học kỹ thuật. Dùng lại lưới hoặc texture chỉ khi người dùng bảo |
| SDcharav | sasamin, BOOTH | Được sửa và dùng thương mại; không phân phối lại dữ liệu model |
| MMD Yuuka | gói MMD | Không dùng: cấm thương mại, có nội dung người lớn |

## Seia: chuẩn chibi (mét)

- Đỉnh tóc 0,933; đỉnh đầu 0,866; cằm 0,6144. Khoảng 2,9 đầu kể cả tóc. Thế nghỉ chữ A, tay chếch xuống khoảng 40°.

| Khớp (bên trái) | x | y | z |
|---|---|---|---|
| Hông giữa | 0 | 0,343 | 0,038 |
| Đùi / gối / cổ chân | 0,061 / 0,073 / 0,087 | 0,343 / 0,185 / 0,045 | 0,038 / 0,033 / −0,006 |
| Gốc ngón chân | 0,083 | 0 | 0,035 |
| Cột sống / ngực / đầu | 0 | 0,435 / 0,501 / 0,632 | – / 0,034 / 0,010 |
| Xương đòn / vai | 0,033 / 0,074 | 0,561 | 0 |
| Khuỷu / cổ tay | 0,167 / 0,252 | 0,481 / 0,408 | 0,002 / 0,011 |

- **Bán kính:** bắp tay 0,031 → 0,022; đùi trước–sau 0,062/0,052 → 0,031/0,043; ống chân phía trước 0,022 → 0,018, bắp chân phía sau 0,045 → 0,022 (khối bắp lệch ra sau trục); cổ 0,027.
- **Mắt** (đơn vị `u` = 0,0917, từ giữa mắt tới cằm): hai tròng cách nhau 1,23u; mảng mắt 0,42 × 0,55u; mảng mắt xoay ra ngoài 20–25°. Mắt ngang tầm 0,706, miệng 0,644, mày 0,757–0,775.
- **Mặt nghiêng** (đơn vị 0,1097; y tính xuống từ 0,724; độ lùi so với chóp mũi): −1,0: 0,074; −0,6: 0,030; −0,2: 0,086; 0: 0,143; 0,3: 0,136; 0,46: 0 (chóp mũi); 0,6: 0,053; 0,8: 0,153; 0,97: 0,276. Trán nhô ngang mũi, hốc mắt lõm rõ, cằm chỉ lùi nhẹ.
- **Nửa bề ngang mặt:** −0,6: 0,99; −0,2: 1,03; 0,4: 1,01; 0,6: 0,83; 0,8: 0,62; 0,97: 0,13.
- **Chỏm tóc sát đầu** (y: trước / sau / nửa ngang; đây chỉ là lớp trong): 0,90: 0,102/−0,12/0,083; 0,84: 0,13/−0,167/0,129; 0,80: 0,129/−0,176/0,138; 0,72: –/−0,164/0,119.

- **Khối tóc đầy đủ, kể cả lọn hai bên, không kể tai** (y: bề ngang cả hai bên): 0,90: 0,171; 0,86: 0,250; 0,82: 0,345; 0,78: 0,404; 0,74: 0,400; 0,70: 0,421; 0,66: 0,463; 0,62: 0,525; 0,58: 0,526; 0,54: 0,538; 0,50: 0,550; 0,46: 0,513; 0,42: 0,501. Bản 3 lấy nhầm số của chỏm tóc làm bề ngang cả khối nên đầu bị hẹp.

### Nhịp chuyển động đo được

- **Đi:** 1,267 giây cho 2 bước. Hông nhún 2,3 cm hai lần mỗi vòng: thấp nhất khi chạm gót, cao nhất khi hai chân lướt qua nhau. Hông lắc ngang ±0,8 cm, xoay ±8,5°; ngực xoay ngược ±6,6°. Đầu gần như đứng yên (≤ ±0,5°). Gối luôn gập 11–65°. Gót nhấc trước, mũi chân rời sau. Cẳng tay trễ hơn bắp tay khoảng 0,1 vòng.
- **Chạy:** 0,667 giây; gối 13–121°; ngực ±17° ngược hông.
- **Đứng chờ:** vòng 2 hoặc 5 giây; gối gập 10–28°; ngực và đầu nghiêng ±1,3°, đầu trễ khoảng 0,2 vòng.
- **Chớp mắt:** khoảng 0,21 giây, mày hạ nhẹ; 2 lần trong 5 giây, không đều nhau.
- **Tóc:** biên độ tăng dần theo đốt, khoảng 1 : 1,3 : 2 : 2,4, đốt sau trễ hơn đốt trước.

## Miyako: chuẩn dáng người lớn hơn cho podcast

Cao H = 1,554 m; cằm 0,846H, khoảng 6,5 đầu. Số dưới đây chia cho H.

- **Khớp (x, z sâu, y cao):** hông 0,053 / – / 0,532; gối 0,058 / −0,010 / 0,303; cổ chân 0,071 / 0,013 / 0,039; vai 0,067 / 0,005 / 0,792; khuỷu 0,142 / 0,008 / 0,691; cổ tay 0,215 / 0,001 / 0,584; gốc ngón 0,547; đầu ngón khoảng 0,51; cột sống 0,560, 0,613, 0,667, 0,741, cổ 0,827, đầu 0,846–0,866.
- **Thân (nửa ngang / trước / sau):** 0,54: 0,092/0,051/0,028; 0,60: 0,078/0,065/0,025; 0,70: 0,060/0,065/0,022; 0,78: 0,10/0,048/0,036.
- **Bán kính:** bắp tay 0,021 → 0,017; cẳng tay 0,017 → 0,011; đùi 0,042 → 0,028; ống chân trước 0,025, bắp sau 0,035 → 0,013.
- **Đầu** (`u` = 0,0923 m, mắt cao 1,407, cằm 1,3146): tròng 0,31 × 0,39u, cách nhau 1,03u; chóp mũi ở +0,30u; nửa ngang mặt −0,6: 0,99, 0: 0,90, 0,5: 0,73, 0,9: 0,27; gáy cách mũi 2,18u.
- **Kỹ thuật học được:** pháp tuyến đầu tỏa từ một tâm; tròng mắt là mảnh riêng đặt trước lòng trắng; chớp mắt bằng shape key; ngón tay 3 đốt.
- File này không có chuyển động. Nhịp đi dùng nguyên tắc của mẫu Seia nhưng bước dài và nhún ít hơn.

## Alice (VRoid): mẫu dáng người lớn của người dùng

Model VRoid của người dùng (tóc dài, váy xanh tạp dề), tên "Alice" đặt theo bộ váy. H = 1,356 m tính đến đỉnh đầu (tóc 1,368 m); cằm 0,850H, khoảng 6,6 đầu. Số dưới đây chia cho H.

- **Khớp (x, z sâu, y cao):** hông 0,052 / 0,001 / 0,532; gối 0,052 / −0,004 / 0,317; cổ chân 0,052 / −0,020 / 0,063; vai 0,069 / −0,017 / 0,802; cột sống 0,593, 0,667, 0,738, cổ 0,827, đầu 0,869.
- **Độ dài** (thế nghỉ chữ T, tay ngang ở y 0,802): bắp tay 0,141; cẳng tay 0,136; bàn tay 0,093; đùi 0,215; ống chân 0,254.
- **Thân (nửa ngang / trước / sau):** 0,54: 0,081/0,056/0,060; 0,60: 0,079/0,073/0,039; 0,70: 0,067/0,077/0,029; 0,74: 0,076/0,081/0,043; 0,78: 0,076/0,055/0,050.
- **Bán kính:** bắp tay 0,024 → 0,018; cẳng tay 0,020 → 0,013; đùi 0,050 → 0,028; bắp chân phía sau 0,053 → 0,024, phía trước 0,015 → 0,022.
- **Đầu** (`u` = 0,080 m, mắt cao 1,232, cằm 1,152): tròng 0,35 × 0,44u, cách nhau 0,83u; chóp mũi ở +0,38u; nửa ngang −0,6: 0,96, 0: 1,08 (có thể gồm tai), 0,5: 0,83, 0,9: 0,33; gáy cách mũi 2,43u.

### Kỹ thuật học được

- **4 lưới** (tam giác): thân 10 188, quần áo 4 503, mặt 8 280, tóc 23 604.
- **Mắt** tách vật liệu: lòng trắng, tròng, đốm sáng, viền mắt, mi, mày.
- **72 morph mặt:** 57 `Fcl_*` (cả mặt, mày, mắt, miệng, răng) và 15 khẩu hình `VRC.v_*`. Không dùng các morph `Angry`.
- **Xương:** ngón tay 3 đốt; tóc 10 chuỗi (7 chuỗi 3 đốt, 3 chuỗi 5 đốt); váy 24 chuỗi 3 đốt chia 6 vùng (trước, bên, sau, mỗi bên trái phải); 28 bộ va chạm.
- Không có animation: nhịp chuyển động lấy theo mẫu Seia.

GLB (`alice.glb`) đã bỏ tam giác thân dưới váy; số thân, tay, chân đo từ lưới gốc trong `alice-goc.xroid`. Chỉ xuất số, không render thân khi bỏ quần áo.

## Đo mẫu mới

- Đọc GLB bằng thư viện chuẩn (JSON chunk + accessor), không cần thư viện ngoài. Vài lưới không gắn xương (`JOINTS_0` không có): phải có nhánh dự phòng.
- Vị trí nút trong chuyển động có thể ở thang 0,01: so với thế nghỉ trước khi dùng.
- Khớp "mắt" trong rig thường không nằm giữa mảng mắt: đo theo lưới, không theo khớp.
- Chỉ xuất số, đầu, bàn tay, khung xương. Không render thân mặc đồ hở.
