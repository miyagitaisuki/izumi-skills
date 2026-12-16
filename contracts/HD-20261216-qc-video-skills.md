HỢP ĐỒNG GIAO VIỆC HD-20261216-qc-video-skills — QC & Nâng Cấp 4 Skill Video IZUMI
[1] MỤC TIÊU & PHẠM VI
- Mục tiêu: Đưa 4 skill (director, coder, kich-ban, remotion-best-practices) đạt chuẩn quản trị 9 điểm.
- Được sửa: 4 skill trên, README.md, scripts/sync-skills.ps1, bản Nagi | Cấm đụng: builder/rigger/visual-render-qc, sprite, LOCAL_NEWER Aoi.
[2] REQ ĐẠT/HỎNG (rớt 1 [BẮT BUỘC] = FAIL)
- REQ-01 [BẮT BUỘC] (R1): Bảng chấm hiện trạng ĐẠT/HỎNG 4 skill trước khi sửa — Kiểm: đọc SKILL.md gốc.
- REQ-02 [BẮT BUỘC] (R2-R3): Đủ 4 mục tác động (ước lượng) + Overlap Audit (100% xóa, >=70% merge, <30% giữ) — Kiểm: mục Governance & đối chiếu cặp.
- REQ-03 [BẮT BUỘC] (R4): 100% skill có Sources mở ngoài đã đọc thật + license & ranh giới clean-room — Kiểm: mở URL/repo nguồn.
- REQ-04 [BẮT BUỘC] (R5-R6): Đủ Type, Reusability, Dependency Risk+fallback, 5 trường Agent Contract & tài liệu bảo trì — Kiểm: grep/đọc SKILL.md.
- REQ-05 [BẮT BUỘC] (R7-R8): YAML hợp lệ, references tồn tại, PS 5.1-safe, số skill khớp skills/README/sync-skills.ps1 — Kiểm: list_directory + read_file.
- REQ-06 [BẮT BUỘC] (R9): /con-do L3 PASS (0 Blocker), push main, sync-skills.ps1 -Mode Pull & update Nagi — Kiểm: báo cáo con-do + git hash + exit 0.
[3] CẤM (ràng buộc âm)
- CẤM-01: Bịa URL/nguồn ngoài, tự viết theo cảm tính, hoặc copy code từ repo thiếu license/GPL/AGPL.
- CẤM-02: Cắt bớt nội dung kỹ thuật cốt lõi của IZUMI_STUDIO_RUST hoặc ghi đè 6 file LOCAL_NEWER của Aoi.
- CẤM-03: Chạy git clean -fdx hoặc báo PASS khi chưa qua /con-do L3 độc lập sau lần sửa cuối.
[4] BẰNG CHỨNG KHI NỘP
- Chạy SAU lần sửa cuối: bảng hiện trạng + URL nguồn đã đọc + báo cáo /con-do L3 + commit hash + log sync.
- Bảng khai REQ-01..06: ĐẠT/HỎNG/BLOCKED + bằng chứng (chỉ là lời khai).
[5] ĐIỂM DỪNG & NGHIỆM THU
- Chặng 1 (REQ-01..04) → cổng tự kiểm → Chặng 2 (REQ-05..06) chạy liền mạch (Plan Lock đã duyệt).
- Không làm được: ghi BLOCKED + lý do; khai ĐẠT sai = vi phạm nặng.
- Nghiệm thu: /con-do đọc file này, kiểm từng REQ và CẤM.
