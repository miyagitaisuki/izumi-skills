# Bảng phân loại mục khởi động

Dùng cho bước 6 của quy trình. Mỗi dòng trả về một kết luận mặc định; lệch điều kiện thì nêu rõ điều kiện.

| Loại mục | Dấu hiệu nhận biết | Khuyến nghị | Hệ quả nếu tắt |
|---|---|---|---|
| Bảo mật / tray Windows | `SecurityHealth`, `SecurityHealthSystray`, publisher Microsoft, trong `System32` | **Giữ** | Mất tray dashboard bảo mật; cảnh báo giảm (không tắt Defender itself) |
| Service âm thanh driver | `RtkAudUService`, `Realtek`, `DriverStore`, `-background` | **Giữ** | Dễ mất tiếng hoặc mất thiết lập audio |
| IME nhập tiếng Việt | `EVKey`, `IME`, `ibus`, `fcitx`, file trong `D:\SW\EVKEY` | **Giữ** | Không gõ được Tiếng Việt |
| Gateway/agent/script tự viết của người dùng | `.vbs`/`.js` trong Startup folder, không có publisher, tên gợi ý agent/toàn phần | **Giữ** (nhờ người dùng xác nhận) | Mất kết nối tác nhân/script đó. Là script chưa ký — nêu rõ trước khi tắt |
| Sync cloud đang dùng | `OneDrive`, `GoogleDriveFS`, Dropbox/Box, có dấu hiệu đang đồng bộ | **Giữ nếu dùng**; nếu không dùng thì tắt **cả các đường vào trùng nhau** (Run entry + task logon) | Mất sync/tình trạng file offline; đôi khi phải kiểm tra lại quyền truy cập thư mục |
| Updater nền của app | `GoogleUpdaterTaskUser*`, `opera_autoupdate`, tên chứa `Updater`/`Update` | **Tắt được** | Cập nhật vẫn xảy ra qua app/tool riêng; có thể chậm hơn |
| Launcher game / app xã hội | Steam, Battle.net, EpicGamesLauncher, HoYoPlay, Zalo, uTorrent, Discord | **Tắt được**, bật lại khi cần | Phải mở tay lần đầu; download/update vẫn làm được khi app chạy |
| Monitor máy in / driver helper | `EPPCCMON`, `EPLTarget\*`, `E_*YATIN4E.EXE`, `E1YATIDRE.EXE`, model máy in trong tham số | **Tắt** nếu không theo dõi job in | Mất thông báo trạng thái/log in; in vẫn bình thường |
| VPN / tunnel | `Tailscale.lnk`, `tailscale-ipn`, Proton VPN, WireGuard tray | **Giữ nếu cần truy cập từ xa**; service (`tailscaled`) thường chạy riêng nên nút tray là tuỳ chọn | Mất UI/tray; tunnel có thể vẫn chạy nếu service bật |
| Overlay / hook game | `RTSS`, `RivaTuner`, `Afterburner`, `IGCC` | **Giữ nếu dùng OSD/overlay**; tắt nếu không | Mất OSD; RTSS là driver-level hook nên có thể xung đột app khác |
| Không rõ publisher / không chữ ký | `CompanyName` rỗng, `Signature` = `NotSigned`/`UnknownError` | **Cần xác định trước** — không khuyến nghị tắt/không khuyến nghị giữ | Không đủ cơ sở; tra đường dẫn, publisher file, hoặc hỏi người dùng |
| Mồ côi trong `StartupApproved` | Tên có trong `StartupApproved` nhưng không có value Run/StartupFolder tương ứng | **Không phải mục khởi động** — không đưa vào bảng đề xuất; dọn tùy chọn | Không có gì (app đã gỡ) |
| `desktop.ini` lẫn trong Startup folder | Tên `desktop.ini`, không phải shortcut | **Xoá/dọn được** | Không có gì |

## Quy tắc chọn khi chưa chắc
- Không có dữ kiện (path không tồn tại, không chữ ký, publisher rỗng) -> nhóm **cần xác định**, không xếp vào nên tắt.
- Mục vừa cài hôm nay / vừa cập nhật -> để nguyên, đừng đề xuất tắt ngay (có thể cần để app ghi cấu hình).
- Hai mục cùng ứng viên (Run + Task logon) -> chỉ nêu **một** khuyến nghị gộp, đừng báo người dùng tắt đôi.
- Không đề xuất tắt mục mà không nói phản ứng ngược: IME, âm thanh, bảo mật, truy cập từ xa.
