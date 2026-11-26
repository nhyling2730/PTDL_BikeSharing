# GỢI Ý TRÌNH BÀY BẢO VỆ ĐỒ ÁN (CÁ NHÂN)

## Dàn ý trình bày 6–8 phút
1. Giới thiệu vấn đề thực tế: số lượt thuê xe biến đổi theo thời gian và điều kiện thời tiết tại Washington, D.C.
2. Nguồn dữ liệu UCI 2011–2012, 731 dòng theo ngày, 16 cột; nêu rõ hạn chế dữ liệu cũ.
3. Notebook 01: kiểm tra thiếu/trùng/outlier, giải thích vì sao không tự loại các ngày thời tiết bất thường.
4. Notebook 02: xu hướng 2011–2012, nhóm thời tiết, biểu đồ tương quan.
5. Notebook 03: hồi quy đơn & đa biến, chia 80% đầu / 20% cuối theo thời gian, MAE/RMSE/R².
6. Rút ra kết luận và giới hạn: có liên hệ thống kê nhưng chưa chứng minh tác động nhân quả.

## Câu hỏi có thể gặp
**Tại sao chọn hồi quy, không phải phân loại?** Vì `cnt` là số lượt thuê liên tục/đếm, cần dự đoán độ lớn thay vì nhãn nhóm.

**Tại sao không dùng `casual`, `registered`?** Vì `cnt = casual + registered`. Đó là thông tin của kết quả sau khi quan sát, nếu dùng sẽ gây rò rỉ dữ liệu.

**Tại sao không chia dữ liệu ngẫu nhiên?** Vì mục tiêu là dự đoán các ngày về sau, nên phải huấn luyện bằng ngày cũ và đánh giá trên ngày mới.

**Vì sao R² của hồi quy đơn âm?** Do mô hình dự đoán các ngày test tệ hơn điểm dự báo bằng trung bình của chính tập test; nhiệt độ đơn lẻ không giải thích đủ sự biến đổi theo thời gian.

**Mối liên hệ thời tiết có phải quan hệ nhân quả?** Không. Đây là dữ liệu quan sát; các yếu tố mùa, ngày làm việc, phát triển dịch vụ và sự kiện khác có thể tác động.

**Vì sao không xóa hết outlier?** Các ngày đặc biệt có thể là quan sát thật và quan trọng đối với vận hành, xóa dựa trên ngưỡng tùy ý có thể làm sai lệch kết quả.

**Dữ liệu ngày (day.csv) khác gì dữ liệu giờ (hour.csv)?** day.csv có 731 quan sát (mỗi ngày 1 dòng); hour.csv có 17.379 dòng (mức giờ), khó hơn một chút và có biến `hr`.

**Mô hình có áp dụng cho Washington, D.C. năm 2026 được không?** Không thể mặc nhiên áp dụng. Cần dữ liệu mới để huấn luyện và kiểm tra tính dịch chuyển dữ liệu (data drift).

## Kiểm tra trước khi nộp
- [ ] Đổi trang bìa đúng họ tên, MSSV, lớp, giảng viên.
- [ ] Chạy `py download_data.py` rồi `py run_all.py` với dữ liệu thật.
- [ ] Mở ba notebook, Run All và lưu output sau khi chạy.
- [ ] So sánh kết quả thực tế trong results/tables/model_metrics.csv với báo cáo.
- [ ] Thay hoặc bổ sung ảnh charts/ từ results/figures cho phù hợp yêu cầu thầy.
- [ ] Trích dẫn UCI DOI trong báo cáo và slide.
- [ ] Đừng trình bày dữ liệu 2011–2012 là số liệu của năm hiện tại.
