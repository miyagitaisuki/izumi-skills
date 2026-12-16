---
name: windows-startup-audit
description: Quét startup Windows, đọc trạng thái, đề xuất mục nên tắt
version: 1.0.0
author: Aoi
license: MIT
metadata:
  hermes:
    tags: [windows, startup, maintenance, powershell]
    related_skills: []
---

# Startup audit trên Windows

## When to Use
- Người dùng muốn dọn/giảm ứng dụng tự khởi động trên Windows, hỏi "cái nào nên tắt", "startup nhiều quá", hoặc yêu cầu quét app khởi động cùng Windows.
- Cần biết mục nào đang bật thật (không chỉ nằm trong Run) và tác dụng nếu tắt.
- Không dùng cho: tạo task/scheduled job một lần, sửa registry rời, hay tối ưu RAM tổng thể.

## Nguyên tắc luôn bật
- Mặc định chỉ ĐỌC và ĐỀ XUẤT. Chỉ tắt/bỏ mục khi người dùng chỉ định; không tự sửa Run key hay Startup folder.
- Mỗi khuyến nghị phải kèm bằng chứng: đường dẫn thực thi, publisher, trạng thái chữ ký, trạng thái bật/tắt hiện tại. Thiếu dữ kiện -> nhóm "cần xác định", không đoán.
- Luôn có mục "giữ" kèm lý do: bảo mật (SecurityHealth/Defender), âm thanh (Realtek), IME nhập tiếng Việt, gateway/agent của người dùng, VPN cần truy cập từ xa.
- Lọc nhiễu trước khi báo: task dịch vụ Windows/Office (Defender, Office C2R, DirectX, language pack) không phải ứng viên tắt.
- Trạng thái bật/tắt phải đọc từ `StartupApproved`, không suy từ việc Run value tồn tại.

## Quy trình
1. Thu thập ĐỦ 4 nguồn (không nguồn nào đầy đủ):
   - `Get-CimInstance Win32_StartupCommand` — chỉ để đối chiếu nhanh: không có trạng thái bật/tắt, không có chữ ký, và lặp theo hive (SYSTEM/.DEFAULT).
   - Registry Run/RunOnce: `HKCU\...\Run`, `HKCU\...\RunOnce`, `HKLM\...\Run`, `HKLM\...\RunOnce`, `HKLM\SOFTWARE\WOW6432Node\...\Run`, `HKLM\...\Policies\Explorer\Run`. Liệt kê TẤT value name, không chỉ (Default).
   - Startup folder: per-user `[Environment]::GetFolderPath('Startup')` và `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup`. `.lnk` phải giải bằng COM `WScript.Shell` (TargetPath/Arguments) — `Get-ChildItem` chỉ cho đường dẫn shortcut.
   - Scheduled Task có trigger Logon/Boot: `Get-ScheduledTask | ? State -ne Disabled | ? { $_.Triggers | ? CimClassName -in 'MSFT_TaskLogonTrigger','MSFT_TaskBootTrigger' }` + `Actions`. Nhiều app chỉ sống ở đây (OneDrive, updater, RTSS).
2. Đọc trạng thái thật: `HKCU\...\Explorer\StartupApproved\Run` và `\StartupFolder`. Byte đầu: 02/06 = bật, 03 = tắt. Không có record = mặc định bật (không phải "không rõ").
3. Loại bỏ mồ côi: StartupApproved có thể còn tên không còn value Run/StartupFolder (app đã gỡ). Đối chiếu lại với danh sách Run thực tế trước khi báo; mồ côi không ảnh hưởng, chỉ dọn cho gọn.
4. Giải đường dẫn thực thi: expand env var (`%windir%`), bỏ ngoặc kép, lấy exe trước tham số. Nếu là `wscript.exe`/`mshta` chạy script -> payload là file .vbs/.js bên cạnh; ghi rõ là script chưa ký, đừng báo "không xác định".
5. Enrich: `VersionInfo` (Company/Product/FileDescription/Version) + `Get-AuthenticodeSignature` (Status, CN của signer). Unsigned/UnknownError = cần xác định, không đồng nghĩa độc hại.
6. Phân loại theo `references/startup-item-decision.md`, rồi báo bảng: mục | nguồn | đang bật/tắt | publisher/chữ ký | tác dụng nếu tắt | đề xuất.
7. Chỉ khi được cho phép mới thao tác (xem dưới).

## Công cụ
- `scripts/startup_scan.ps1` — quét Run/RunOnce, Startup folder và Scheduled Task logon/boot, đọc `StartupApproved`, enrich version/chữ ký, xuất CSV (bổ sung `Win32_StartupCommand` nếu cần đối chiếu). Chạy: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/startup_scan.ps1 -OutCsv <file.csv>`. Script xuất CSV đầy đủ (gồm task hệ thống) để tự lọc; bảng in ra chỉ để xem nhanh.

## Thao tác an toàn
- Cách mặc định: Settings -> Apps -> Startup, hoặc Task Manager -> Startup apps -> Disable. Viết vào `StartupApproved`, không uninstall, bật lại được.
- Startup folder: chuyển `.lnk` vào thư mục dự phòng thay vì xoá.
- Registry/Services: export key trước khi sửa; không sửa task hệ thống chỉ để "dọn".
- Sau khi đổi: reboot, đọc lại `StartupApproved`, kiểm tra âm thanh/IME/sync/cổng truy cập từ xa; hỏng thì bật lại mục tương ứng.

## Bẫy
- Đừng nhúng code PowerShell có `$`/`$_` vào chuỗi cho shell: wrapper POSIX mở rộng `$_` và cắt dấu `\` trong đường dẫn, lỗi trông như lỗi PowerShell. Ghi `.ps1` bằng công cụ file rồi chạy từ thư mục đó với tên tương đối.
- Đừng liệt kê cả task hệ thống như ứng viên tắt — lọc trước, bảng phải gọn để người dùng ra quyết định.
- Đừng kết luận "đang chạy" chỉ vì có process: mục đã tắt vẫn còn process do người dùng mở tay, và mục bật có thể chưa kịp start.
- Không kết luận theo tên: cùng một tên có thể là app hợp lệ hoặc mồ côi; phải có đường dẫn + chữ ký.
- Thứ tự đúng: quét -> đọc trạng thái -> lọc nhiễu/mồ côi -> enrich -> phân loại -> đề xuất -> (nếu được) thao tác -> kiểm tra lại. Báo đề xuất trước khi đổi.