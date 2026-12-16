---
name: tailnet-ops
description: 'Use when checking Tailnet reachability or serving ports.'
version: 1.0.1
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tailscale, tailnet, networking, vpn, diagnostics]
    related_skills: []
---

# Tailnet Ops

## When to Use

- Thiết bị báo offline nhưng chưa rõ tunnel hay app lỗi.
- Cần mở một cổng local cho thiết bị khác trong cùng tailnet.
- App trỏ vào URL tailnet/Funnel nhưng báo unreachable/unauthorized.

Chẩn đoán kết nối giữa các thiết bị trong cùng tailnet và mở dịch vụ cho thiết bị khác, theo thứ tự tầng lỗi từ thấp lên cao.

## Quy trình chẩn đoán (dừng khi tìm ra tầng lỗi)

1. `tailscale status` — xem máy nào online/offline, IP nào thuộc máy nào, Funnel đang bật ở đâu.
2. `tailscale ping --c=3 <ip-đích>` từ máy mình — ping thông = tunnel sống; lúc này mọi báo "offline" đều là chuyện tầng app, không đụng tới mạng nữa.
3. `tailscale netcheck` — chỉ chạy khi ping rớt hoặc chậm: kiểm tra UDP, DERP gần nhất, latency.
4. Key expiry khi app báo logout: `tailscale status --json` xem `KeyExpiry`/`lastseen` từng peer — key còn hạn mà app vẫn báo offline thì lỗi nằm ở phiên đăng nhập trong app, không phải mạng.
5. Ping thông mà app vẫn lỗi: hỏi app đang trỏ vào endpoint nào, đối chiếu `tailscale serve status` (phục vụ trong tailnet) và `tailscale funnel status` (công khai internet) — địa chỉ Funnel và địa chỉ dashboard là hai thứ khác nhau; mở thử URL bằng trình duyệt: 404/Unauthorized = sai endpoint, không phải sập mạng.

## Quy tắc mở dịch vụ

- Mở dịch vụ cho thiết bị khác chỉ trong tailnet: `tailscale serve --bg http://127.0.0.1:<port>`, rồi dùng địa chỉ MagicDNS trong tailnet — không bao giờ trỏ Funnel vào dashboard nội bộ, Funnel phơi ra toàn internet.
- Trước khi serve, đọc cả `serve status` lẫn `funnel status`: serve cùng hostname:443 gỡ Funnel đang có mà không hỏi — báo user trước khi chạy; cần giữ cả hai thì serve cổng khác (vd 8443) rồi dựng lại Funnel.
- App cần đăng nhập qua browser: sau khi serve, Sign In with Browser một lần từ thiết bị đó.
- Kiểm chứng phía mình sau khi mở: `tailscale serve status` thấy dòng serve mới + `gateway status` + `webapp --status` + probe endpoint từ tailnet (đúng backend trả trang login mới tính).
- Kê lại topology cũ cho thiết bị mới thì verify lại từ đầu, không kê từ trí nhớ — serve/funnel có thể đảo sau restart: đủ cả 4 (`serve status`, `gateway status`, `webapp --status`, probe `:8443/login`) mới chỉ URL.
- Loopback `http://127.0.0.1:<port>` chỉ dùng được ngay trên host chạy service; mọi máy khác trong cùng tailnet phải dùng `https://<host>.tail...ts.net:<serve-port>` với cùng một credential.
- App mobile đòi username/password: provider phải tồn tại trên host TRƯỚC (vd `dashboard.basic_auth` đã đặt) và service đã restart để nhận config mới — config đổi mà chưa restart thì gate vẫn chặn dù serve đúng; phân biệt 401 kèm trang login của đúng backend với 401 của nhầm backend.

## Bẫy thường gặp

- Đăng nhập web admin console không đăng nhập app trên điện thoại — app mobile phải login riêng ngay trong app, duyệt auth ở đó.
- iOS có nhiều cấu hình VPN (1.1.1.1, Opera, Proton...) nhưng chỉ một active — kiểm tra đúng profile Tailscale được chọn và trạng thái Connected trước khi đụng tới tailnet.
- Key expiry tính bằng năm mà app vẫn báo offline thì bỏ qua hướng key, chuyển sang kiểm tra URL endpoint trong app.
- Mở URL bằng trình duyệt qua tailnet mà gặp 404/Unauthorized thì đã tới nơi — sai endpoint hoặc thiếu đăng nhập, đừng kết luận sập mạng; chỉ khi login gate trả trang đăng nhập (401 + provider) mới là đường đi đúng.
- Fingerprint responder trước khi tuyên bố gate hoạt động: cùng một URL có thể trả về backend khác nhau (302 về /login + header uvicorn của dashboard thật vs JSON {"error":...} của bridge lạ) — 401 của nhầm backend không chứng minh gì, phải thấy đúng backend mới tính.
- Khi serve/funnel tự đảo về cấu hình cũ sau restart: một bridge local khác (kiểu file config riêng giữ tunnel+publicUrl) đang giành cùng hostname — tìm chủ tunnel trước khi serve lại; cho dashboard cổng riêng (vd 8443) để cùng tồn tại thay vì giằng co cổng 443, và kiểm tra lại serve status sau mọi restart.
