# ĐỒ ÁN PHÂN TÍCH DỮ LIỆU – WASHINGTON D.C. BIKE SHARING

**Tên đề tài**: Phân tích xu hướng sử dụng xe đạp công cộng và mối liên hệ với thời tiết tại Washington, D.C. (Mỹ), giai đoạn 2011–2012; ứng dụng hồi quy tuyến tính để dự đoán số lượt thuê mỗi ngày.

## Điểm tương đồng với final.zip tham khảo
- Giữ bố cục **báo cáo cuối kỳ 5 chương**: giới thiệu, cơ sở lý luận, phương pháp, kết quả, kết luận.
- Có notebook làm sạch dữ liệu kiểu `data_clean.ipynb` (chia theo từng bước) và thêm notebook EDA + hồi quy.
- Có hồi quy tuyến tính **đơn biến và đa biến**, đánh giá MAE, RMSE, R² giống tinh thần phần thực hành hồi quy của nhóm mẫu.
- Dữ liệu, đề tài và nội dung hoàn toàn mới; không sao chép báo cáo bạn khác.

## Nguồn dữ liệu
- Nguồn gốc học thuật: UCI Machine Learning Repository, dataset 275: https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- DOI: https://doi.org/10.24432/C5W894 (CC BY 4.0).
- Nếu UCI tải chậm, chương trình thử bản sao `day.csv` của Udacity tại GitHub; **nguồn gốc dữ liệu vẫn là UCI**.
- Dữ liệu thô gồm **731 ngày, 16 cột**. File **không được đưa vào ZIP** vì trong môi trường tạo dự án không kết nối tới máy chủ tải tệp; nó sẽ được tải tự động khi chạy trên máy có Internet.

## Cách chạy trên Windows + VS Code
1. Giải nén ZIP ra ổ D, mở folder bằng VS Code.
2. Trong Terminal chạy:

```powershell
py -m pip install -r requirements.txt
py download_data.py
py run_all.py
```

3. Sau khi chạy thành công:
   - `data/raw/day.csv`: dữ liệu thật tải về.
   - `data/processed/day_clean.csv`: dữ liệu sạch.
   - `results/figures/`: 8 biểu đồ PNG theo **dữ liệu thật**.
   - `results/tables/`: thống kê, hệ số hồi quy, bảng đánh giá.
4. Nếu muốn thao tác từng ô code như đồ án mẫu, mở **lần lượt**:
   - `notebooks/01_data_clean.ipynb`
   - `notebooks/02_eda.ipynb`
   - `notebooks/03_regression.ipynb`
   Chọn kernel Python cài `ipykernel` và nhấn **Run All** cho từng notebook.

## Mô hình và các lưu ý bảo vệ
- **Biến Y**: `cnt` tổng lượt thuê mỗi ngày. **Biến X**: nhiệt độ, độ ẩm, tốc độ gió, các yếu tố lịch và thời tiết.
- **Không sử dụng** `casual` hoặc `registered` để dự đoán `cnt` vì `cnt = casual + registered` (rò rỉ thông tin).
- **Chia dữ liệu theo thời gian** (80% đầu huấn luyện, 20% cuối kiểm tra); không xáo trộn.
- `season` và `weathersit` là **biến phân loại**: dùng one-hot thay vì coi mã 1/2/3/4 là cường độ liên tục.
- **Không tự động xóa các điểm ngoại lai hợp lệ**, vì những ngày cực ít người thuê có thể là các sự kiện thời tiết thật.
- Điểm số mô hình có thể chỉ áp dụng cho giai đoạn 2011–2012, không được xem là dự báo thời tiết/nhu cầu hiện tại.
- Báo cáo Word có **kết quả xác minh từ 731 dòng dữ liệu công khai** và bảng mô hình được tính độc lập; hãy chạy `run_all.py` và đối chiếu `model_metrics.csv` trước khi nộp.

## Hướng dẫn trình bày
- Báo cáo trong `report/Bao_cao_cuoi_ky_BikeSharing.docx`: có trang bìa để điền họ tên, MSSV, lớp, giảng viên; mục lục rút gọn; kết quả định lượng; công thức; hạn chế; tài liệu tham khảo.
- `report/Thuc_hanh_Hoi_quy_BikeSharing.docx`: phần giải thích đơn biến, đa biến, công thức đánh giá.
- Biểu đồ trong `report/` minh họa bằng **dữ liệu tổng hợp đã kiểm chứng**, thay bằng 8 biểu đồ `results/figures/` khi chạy project.

## Tính độc lập
Cấu trúc hướng theo tài liệu nhóm bạn nhưng phân tích, code và báo cáo đều được viết lại hoàn toàn. Chú ý ghi nguồn UCI, năm dữ liệu và cập nhật thông tin sinh viên.
