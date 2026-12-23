# Bài 1 · Từ một request đến JSON

Sau bài này, bạn có thể chạy server, đọc một endpoint và kiểm tra phản hồi bằng HTTP. Mở [app/main.py](../app/main.py) để theo dõi.

## 1. Môi trường Python

`uv sync --locked` cài các thư viện đã chốt trong `uv.lock` vào `.venv`. Thư mục này chỉ dùng cho dự án. Nếu quen Swift Package Manager, bạn có thể liên hệ `pyproject.toml` với `Package.swift` và `uv.lock` với `Package.resolved`.

## 2. Chạy server

```sh
uv run uvicorn app.main:app --reload
```

Uvicorn nhận kết nối HTTP tại cổng 8000. Phần `app.main` trỏ tới file `app/main.py`. Phần sau dấu hai chấm chọn biến `app` trong file đó. Cờ `--reload` giúp server tự khởi động lại khi bạn sửa code.

## 3. Thử gọi từ terminal thứ hai

```sh
curl -i http://127.0.0.1:8000/health
```

1. FastAPI tìm hàm đã đăng ký bằng `@app.get("/health")`.
2. Python chạy hàm `health()`. Ký hiệu `-> HealthResponse` mô tả kiểu trả về, tương tự khai báo kiểu trả về của hàm Swift.
3. Pydantic kiểm tra dữ liệu. `Literal["ok"]` chỉ chấp nhận chuỗi `ok`. FastAPI dùng kiểu này để tạo schema và trả JSON.
4. Client nhận HTTP 200 và `{"status":"ok"}`. Điều này xác nhận server xử lý được request. Endpoint chưa kiểm tra PostgreSQL hoặc CloudKit.

Trong [Swagger UI](http://127.0.0.1:8000/docs), mở **GET /health**, chọn **Try it out** rồi **Execute**. So sánh phần Response body với kết quả curl.

## 4. Bài tập

Dự đoán kết quả khi đổi GET thành POST rồi thử `curl -i -X POST http://127.0.0.1:8000/health`. Bạn sẽ thấy mã 405 vì đường dẫn tồn tại nhưng chưa hỗ trợ POST. So sánh với mã 404 khi gọi `/missing`.

Đọc [test_health.py](../tests/test_health.py), chạy `uv run pytest -q` và thêm một kiểm tra cho trường hợp 404. ASGITransport gọi trực tiếp ứng dụng trong tiến trình test nên không cần mở Uvicorn.
