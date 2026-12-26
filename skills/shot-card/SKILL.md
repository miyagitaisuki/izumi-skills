---
name: shot-card
description: "Thêm hoặc nâng cấp Shot Card dùng chung (apps/opencut/apps/intro/src/lesson/cards): khung thẻ card-chrome, file mô tả .card.toml, catalog, ảnh mẫu 16:9 và 9:16. Dùng khi người dùng nhờ làm thẻ mới, làm đẹp thẻ cũ, sửa font/màu thẻ hoặc dựng lại thư viện ảnh mẫu. KHÔNG dùng để chọn thẻ khi soạn bài (dùng `director`) hay ráp thẻ vào bài (dùng `coder`)."
---

# shot-card

## Thêm thẻ mới

1. Viết `cards/<ExportName>.tsx`. Khung, tiêu đề, dấu đúng/sai, lưới và hiệu ứng hiện lấy từ `lesson/kit/card-chrome.tsx` (`CardSurface`, `CardHeader`, `CardMark`, `CardPill`, `CardNotice`, `cardReveal`, `cardGrid`, `cardJpText`, `cardViText`). Không tự vẽ khung riêng.
2. Export trong `cards/index.ts` và `lesson/custom-kit.ts`.
3. Thêm `cards/<ExportName>.card.toml` cạnh component (chép một file có sẵn): `id`, `export_name` trùng tên file, `tier`, `visual_role`, `aspect_support`, `anti_patterns`, `pacing`, `props_schema`. Không sửa Rust.
4. Thêm fixture vào `tests/visual-regression/fixtures.json`: 16:9 và 9:16, thêm biến thể nền tối và chữ dài nếu thẻ hỗ trợ.
5. Sinh lại catalog: `izumi catalog sync --tracked-only`. File mới phải `git add` trước, nếu không lệnh này bỏ qua.
6. Dựng ảnh mẫu, chạy trong `apps/opencut/apps/intro`:
   - `bun run tests/visual-regression/runner.ts --out-dir <thư mục tạm>` (không kèm `--filter`, thiếu thẻ nào thì bước sau báo lỗi)
   - `bun run tests/visual-regression/gallery.ts <thư mục tạm>`
7. Cập nhật số lượng và tên thẻ trong skill `coder`, `director`.

## Luật hình

- Màu chỉ lấy từ `C` (`lesson/theme.tsx`) và `DESIGN.md`; không viết hex tay. Điểm ngữ pháp dùng xanh, đỏ chỉ cho dấu chấm bài và lỗi sai.
- Tiêu đề không dùng serif: người dùng đã chê lệch với phần còn lại và chọn Inter.
- Chuyển động là hàm của `useCurrentFrame()`. Mốc hiện chữ (`atSec`) lấy theo giọng đọc.
- Xem bằng mắt cả 16:9 lẫn 9:16, nền sáng lẫn tối. Test xanh không chứng minh thẻ đẹp.

## Kiểm

`bunx tsc --noEmit`, `bun test src/lesson`, `izumi catalog sync --check --tracked-only`, `cargo test -p izumi-gate`. Gate báo `SHOT_CARD_UNKNOWN` khi bài dùng thẻ không có trong `catalog/shot_registry.json`.

Mẫu tham khảo: `QuizChoiceCard`, `VocabGridCard`, `ConjugationMorphCard` (PR #281).
