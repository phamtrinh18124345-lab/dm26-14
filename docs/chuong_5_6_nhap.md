# Nháp chương 5–6

## Chương 5. Thực nghiệm và kết quả

Khai phá trên 70% sinh viên (discovery), kiểm tra lại trên 30% còn lại (confirm). Hai học phần BBB và FFF được phân tích riêng.

### 5.1 Chuỗi
| Học phần | Nhóm | Số chuỗi | Trung vị (ngày) | Trung vị (ngày, gộp lặp) |
|---|---|---|---|---|
| BBB | đạt | 3752 | 54 | 26 |
| BBB | không đạt | 2743 | 13 | 7 |
| FFF | đạt | 3648 | 109 | 56 |
| FFF | không đạt | 3263 | 24 | 13 |

### 5.2 Số mẫu theo minsup (`day_collapsed`, toàn bộ)
| minsup | 0,2 | 0,3 | 0,4 | 0,5 |
|---|---|---|---|---|
| BBB | 484 | 214 | 129 | 93 |
| FFF | 1186 | 763 | 673 | 518 |

### 5.3 Mẫu phổ biến (`day_collapsed`, support đạt / không đạt)
| Học phần | Mẫu | Đạt | Không đạt |
|---|---|---|---|
| BBB | homepage -> homepage | 0,978 | 0,676 |
| BBB | homepage -> homepage -> homepage | 0,942 | 0,533 |
| BBB | homepage -> quiz -> homepage | 0,900 | 0,463 |
| FFF | oucontent -> homepage | 0,998 | 0,785 |
| FFF | oucontent -> homepage -> oucontent | 0,996 | 0,675 |
| FFF | oucontent -> homepage -> oucontent -> homepage | 0,989 | 0,582 |

### 5.4 Mẫu tương phản
Ở cả 8 bảng (2 học phần, 4 biểu diễn), mọi mẫu khai phá được đều có p hiệu chỉnh < 0,05 và không mẫu nào nghiêng về nhóm không đạt.

| Học phần | Mẫu (`day_collapsed`) | Đạt | Không đạt | Growth rate | Confirm |
|---|---|---|---|---|---|
| BBB | quiz -> oucontent -> quiz -> resource | 0,233 | 0,022 | 10,6 | 9,2 |
| FFF | quiz -> quiz -> quiz -> other | 0,253 | 0,041 | 6,1 | 7,1 |

Toàn bộ mẫu được chọn đều lặp lại trên confirm: 240/240 (bảng top), 60/60 (bỏ Withdrawn), 180/180 (theo giai đoạn).

### 5.5 Độ dài chuỗi và Withdrawn
Hiệu support (đạt trừ không đạt) của 15 mẫu theo ba tầng độ dài:

| Học phần | Ngắn | Trung bình | Dài |
|---|---|---|---|
| BBB | -0,001 đến 0,058 | 0,06 đến 0,15 | 0,12 đến 0,29 |
| FFF | -0,010 đến 0,025 | 0,002 đến 0,075 | -0,002 đến 0,060 |

Bỏ Withdrawn, growth rate cao nhất giảm: BBB 10,6 còn 6,8; FFF 6,1 còn 4,5.

### 5.6 Chuyển trạng thái (xác suất đạt trừ không đạt)
BBB: oucontent sang forumng +0,07; resource sang forumng +0,08; oucontent sang homepage -0,10. FFF: oucontent sang oucontent +0,12; quiz sang quiz +0,07; quiz sang forumng -0,06. Hình: `outputs/heatmap_BBB.png`, `outputs/heatmap_FFF.png`.

### 5.7 Theo giai đoạn (growth rate cao nhất)
| Học phần | Đầu | Giữa | Trước thi |
|---|---|---|---|
| BBB | 3,5 | 6,0 | 4,4 |
| FFF | 3,8 | 7,1 | 6,4 |

## Chương 6. Phân tích

**Q1.** Mẫu phổ biến nhất chủ yếu là quay lại homepage (BBB) và xen kẽ oucontent với homepage (FFF). homepage có thể chỉ là điều hướng nên ít ý nghĩa sư phạm.

**Q2.** Mẫu tương phản đứng đầu có quiz xen với oucontent, resource, forumng và đều nghiêng về nhóm đạt. Không tìm được mẫu đặc trưng cho nhóm không đạt.

**Q3.** `day` và `day_collapsed` cho kết quả đứng đầu gần giống nhau; theo tuần cho ít mẫu hơn hẳn và thứ tự mẫu khác.

**Q4.** Khác biệt chuyển trạng thái nhỏ hơn nhiều so với khác biệt support: phần lớn ô chênh dưới 0,1.

**Q5.** Growth rate cao nhất ở giai đoạn giữa. Số sinh viên không đạt còn hoạt động giảm dần (BBB 2726, 1509, 726; FFF 3247, 1813, 851) nên không so sánh trực tiếp giữa các giai đoạn.

**Nhận xét chung.** Phần lớn tương phản gắn với độ dài chuỗi: không có mẫu nào nghiêng về nhóm không đạt, và chênh lệch giảm mạnh khi so trong cùng tầng độ dài. Kết quả confirm lặp lại được nhưng không loại được nhiễu này, vì phần confirm cũng có cùng chênh lệch độ dài.

## Giới hạn
Quan hệ đi kèm, không phải nhân quả. Không có thứ tự trong ngày. Chỉ giữ một hoạt động mỗi ngày hoặc tuần. Mẫu dài tối đa 4. Sinh viên không có tương tác bị loại. Dữ liệu của một đại học ở Anh.
