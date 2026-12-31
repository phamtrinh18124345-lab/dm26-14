# Bản nháp chương 5–6

## 5.1 Chuỗi

**Lựa chọn biểu diễn:** Trung vị độ dài chuỗi theo ngày (đạt / không đạt) là BBB 54 / 13, FFF 109 / 24. Gộp lặp liên tiếp rút còn 26 / 7 và 56 / 13. Chọn `day_collapsed` làm biểu diễn chính vì giữ thứ tự theo ngày và giảm lặp; `day`, `week`, `week_collapsed` dùng để đối chiếu. Gộp lặp làm mất thông tin cường độ, và chênh lệch độ dài giữa hai nhóm vẫn còn.

## 5.2 PrefixSpan

**Phân tích:**

- **Baseline:** hoạt động đơn lẻ đều có support cao hơn ở nhóm đạt. Chênh lệch lớn nhất là `quiz` (BBB 0,93 so với 0,56; FFF 1,00 so với 0,59). Riêng `url` ở BBB không khác biệt có ý nghĩa (p hiệu chỉnh 0,062).
- **Số mẫu theo minsup 0,2 / 0,3 / 0,4 / 0,5 (toàn bộ):**

| Học phần | day_collapsed | week_collapsed |
|---|---|---|
| BBB | 484 / 214 / 129 / 93 | 157 / 98 / 44 / 19 |
| FFF | 916 / 760 / 673 / 519 | 334 / 235 / 128 / 56 |

- **Độ dài mẫu trung bình (day_collapsed):** BBB 3,61 / 3,40 / 3,43 / 3,35; FFF 3,72 / 3,75 / 3,72 / 3,68.
- **Biểu diễn:** theo tuần cho ít mẫu hơn hẳn theo ngày; gộp lặp chỉ làm số mẫu giảm nhẹ.
- **Hai nhóm:** FFF, `week_collapsed`, minsup 0,5: nhóm đạt có 204 mẫu, nhóm không đạt chỉ có 8.
- **Chọn minsup = 0,2, độ dài tối đa 4:** giữ được mẫu của nhóm không đạt (chuỗi ngắn) mà mỗi mẫu vẫn đủ phổ biến. Giới hạn độ dài 4 có thể bỏ sót mẫu dài hơn.

## 5.3 Thuộc tính người học

## Nhận xét về thuộc tính người học
Tỷ lệ đạt trên toàn bộ lượt đăng ký (BBB / FFF):
- Trình độ: HE Qualification 59% / 59%, A Level 55% / 53%, dưới A Level 38% / 38%.
- Học lần đầu 50% / 50%; học lại 1 lần 38% / 35%; từ 2 lần 28% / 30%.
- Tín chỉ đang học: ≤60 là 51% / 52%, 61–120 là 44% / 45%, trên 120 là 31% / 33%.
- Tuổi: 0–35 là 44% / 46%, 35–55 là 54% / 51%. Nhóm trên 55 quá nhỏ (8 và 28 lượt).

Đây là quan hệ đi kèm, không phải nhân quả. Các thuộc tính này không được đưa vào chuỗi; chúng dùng để mô tả và chia nhóm khi so sánh mẫu (notebook 03).

## 3 gợi ý thiết kế học phần
Đây là các gợi ý nên thử nghiệm và đánh giá, không phải công thức để đạt.
1. **Đặt quiz ngắn sớm và đều, kèm liên kết về phần nội dung cần ôn.** Dựa trên các mẫu có quiz lặp lại và quiz → nội dung → quiz.
2. **Gắn chủ đề diễn đàn với từng bài học và quiz**, nhất là giữa khoá và trước thi.
3. **Cảnh báo sớm khi sinh viên ít ngày hoạt động hoặc chưa làm quiz**, để cố vấn liên hệ. Dựa trên chênh lệch độ dài chuỗi và support của `quiz`.

## Thuộc tính người học
10 mẫu đứng đầu mỗi học phần đều có support ở nhóm đạt cao hơn trong mọi nhóm tuổi, trình độ, số lần học lại và tín chỉ đủ lớn (220/220). Chênh lệch trung bình nhỏ hơn ở nhóm học lại từ 2 lần (BBB 0,16; FFF 0,13). Chưa kiểm định riêng từng nhóm và chưa kiểm soát độ dài chuỗi.

## Chương 6

## Trả lời Q1–Q5
**Q1. Sinh viên thường học theo trình tự nào?** BBB: quay lại homepage (`homepage -> homepage`: đạt 0,98, không đạt 0,68) và `homepage -> quiz` (0,92 / 0,53). FFF: đi qua lại giữa nội dung và trang chủ (`oucontent -> homepage`: 1,00 / 0,79).

**Q2. Mẫu nào nhiều hơn hẳn ở mỗi nhóm?** Ở minsup 0,2, mọi mẫu có ý nghĩa đều nghiêng về nhóm đạt, không mẫu nào nghiêng về nhóm không đạt. 30 mẫu đứng đầu của mỗi học phần và mỗi biểu diễn đều lặp lại được trên phần confirm.

**Q3. Cách biểu diễn ảnh hưởng thế nào?** Theo tuần cho ít mẫu hơn (BBB 283 so với 702; FFF 428 so với 1.609) và thứ tự mẫu đứng đầu thay đổi. Gộp lặp làm số mẫu giảm ít.

**Q4. Chuyển trạng thái khác nhau thế nào (đạt trừ không đạt)?** BBB: oucontent sang forumng +0,07, resource sang forumng +0,08, oucontent sang homepage −0,10. FFF: oucontent sang oucontent +0,12, quiz sang quiz +0,07, quiz sang forumng −0,06. Các ô liên quan `other`, `url` dựa trên loại ít gặp nên cần thận trọng.

**Q5. Mẫu thay đổi thế nào qua ba giai đoạn?** Growth rate cao nhất: BBB 3,5 (đầu), 6,0 (giữa), 4,4 (trước thi); FFF 3,8, 7,1, 6,4. Đầu khoá mẫu nổi bật có `quiz`; về sau `forumng` xuất hiện nhiều hơn. Số sinh viên không đạt còn hoạt động giảm mạnh (BBB 2.726, 1.509, 726; FFF 3.247, 1.813, 851) nên không so sánh trực tiếp giữa các giai đoạn.

## Giới hạn
- **Độ dài chuỗi:** ở tầng chuỗi ngắn nhất, hiệu support gần 0 (BBB tối đa 0,06; FFF tối đa 0,02). BBB tăng theo tầng (tầng dài nhất 0,12 đến 0,29), FFF nhỏ ở cả ba tầng (tối đa 0,06). Phần lớn tương phản gắn với việc nhóm đạt học nhiều ngày hơn.
- **Bỏ Withdrawn:** growth rate cao nhất giảm (BBB 10,6 còn 6,8; FFF 6,9 còn 4,7) nhưng 30 mẫu đứng đầu vẫn lặp lại được.
- Mỗi ngày chỉ giữ loại có nhiều click nhất; hòa thì chọn theo tên. Không có thứ tự trong ngày.
- Một sinh viên có thể học nhiều lượt, trong khi Chi-bình phương giả định quan sát độc lập.
- Kết quả chỉ áp dụng cho sinh viên có tương tác và là liên hệ thống kê, không phải nhân quả.

Bảng 10 mẫu: `outputs/muoi_mau_chon_loc.csv`.
