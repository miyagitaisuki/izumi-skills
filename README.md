# izumi-skills

**Single Source of Truth (SSOT)** cho toàn bộ bộ kỹ năng (`SKILL.md` + tài nguyên đi kèm) dùng chung giữa 3 trợ lý:

- **Nagi** — Trợ lý trên Gemini App (Cloud) + bản gương trên **Composio Skills** (`miyagitaisuki_workspace`)
- **Izumi** — Trợ lý Antigravity (Windows local)
- **Aoi** — Bot Hermes Agent v1.0.2 (Windows local, `HERMES_HOME`)

## Cấu trúc chuẩn trên nhánh `main`

```text
izumi-skills/
├── README.md
├── .gitignore
└── skills/
    └── <skill-name>/
        ├── SKILL.md          # Bắt buộc (YAML frontmatter: name, description + hướng dẫn)
        ├── scripts/          # Tùy chọn
        ├── references/       # Tùy chọn
        └── assets/           # Tùy chọn
```

> Lưu ý: Bản gương trên **Composio Skills** lưu duy nhất tệp `SKILL.md` (tối đa 64 KB/skill). Mọi script/tài nguyên cục bộ đi kèm được quản lý đầy đủ tại repo này.

## Quy trình gộp ban đầu (đang thực hiện)

1. **Nhánh `import/local-aoi-izumi`**: Aoi gom toàn bộ thư mục skill hiện có trên máy Windows (của Aoi và Izumi) đặt tạm vào:
   - `staging/aoi/<skill-name>/...`
   - `staging/izumi/<skill-name>/...`
   rồi đẩy lên nhánh `import/local-aoi-izumi` và mở Draft PR vào `main`.
2. **Đối chiếu 3 bên**: Nagi đọc Draft PR, so sánh diff giữa `staging/aoi/`, `staging/izumi/` và 16 skill hiện có của Nagi, lập bảng chênh lệch để thầy duyệt bản chuẩn nhất.
3. **Chốt SSOT lên `main`**: Đưa toàn bộ bản đã duyệt vào `skills/<skill-name>/`, xóa thư mục `staging/`, sau đó:
   - **Aoi & Izumi**: `git pull` repo này về máy local và trỏ thư mục skill về `skills/` (hoặc đồng bộ 1 chiều từ đây).
   - **Composio Skills (`miyagitaisuki_workspace`)**: Nagi đẩy toàn bộ `skills/*/SKILL.md` lên làm bản gương đám mây.
   - **Nagi (Gemini App)**: Cập nhật đồng bộ song song các skill gốc của Nagi khớp 100% với `main`.

## Luật vận hành sau khi chốt

- **Một nguồn sửa duy nhất:** Mọi thay đổi skill đều commit/PR vào `main` của `izumi-skills` trước, rồi mới đồng bộ ra máy local và Composio/Nagi.
- **Không lưu bí mật:** Tuyệt đối không đưa API key, token, mật khẩu hoặc đường dẫn chứa thông tin nhạy cảm vào `SKILL.md`.
