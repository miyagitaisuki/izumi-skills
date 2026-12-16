# Audit Playbook — ma trận lệnh & khung báo cáo

Dùng khi cần lệnh cụ thể cho từng trục hoặc khi cần khung báo cáo. SKILL.md có quy trình; file này là chi tiết thao tác, không lặp lại toàn bộ quy trình.

## 1. Inventory

```bash
# tracked vs working tree
git ls-files | wc -l
git status --short
git log -1 --oneline
git count-objects -vH

# code-only LOC (loại target/node_modules/model/fixture)
pygount --format=summary \
  --folders-to-skip=".git,node_modules,target,dist,build,.venv,__pycache__,models,data" .
```

- Ghi riêng `.rs/.py/.ts/.tsx` khỏi `.json/.svg/.mp4/.png`; JSON fixture không phải code.
- Đếm test: `grep -rn --include=*.rs -E '#\[(tokio::)?test\]|#\[proptest\]' ... | wc -l`.
- Nếu repo lớn, chọn 2–3 subsystem trọng điểm, không cố quét hết khi không cần.

## 2. Ma trận theo trục

| Trục | Lệnh/nguồn | Kết luận | Bằng chứng |
|---|---|---|---|
| Kiến trúc | `cargo metadata`, `cargo tree`, script arch, `rg` import | vòng phụ thuộc/lớn module/ranh giới | output PASS/FAIL + `file:line` |
| Reliability | tách prod/test; đếm `unwrap/expect/panic/unsafe`; kiểm timeout/cleanup | invariant hay lỗi; chỗ cần fail-closed | số lượng theo file + ngữ cảnh |
| Hiệu năng | file/module lớn; `rg "std::fs|thread::sleep|clone"` trong async; profiler nếu có | cấu trúc hoặc đo được | nếu không profiler: ghi "chưa đo" |
| Bảo mật | `git ls-files` secret/.env; `git grep` key pattern; `.gitignore`; `cargo deny`; sink shell/path | dữ liệu/khoá/rủi ro commit | `file:line`, không in secret |
| Maintainability | test vs coverage; TODO; manifest vs dependency dùng; EOL | nợ thực vs tô hồng | số liệu + `file:line` |

## 3. Policy-vs-enforcement

1. Tìm rule trong `AGENTS.md`/README, ghi `file:line`.
2. Tìm lệnh CI/script tương ứng, ghi `file:line`.
3. So sánh: cờ có được truyền? script có default strict? exit code khi warning?
4. Ghi rõ: rule nói blocking nhưng chỉ warning → finding về kiểm soát; code có invariant hợp lệ → không phải lỗi.
5. Không claim "code sai" nếu chỉ là rule tài liệu; không claim "CI ổn" nếu rule nói đỏ.

## 4. Khung báo cáo

- Header: repo/branch/HEAD/ngày/phạm vi/trạng thái working tree.
- 1. Tóm tắt: bảng quy mô tracked vs working tree, code LOC vs data/fixture; điểm mạnh; rủi ro; đã chạy/không chạy.
- 2. Kiến trúc & ràng buộc: crate/package, dòng chảy, vùng frozen, quy tắc/CI.
- 3. Phát hiện: ID | mức | phát hiện | bằng chứng | tác động | khắc phục; kèm "Làm thừa" và `[CHƯA XÁC MINH]`.
- 4. Quick Wins: effort, finding ID, done when.
- 5. Đầu vào `brainstorm-phan-mem`: 5–7 câu hỏi theo nhóm.
- Luôn có "Phạm vi & giới hạn": exit code, lỗi môi trường, thứ không kiểm được.

## 5. Calibration

- **P0:** active data loss/security/outage, có trigger/bằng chứng.
- **P1:** nợ lớn hoặc điểm nghẽn có đường dẫn sự cố credible; không chỉ "có thể tốt hơn".
- **P2:** nợ thật nhưng giới hạn, không chặn việc hiện tại.
- **P3:** hygiene/đặt tên/tài liệu.
- Không có trigger/impact → hạ cấp hoặc `[CHƯA XÁC MINH]`; 0 P0/P1 là kết quả hợp lệ.
