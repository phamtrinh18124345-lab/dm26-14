# DM26-14: Mẫu tuần tự trong hành vi học trực tuyến (OULAD)

So sánh trình tự học của sinh viên đạt (Pass/Distinction) và không đạt (Fail/Withdrawn).

**Trạng thái:** đã hoàn thành mã, thực nghiệm trên OULAD (BBB, FFF) và bản nháp chương 5–6 cho tuần 1–3.
## Chạy
1. Python 3.10+: `pip install -r requirements.txt`
2. Tải OULAD và đặt `studentVle.csv`, `vle.csv`, `studentInfo.csv`, `courses.csv` vào `data/` (xem `data/README.md`).
3. `python tests/test_dm14.py`
4. Chạy lần lượt 3 notebook trong `notebooks/`. Kết quả nằm ở `outputs/`.

## Cấu trúc
- `src/dm14.py`: nạp dữ liệu, dựng chuỗi, PrefixSpan tự cài, mẫu tương phản, ma trận chuyển
- `notebooks/`: 01 (tuần 1), 02 (tuần 2), 03 (tuần 3)
- `docs/`: đề xuất, từ điển dữ liệu, nháp chương 5–6, khai báo AI
