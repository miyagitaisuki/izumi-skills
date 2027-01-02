# izumi-skills — Single Source of Truth (SSOT)

Kho quản lý tập trung toàn bộ **57 skill đã chuẩn hóa** dùng chung cho 3 trợ lý:
- **Nagi** (Gemini App — Cloud)
- **Izumi** (Antigravity — Windows Local)
- **Aoi** (Hermes Agent — Windows Local)

Mọi skill nằm phẳng tại `skills/<skill-name>/SKILL.md` (kèm `references/`, `rules/`, `assets/` nếu có). Các skill vendor mặc định của Hermes (~44 skill) đã được lọc bỏ.

## 1. 38 Skill lõi dùng chung (Nagi + Izumi + Aoi + Composio Skills)

| Nhóm | Skill | Ghi chú bản chuẩn |
|---|---|---|
| Quy trình & QC | `plan-care`, `dau-gau`, `can-than`, `con-do`, `cmp`, `visual-render-qc` | `con-do` hợp nhất 7 bước + §2.5/§2.6; `cmp` đã nâng lên CoreSkills; `visual-render-qc` chuẩn hóa 3 tầng QC + anime compositing (MIT) |
| Combo Maintain Repo | `combo-repo-debt`, `combo-gate-fix`, `combo-repo-refactor` | 3 pipeline điều phối nối chuỗi maintain repo (audit/gate/plan -> khóa hợp đồng -> code + Rust -> `con-do` -> `cmp`) |
| Sản xuất bài giảng & Thế giới IZUMI | `director`, `coder`, `builder`, `rigger`, `kich-ban`, `worldbuilder`, `remotion-best-practices`, `threejs`, `len-video`, `kho-asset`, `live2d-podcast`, `san-khau-25d`, `shot-card` | Chuẩn `IZUMI_STUDIO_RUST` Chặng 8+; `worldbuilder` quản trị SSOT đa vũ trụ `worlds/<universe_id>/` cho 4 lane (`podcast`/`choukai`/`lesson`/`story`, tham khảo MIT `oh-story-claudecode`, nối `get_world_brief`/`check_world_continuity`/`close-episode`); `builder` kèm `references/blender-lighting-and-framing.md` (MIT); `rigger` v1.5 kèm `references/psd2live-mcp-and-moc3.md` |
| Nhân vật 2D & 3D | `izumi-layered-sprite`, `izumi-sprite-generator`, `character-3d`, `3d-bieu-cam`, `3d-kiem`, `3d-model`, `3d-npr`, `3d-toc`, `chibi`, `nagi-3d` | Sprite 2D kèm `assets/anchor-7.png` & `references/`; cụm 3D chuẩn hóa cho Blender/Three.js (`character-3d`, `chibi`, `nagi-3d`) |
| Lập trình & Nghiên cứu | `brainstorm-phan-mem`, `code-implementer`, `repo-auditor`, `rust-skills`, `lung-suc` | `rust-skills` dùng bản 426 dòng (thêm rule #5 + `references/vietnamese-text-normalization.md` & `image-cli-pipeline.md`) |
| Cảnh điện ảnh | `canh-dien-anh` | Mở đầu, cao trào, phần kết: MossYume, AnyPaint vẽ bù nền, đổi mắt và miệng mượt, tách lớp Three.js. Luật: `IZUMI_STUDIO_RUST/docs/mau-bai/CANH-DIEN-ANH.md` |
| Khảo thí JLPT | `qbank-ra-de` | Quy trình QBank MCP + `textts` v2.0.0 + PTC |

## 2. 19 Skill cục bộ (chỉ giữ trên GitHub cho Aoi & Izumi)

- **11 skill từ Aoi (Hermes Local):** `agent-persona`, `ci-red-triage`, `composio`, `izumi-book`, `izumi-lesson-drive-import`, `izumi-lesson-runner`, `izumi-studio-rust-pr`, `izumi-talk-rules`, `local-gate-audit`, `repo-asset-diagnostic`, `tailnet-ops`.
- **8 skill từ Izumi (Antigravity Local):** `composio-cli`, `dep-loan`, `find-skills`, `grill-me`, `plll`, `supabase`, `supabase-postgres-best-practices`, `update-all`.

## 3. Đồng bộ nhanh trên Windows (Aoi & Izumi)

Clone hoặc cập nhật repo này về máy Windows, sau đó đồng bộ trực tiếp vào thư mục skill của Aoi và Izumi:

```powershell
# Cập nhật repo chuẩn từ GitHub
git -C D:\AI\izumi-skills pull --ff-only
```

Khi sửa hoặc nâng cấp bất kỳ skill nào, luôn sửa trên `miyagitaisuki/izumi-skills` (`main`) trước, rồi kéo về máy Windows và đồng bộ lên Nagi / Composio để tránh lệch phiên bản.
