# izumi-skills — Single Source of Truth (SSOT)

Kho quản lý tập trung toàn bộ **40 skill đã chuẩn hóa** dùng chung cho 3 trợ lý:
- **Nagi** (Gemini App — Cloud)
- **Izumi** (Antigravity — Windows Local)
- **Aoi** (Hermes Agent — Windows Local)

Mọi skill nằm phẳng tại `skills/<skill-name>/SKILL.md` (kèm `references/`, `rules/`, `assets/` nếu có). Các skill vendor mặc định của Hermes (~44 skill) đã được lọc bỏ.

## 1. 20 Skill lõi dùng chung (Nagi + Izumi + Aoi + Composio Skills)

| Nhóm | Skill | Ghi chú bản chuẩn |
|---|---|---|
| Quy trình & QC | `plan-care`, `dau-gau`, `can-than`, `con-do`, `visual-render-qc` | `con-do` đã hợp nhất đầy đủ 7 bước của Nagi + §2.5 Windows repo gate & §2.6 QC skill từ Aoi; `visual-render-qc` kiểm 3 tầng (cấu trúc → pixel delta → vision cận cảnh) |
| Sản xuất bài giảng IZUMI | `director`, `coder`, `builder`, `rigger`, `compositing-and-staging`, `kich-ban`, `remotion-best-practices` | Chuẩn `IZUMI_STUDIO_RUST` Chặng 8+ (`STYLE-INVARIANTS.md`, 6 Native Moves, `LivingStageBackdrop`, Advisory PR #169/#172); `compositing-and-staging` khóa framing bust-up & hòa sắc nhân vật–sân khấu |
| Sprite nhân vật | `izumi-layered-sprite`, `izumi-sprite-generator` | Kèm `assets/anchor-7.png` và `references/` |
| Lập trình & Nghiên cứu | `brainstorm-phan-mem`, `code-implementer`, `repo-auditor`, `rust-skills`, `lung-suc` | `rust-skills` dùng bản 426 dòng (thêm rule #5 + `references/vietnamese-text-normalization.md` & `image-cli-pipeline.md`) |
| Khảo thí JLPT | `qbank-ra-de` | Quy trình QBank MCP + `textts` v2.0.0 + PTC |

## 2. 20 Skill cục bộ (chỉ giữ trên GitHub cho Aoi & Izumi)

- **10 skill từ Aoi (Hermes Local):** `agent-persona`, `ci-red-triage`, `composio`, `izumi-lesson-drive-import`, `izumi-lesson-runner`, `izumi-studio-rust-pr`, `izumi-talk-rules`, `local-gate-audit`, `repo-asset-diagnostic`, `tailnet-ops`.
- **10 skill từ Izumi (Antigravity Local):** `1-clone-all`, `cmp`, `composio-cli`, `dep-loan`, `find-skills`, `grill-me`, `plll`, `supabase`, `supabase-postgres-best-practices`, `update-all`.

## 3. Đồng bộ nhanh trên Windows (Aoi & Izumi)

Clone hoặc cập nhật repo này về máy Windows, sau đó đồng bộ trực tiếp vào thư mục skill của Aoi và Izumi:

```powershell
# Cập nhật repo chuẩn từ GitHub
git -C D:\AI\izumi-skills pull --ff-only
```

Khi sửa hoặc nâng cấp bất kỳ skill nào, luôn sửa trên `miyagitaisuki/izumi-skills` (`main`) trước, rồi kéo về máy Windows và đồng bộ lên Nagi / Composio để tránh lệch phiên bản.
