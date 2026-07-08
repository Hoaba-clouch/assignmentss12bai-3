# HNKS25CNTT1_FastAPI_Session12_Ex03

## Giới thiệu
Bài tập này là một phần của môn học FastAPI, Session 12, với mục tiêu thực hành viết hàm Service và API để cập nhật dữ liệu trong database sử dụng FastAPI và SQLAlchemy ORM. Cụ thể, hệ thống cho phép cập nhật thông tin về đơn giao hàng (tên người nhận và địa chỉ giao hàng) dựa trên ID đơn hàng.

## Chức năng đã làm
1.  **Quản lý kết nối Database (`get_db`)**: Triển khai hàm dependency `get_db()` để quản lý session SQLAlchemy, đảm bảo kết nối database được mở và đóng an toàn.
2.  **Model và Schema**: Định nghĩa SQLAlchemy Model (`ShipmentModel`) và Pydantic Schema (`ShipmentUpdate`, `ShipmentCreate`, `ShipmentRead`) để tương tác với database và xử lý dữ liệu đầu vào/đầu ra.
3.  **Hàm Service (`update_shipment_service`)**: Tìm kiếm đơn giao hàng theo `shipment_id`, xử lý trường hợp không tìm thấy đơn hàng (trả về lỗi 404), cập nhật `receiver_name` và `delivery_address`, thực hiện `db.commit()` để lưu thay đổi và `db.refresh()` để lấy dữ liệu mới nhất, sau đó trả về đối tượng đơn giao hàng đã cập nhật.
4.  **API Endpoint (`PUT /shipments/{shipment_id}`)**: Tạo endpoint API `PUT /shipments/{shipment_id}` để nhận yêu cầu cập nhật, sử dụng `Depends(get_db)` để lấy session database, gọi hàm service `update_shipment_service` để thực hiện logic cập nhật và trả về đơn hàng đã cập nhật.
5.  **Khởi tạo dữ liệu**: Tự động tạo bảng và một số dữ liệu mẫu khi ứng dụng khởi động (nếu database trống) để dễ dàng kiểm thử.
6.  **Endpoint hỗ trợ**: Thêm endpoint `POST /shipments/` để tạo mới đơn hàng và `GET /shipments/` để lấy danh sách tất cả đơn hàng, giúp việc kiểm tra dễ dàng hơn.

## Hướng dẫn chạy chương trình

### 1. Cài đặt môi trường
Đảm bảo bạn đã cài đặt Python 3.7+ trên hệ thống.
Tạo môi trường ảo và cài đặt các thư viện cần thiết:

```bash
python -m venv venv
source venv/bin/activate  # Trên Linux/macOS
# venv\Scripts\activate   # Trên Windows
pip install fastapi "uvicorn[standard]" sqlalchemy pydantic
```

### 2. Chạy ứng dụng
Sau khi cài đặt xong, bạn có thể chạy ứng dụng bằng Uvicorn:

```bash
uvicorn main:app --reload
```

Ứng dụng sẽ chạy trên `http://127.0.0.1:8000`. Bạn có thể truy cập `http://127.0.0.1:8000/docs` để xem tài liệu API Swagger UI.

### 3. Kiểm thử API

#### 3.1. Tạo một đơn hàng mới (tùy chọn, nếu muốn thêm đơn hàng ngoài dữ liệu mẫu)
Gửi yêu cầu POST đến `/shipments/`:
**URL**: `POST http://127.0.0.1:8000/shipments/`
**Body (JSON)**:
```json
{
  "tracking_code": "TRK001",
  "receiver_name": "Tran Van B",
  "delivery_address": "789 Le Loi, TP HCM"
}
```

#### 3.2. Lấy danh sách các đơn hàng (để tìm `id` của đơn hàng cần cập nhật)
Gửi yêu cầu GET đến `/shipments/`:
**URL**: `GET http://127.0.0.1:8000/shipments/`

#### 3.3. Cập nhật thông tin đơn hàng
Giả sử bạn muốn cập nhật đơn hàng có `id = 1` (hoặc bất kỳ ID nào có trong database).
**URL**: `PUT http://127.0.0.1:8000/shipments/1`
**Body (JSON)**:
```json
{
  "receiver_name": "Nguyen Van A",
  "delivery_address": "Ha Noi"
}
```

**Kết quả mong đợi**: Trả về thông tin đơn hàng với `id=1` đã được cập nhật `receiver_name` và `delivery_address`.

#### 3.4. Kiểm tra trường hợp đơn hàng không tồn tại
**URL**: `PUT http://127.0.0.1:8000/shipments/999` (với 999 là ID không tồn tại)
**Body (JSON)**:
```json
{
  "receiver_name": "Test Name",
  "delivery_address": "Test Address"
}
```
**Kết quả mong đợi**: Trả về lỗi 404 Not Found với detail "Shipment not found".