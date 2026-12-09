# Smart Drink – Hệ khuyến nghị đồ uống cá nhân hóa

Ứng dụng Streamlit tiếng Việt, 6 trang, dùng nguyên bản Excel `data/drinks.xlsx` (15 món, 80 hồ sơ, 1500 tương tác). Không cần API key. Chỉ công khai repository nếu có quyền chia sẻ dữ liệu; mã người dùng không bảo đảm dữ liệu đã được ẩn danh đầy đủ.

## Chạy Windows
Cài Python 3.11 hoặc 3.12. Giải nén ZIP, mở thư mục chứa app.py, nhấp run_windows.bat hoặc chạy PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở http://localhost:8501.

## GitHub và Streamlit Cloud
1. Tạo repository tại https://github.com/new (private nếu dữ liệu chưa được phép công khai).
2. Upload nội dung đã giải nén, giữ nguyên thư mục data và .streamlit. app.py và requirements.txt ở gốc repository. Không upload ZIP, .venv hoặc secrets.
3. Mở https://share.streamlit.io/, đăng nhập GitHub, cấp quyền repository, Create app.
4. Chọn repository, branch main, Main file path app.py. Chọn Python 3.12 nếu có. Deploy.
5. Kiểm tra logs nếu lỗi. Chia sẻ URL .streamlit.app sau khi chạy thành công. Commit thay đổi trên GitHub để cập nhật.

## Mô hình
- Content-Based: chuẩn hóa số theo giá trị tối đa, thêm đặc trưng bù 1-x để biểu diễn độ gần mục tiêu, one-hot danh mục/khung giờ và TF-IDF hương vị. Cosine Similarity giữa hồ sơ và món. Nếu có lịch sử rating >=4, phối hợp 25% điểm tương đồng với vector trung bình các món thích. Tâm trạng ánh xạ bằng quy tắc, 30% mục tiêu tâm trạng và 70% sở thích gốc cho các thuộc tính có ánh xạ. Không có nhãn tâm trạng thật.
- Collaborative: user-user cosine trên ma trận rating trung bình đã trừ trung bình mỗi user; tối đa 15 hàng xóm có độ tương đồng dương, dự đoán rating bằng độ lệch có trọng số, fallback rating trung bình món. Chuẩn hóa rating từ 1–5 về 0–1.
- Hybrid: alpha * Content + (1-alpha) * Collaborative, mặc định alpha=0.6. Khách mới dùng Content cho Hybrid. Giá và giới hạn caffeine là bộ lọc cứng; caffeine mong muốn và calories là mục tiêu mềm. Điểm không phải xác suất.

## Đánh giá
Chia toàn cục theo thời gian 1200 train/300 test, 77 user có món liên quan (rating >=4). Cho phép gợi ý lại món đã dùng; đánh giá ranking toàn danh mục, không dùng tâm trạng vì không có nhãn. Hồ sơ được giả định có sẵn trước thời điểm chia; chưa xác minh giả định này hay nguồn gốc dữ liệu. Baseline là rating trung bình món. K=5, alpha=0.6 là mặc định, không tối ưu trên test. Kết quả không chứng minh hiệu quả thực tế. Nếu cần chọn alpha, tạo validation riêng trước mốc test.

## Kiểm thử
`python -m unittest discover -s tests` kiểm tra dữ liệu, điểm, fallback và đánh giá. Môi trường tạo ZIP chưa có Streamlit nên chưa chạy giao diện hoặc deploy thực tế. Ứng dụng chỉ đọc dữ liệu, không ghi phản hồi lâu dài.

## Bản sửa lỗi đọc dữ liệu
Đọc workbook bằng openpyxl, nhận diện GZIP theo byte đầu và giải nén trước khi đọc, kiểm tra định dạng và sheet. ZIP bản này chứa app.py ngay ở gốc. Nên tạo repository mới để tránh chạy nhầm mã Starbucks cũ. Không đổi đuôi file Excel thành CSV. Nếu dùng repository cũ, thay toàn bộ mã nguồn và chọn đúng branch/main file rồi reboot ứng dụng.
