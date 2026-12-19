# Rust core workspace & QC parity (IZUMI_BOOK)

## Workspace layout
- Root `Cargo.toml`: `[workspace] resolver = "2"`, members `crates/izumi-book-core`, `crates/izumi-book-cli`; `[workspace.package] version/edition/license = "MIT"`; `[workspace.dependencies]` shared.
- Core lib (`izumi-book-core`): `design.rs` (locked tokens/ThemePack/PageSpec/SectionKind/TableKind), `qc.rs` (OOXML audit via `zip` + `roxmltree`, `fancy-regex`, `serde_json`).
- CLI (`izumi-book-cli`, bin `izumi-book-rs`): `dump-tokens [--theme --page --sha256]`, `qc <docx> [--theme --page --allow-legacy --kanji-ceiling --require-brand --no-brand-check --no-thumb-tabs --warnings-file --json]`.
- `.gitignore`: `/target/`; commit `Cargo.lock`.

## Canonical SHA-256 snapshot
- `dump_tokens(theme, page)` builds JSON then canonicalizes: recursively sort object keys with `serde_json::Map` (enable `preserve_order` only if you also sort) so compact serialization is order-independent.
- `tokens_sha256` hashes `serde_json::to_string(&payload)` or `payload.to_string()` (Value Display is infallible → no expect).
- Unit test locks the digest constant for default theme+A4 (and B5 if contract asks); CLI test asserts `dump-tokens --sha256` equals core function and is 64 hex chars. Hex encode manually `format!("{byte:02x}")` to avoid extra crates.

## G9 strict clippy: fixes without allow()
Rejected in `--lib --bins`: `unwrap_used`, `expect_used`, `panic`, `todo`, `unimplemented`, `redundant_clone`, `clone_on_ref_ptr`, `dbg_macro`.
- Serialization result → `value.to_string()` (Display) instead of `serde_json::to_string(&value).expect(..)`.
- Regex compilation → `OnceLock<Result<Regex, String>>`; helper returns `Result<&'static Regex, String>` with `.as_ref().map_err(|e| e.to_owned())`; callers propagate `Err` into QC `errors` (never silently skip). `find_iter` items are `Result` — map errors into error strings too.
- Invariant lookup (role → tone) → exhaustive `match` to array index, not `.iter().find(..).expect(..)`.
- Clippy `field_reassign_with_default` in tests → `Fixture { field: .., ..Default::default() }`; `len() >= 1` → `!is_empty()`; digit grouping `9_467.716_535`.
- Test-only `unwrap/expect` are allowed via `clippy.toml` (`allow-*-in-tests = true`), production still banned.

## cargo-deny failures & fixes
- `error[unlicensed]` on workspace crates → add `license = "MIT"` in `[workspace.package]` and `license.workspace = true` per crate.
- `error[wildcard]` on path dep → add `version = "0.1.0"` next to `path`.
- Allowed list is in `deny.toml`; run `cargo deny check bans licenses sources` (advisories are non-blocking in CI).

## Python ↔ Rust QC parity
- Port `src/izumi_book/qc.py` 1-1: stats keys and order (`table_rows`, `cant_split_rows`, `cells_without_paragraph`, `section_headings`, `lesson_titles`, `lesson_banners`, `touching_tables`, `stray_empty_paragraphs`, `ruby_count`, `thumb_tab_headers`), then append Rust-only gate stats.
- Sample built by `examples/sample_lesson/build_sample_lesson.py` has NO `<w:kinsoku/>` in `word/settings.xml`. Kinsoku gate: explicit `w:val` in `0/false/off` → error; missing `settings.xml` → error; element absent → pass (ECMA-376 CT_OnOff default ON). Document this in code/tests; do not break REQ-03.
- Whitelist scopes that pass the real sample: colour/font checks on document + headers + footers; paragraph style check on `document.xml` only (headers/footers legitimately use `Header`/`Footer`); font whitelist = 4 ThemePack fonts; neutral colours `auto`, `FFFFFF`, `000000`; legacy 4 colours only with `--allow-legacy`; table grid sum tolerance ~5 dxa for python-docx cm rounding.
- Geometry: `tables` gridCol sum vs `content_width_cm * 1440 / 2.54` (A4 16.7 cm ≈ 9467.7 dxa; sample totals 9468/9469). B5 14.6 cm = 14.6*1440/2.54 ≈ 8277 dxa.
- Kanji ceiling: count single-row kanji-card tables (first cell fill in kanji fills set, base text 1 char) split by lesson banner tables; default 5, N3 `--kanji-ceiling 6`.

## Minimal DOCX fixture tests (real XML, no mocks)
Write zip entries via `zip::ZipWriter` + `SimpleFileOptions::default().compression_method(CompressionMethod::Deflated)`:
- `word/document.xml`: one GT_Section paragraph, one paragraph containing `<w:ruby>` (else warning "No ruby"), one table with `w:cantSplit`, cell paragraphs, theme colours/fonts; `w:sectPr` at end.
- `word/styles.xml`: at least GT_Section/GT_TableText name mapping.
- `word/fontTable.xml`: `w:name` for `UD Digi Kyokasho NP`, `NP-R`, `NP-B`.
- `word/settings.xml`: `<w:evenAndOddHeaders/>` + `<w:kinsoku/>`.
- `word/header1.xml` containing `ThumbTab 1`, `word/footer1.xml` containing `IZUMI BOOK`.
- Mutate ONE field per test (run_props, shd_fill, border_color, font_ascii, style_val, grid_widths, settings_xml, kanji_cards, flags) and assert exact error substring; clean fixture must pass PASS/0/0. 22 tests cover all gates.
- Fixture có nhiều hơn 1 bảng phải chèn một paragraph `GT_Spacer` (hoặc block có chữ) giữa các `w:tbl`; hai `w:tbl` liền kề bị bắt bởi luật `touching_tables` ("Word merges them into one grid"). Đừng bỏ `w:p` cuối cell trừ khi cố tình test lỗi `cells_without_paragraph`.
- Test `field_reassign_with_default` của Clippy: luôn khởi tạo `Fixture { field: val, ..Default::default() }` / `QcOptions { field: val, ..Default::default() }` thay vì gán từng trường lên `default()`.

