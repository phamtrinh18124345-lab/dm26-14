# Đề xuất đồ án DM26-14

## Bài toán
Biểu diễn hành vi mỗi sinh viên thành chuỗi loại hoạt động theo thời gian, khai phá mẫu tuần tự và tìm khác biệt giữa nhóm đạt và không đạt. Trọng tâm là phát hiện trình tự, không phải dự đoán. Người dùng tri thức: giảng viên thiết kế học phần, cố vấn học tập.

## Câu hỏi khai phá
1. Sinh viên thường học theo những trình tự nào?
2. Mẫu nào nổi bật ở nhóm đạt, mẫu nào ở nhóm không đạt?
3. Cách biểu diễn chuỗi ảnh hưởng thế nào đến mẫu tìm được?
4. Chuyển đổi giữa các loại hoạt động khác nhau thế nào giữa hai nhóm?
5. Mẫu thay đổi thế nào qua các giai đoạn học phần?

## Dữ liệu
OULAD (CC BY 4.0): studentVle, vle, studentInfo, courses. Thu gọn còn 2 học phần đông sinh viên (dự kiến BBB, FFF), phân tích riêng từng học phần.

Hạn chế: click được tổng hợp theo ngày nên không có thứ tự trong ngày; nhiều loại hoạt động hiếm; sinh viên rút sớm có chuỗi ngắn; dữ liệu của một đại học ở Anh, không khái quát cho Việt Nam.

## Phương pháp
- Phần tử chuỗi: loại hoạt động nhiều click nhất trong ngày hoặc tuần, có hoặc không gộp lặp liên tiếp.
- Chỉ xét ngày 0 đến hết học phần. Gộp loại chiếm dưới 1% bản ghi thành `other`.
- Baseline: tương phản từng hoạt động đơn lẻ (không xét thứ tự).
- PrefixSpan, minsup 0.2–0.5, độ dài tối đa 4.
- Tương phản: growth rate (làm trơn 0.5), chi bình phương, Benjamini–Hochberg.
- Ma trận chuyển (mỗi sinh viên trọng số bằng nhau), phân tích 3 giai đoạn.

## Cách chia dữ liệu và chỉ số
Chia theo id_student: 70% discovery (khai phá, chọn mẫu), 30% confirm (kiểm tra lại một lần), seed 42. Chỉ số: support, số mẫu, độ dài mẫu, growth rate, p-value hiệu chỉnh, hiệu xác suất chuyển.

## Kế hoạch và phân công
| Tuần | Công việc | Phụ trách |
|---|---|---|
| 1 | Dữ liệu, EDA, chuỗi | _(tên)_ |
| 2 | Baseline, PrefixSpan, lưới minsup | _(tên)_ |
| 3 | Tương phản, chuyển trạng thái, giai đoạn | _(tên)_ |
| 4 | Diễn giải, báo cáo, slide | Cả nhóm |

Link Git: _(điền)_
