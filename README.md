# Hệ thống Quản lý Thư viện (Library Management System)

## Tổng quan
Đây là hệ thống quản lý thư viện toàn diện được xây dựng bằng **Python (Flask)** và **SQLite**. Dự án này là báo cáo cuối kỳ cho học phần Lập trình hướng đối tượng, tập trung vào việc áp dụng triệt để các Mẫu thiết kế (Design Patterns).

**Thông tin sinh viên:**
* **Họ và tên:** Đoàn Vĩnh Nhân
* **MSSV:** 20237376
* **Lớp:** 163629 - Nhóm 206A
* **GVHD:** TS. Vũ Thành Nam

## Các Design Pattern được áp dụng
Hệ thống tuân thủ nghiêm ngặt các nguyên lý OOP và sử dụng các mẫu thiết kế sau:

- **Singleton**: `ConfigurationManager`, `SessionManager` (Quản lý cấu hình và phiên làm việc).
- **Factory**: `UserFactory`, `ExportFactory` (Khởi tạo đối tượng người dùng và định dạng xuất báo cáo).
- **Strategy**: `SearchStrategy`, `FineStrategy`, `CirculationPolicy` (Chiến lược tìm kiếm, tính phạt và chính sách lưu thông).
- **Facade**: `LendingFacade` (Đơn giản hóa quy trình mượn/trả sách).
- **State**: `ItemState` (Quản lý trạng thái của tài liệu/sách).
- **Adapter**: `EmailAdapter` (Tích hợp dịch vụ gửi email).
- **Observer**: `NotificationService` (Dịch vụ thông báo).

## Cài đặt và Cấu hình

### 1. Yêu cầu hệ thống
- Python 3.9 trở lên
- Pip

### 2. Cài đặt thư viện
Bạn có thể cài đặt các gói phụ thuộc thông qua `pip` hoặc `conda` (sử dụng `environment.yml`).

Cách 1: Sử dụng pip
'*'''
pip install -r requirements.txt
'*'''
*Hoặc cài thủ công:*
'*'''
pip install Flask SQLAlchemy alembic PyYAML bcrypt requests python-dotenv
'*'''

Cách 2: Sử dụng Conda
'*'''
conda env create -f environment.yml
conda activate lms-env
'*'''

### 3. Khởi tạo Cơ sở dữ liệu
Ứng dụng sử dụng SQLite. Các bảng sẽ được tự động tạo trong lần chạy hoặc lần kiểm thử đầu tiên, bạn không cần cấu hình thủ công.

## Hướng dẫn chạy ứng dụng

Để khởi động máy chủ API:

'*'''
python main.py
'*'''

Truy cập ứng dụng tại địa chỉ: `http://localhost:5004`
*(Lưu ý: Mặc định chạy trên cổng 5004)*

## Hướng dẫn Kiểm thử (Testing)

Dự án bao gồm các kịch bản kiểm thử (test scripts) cho từng giai đoạn phát triển:

- **Giai đoạn 1 (Hạ tầng - Infra)**:
```
  python -m unittest tests/verify_phase_1.py
```
- **Giai đoạn 2 (Xác thực - Auth)**:
```
  python -m unittest tests/verify_phase_2.py
```
- **Giai đoạn 3 (Danh mục - Catalog)**:
```
  python -m unittest tests/verify_phase_3.py
```
- **Giai đoạn 4 (Lưu thông - Circulation)**:
```
  python -m unittest tests/verify_phase_4.py
```
- **Giai đoạn 5 (Thông báo - Notification)**:
```
  python -m unittest tests/verify_phase_5.py
```
- **Giai đoạn 6 (Đồng bộ Offline)**:
```
  python -m unittest tests/verify_phase_6.py
```
- **Giai đoạn 7 (Báo cáo - Report)**:
```
  python -m unittest tests/verify_phase_7.py
```
- **Kiểm thử toàn trình (Full E2E Test)**:
```
  python -m unittest tests/e2e_test.py
```

## Cấu trúc thư mục

- `app/models`: Các thực thể (Entities) và đối tượng truy cập dữ liệu (DAOs).
- `app/services`: Xử lý logic nghiệp vụ (Business Logic).
- `app/controllers`: Các Blueprints của Flask (xử lý request).
- `app/infrastructure`: Các dịch vụ kỹ thuật (Cấu hình, Log, Facades, v.v.).
- `tests`: Các script kiểm thử xác minh hệ thống.
- `.agent_docs/phases`: Tài liệu chi tiết cho từng giai đoạn triển khai.