## Commit, push & PR (khi hợp đồng cho phép)
- Tạo nhánh từ `origin/main` (`git fetch` trước), bằng `git checkout -b feat/...`.
- Stage đúng danh sách được phép: `git add Cargo.toml Cargo.lock crates .gitignore .github/workflows/ci.yml clippy.toml deny.toml`; KHÔNG `git add -A` (contracts/, docs plan untracked phải để ngoài PR).
- Commit: `git commit -F <scratch>/commit_msg.txt`; push bằng token-URL helper với refspec `refs/heads/<b>:refs/heads/<b>` (không `-u`).
- Mở PR: `gh api repos/miyagitaisuki/IZUMI_BOOK/pulls -f title="..." -F body=@<scratch>/pr_body.md -f head=<branch> -f base=main --jq '{number, html_url, state}'`.
- Poll check: `gh api repos/.../commits/<sha>/check-runs --jq '.check_runs[] | {name,status,conclusion}'` đến khi mọi check completed; sau đó `gh api .../pulls/<n> --jq '{state,merged,merged_at,merge_commit_sha}'` để báo trạng thái cuối.
- Sau push, agent/coordinator khác có thể tự merge PR và bắt đầu sửa working tree cùng lúc (ci.yml/scripts/tests chuyển M): chỉ báo, KHÔNG đụng/stage các file đó.

## Final evidence checklist
Run after last edit and paste real output:
```bash
cargo fmt --all -- --check
cargo clippy --workspace --lib --bins --locked -- -D warnings -D clippy::unwrap_used -D clippy::expect_used -D clippy::panic -D clippy::todo -D clippy::unimplemented -D clippy::redundant_clone -D clippy::clone_on_ref_ptr -D clippy::dbg_macro
cargo clippy --workspace --all-targets --locked -- -D warnings
cargo test --workspace --locked
cargo deny check bans licenses sources
cargo run -q --locked -p izumi-book-cli -- dump-tokens --sha256
python examples/sample_lesson/build_sample_lesson.py --out "<TEMP>/izumi_p1/izumi_sample.docx" --contracts-dir "<TEMP>/izumi_p1/izumi_contracts"
python -m izumi_book qc <sample> --require-brand "IZUMI BOOK"
cargo run -q --locked -p izumi-book-cli -- qc <sample> --require-brand "IZUMI BOOK"
python scripts/check_public_guardrails.py
python -m pytest -q
git status --short
git diff --stat
```
Do not commit/push when contract §5 says DỪNG CỨNG; report REQ table + deviations (e.g. kinsoku default semantics, contract version changes).

## Nghiệm thu pipeline mới & điều kiện xoá cổng cũ
- Pipeline mới chỉ phục vụ lesson có **Lesson Contract v1**: `bake` → `publish --target docx_student|docx_teacher|qbank|audio` → Rust `qc`. 12 cuốn local vẫn là đường legacy (`compose.py` → `python -m izumi_book qc`).
- Bằng chứng nghiệm thu tối thiểu (scratch riêng, `RS="$CARGO_TARGET_DIR/debug/izumi-book-rs.exe"`):
  - `"$RS" bake ... --new-registry --out-dir $T/baked` → `publish` đủ 4 target → mỗi target PASS 0/0; `docx_student`/`docx_teacher` qua `render_check.py` (OK, 15 trang, 0 ERROR); `"$RS" preflight ... --strict --json` PASS.
  - `--require-illustrations` phải exit 1 và liệt kê cue thiếu (vd `1-01, 1-03, 2-01`); tìm ảnh theo `--assets-dir` → `$IZUMI_BOOK_EXTERNAL_ASSETS` → `<repo>/assets`.
  - Rust `qc` + Python `qc` trên cùng DOCX mới: cả hai passed 0/0; so parity CHỈ dùng `passed/errors/warnings` vì `stats` Rust là superset (thêm `color_violations`, `font_violations`, `style_violations`, `geometry_violations`, `kanji_cards`, `kinsoku_explicit`) — đừng assert equality cả JSON.
  - Chứng minh cổng Rust chặt hơn cổng cũ: mở zip DOCX, thay 1 `w:color w:val="<hex>"` bằng `123456`, rezip → Rust `qc` FAIL (`Color whitelist ...`), Python `qc` vẫn PASS (qc.py không kiểm màu/font/style whitelist).
- **Trạng thái cổng mới (tính đến `main@0108058`, PR #34–#37):** Đã hoàn tất codify màu 12/12 cuốn (Rust strict `qc` PASS 12/12 0/0), test parity `qc` + whitelist + E2E `publish` trong `tests/test_parity_rust_py.py`, dispatch `izumi-book-rs publish --target qbank|audio` sang JSON manifest (#35), đưa `izumi-book-rs qc` làm cổng chính thức (#36), và sửa `classify_table` giữ `b07` = 87 trang (#37). **Việc duy nhất còn chờ:** thầy xác nhận CI ổn định để chạy bước 3 (xóa hẳn wrapper deprecated `python -m izumi_book qc`; vẫn tạm giữ `qc.py` nếu test nội bộ còn import), cùng mở rộng mẫu N4/N3 qua Lesson Contract v1 khi soạn `b14–b21`.
