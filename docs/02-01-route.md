# Bài 2.1 · FastAPI biết phải gọi hàm nào?

Sau [bài 1](01-fastapi.md), bạn đã có một ứng dụng xử lý `GET /health`. Hãy dùng lại biến `app` trong [app/main.py](../app/main.py) để thêm một route trả lời `GET /hello` bằng HTTP 200 và JSON `{"message":"Hello, LexiFlow!"}`.

## Đọc từng dòng

Tự gõ ba dòng này bên dưới hàm `health`. Dòng đầu bắt đầu ở sát lề trái.

```python
@app.get("/hello")
def hello() -> dict[str, str]:
    return {"message": "Hello, LexiFlow!"}
```

1. `@app.get("/hello")` đăng ký hàm ngay bên dưới để xử lý phương thức GET tại đường dẫn /hello. Trong Python, cú pháp `@` ở đây gọi một decorator. Với FastAPI, decorator này nhận hàm và đăng ký nó với ứng dụng.
2. `def hello() -> dict[str, str]:` định nghĩa hàm không có tham số. Trong Swift, chữ ký tương ứng là `func hello() -> [String: String]`. Dấu hai chấm mở đầu thân hàm. Python dùng thụt lề để xác định các dòng thuộc thân hàm.
3. `return {"message": "Hello, LexiFlow!"}` trả về một dictionary Python. FastAPI dùng kiểu trả về để kiểm tra dữ liệu rồi tạo phản hồi JSON. Mã thành công mặc định ở đây là 200.

`dict[str, str]` mô tả kiểu của khóa và giá trị. Nếu gõ nhầm khóa thành `mesage`, kiểu này vẫn hợp lệ. Hãy so sánh với `HealthResponse` trong bài 1, nơi ta khai báo rõ tên trường `status` và giá trị được phép.

## Hai thời điểm cần phân biệt

**Khi Uvicorn nạp module**, Python tạo hàm và áp dụng decorator. Có thể hình dung đoạn trên bằng cách viết sau. Chỉ đọc để hiểu, đừng thêm cả hai phiên bản vào ứng dụng.

```python
def hello() -> dict[str, str]:
    return {"message": "Hello, LexiFlow!"}

hello = app.get("/hello")(hello)
```

`app.get("/hello")` trả về decorator. Cặp ngoặc tiếp theo truyền chính hàm `hello` vào decorator, tương tự truyền một function làm callback trong Swift. Viết `hello()` sẽ gọi hàm ngay và lấy kết quả.

**Khi client gửi request**, FastAPI tìm route phù hợp, gọi hàm và gửi kết quả về client. Hai lần gọi GET sẽ chạy thân hàm hai lần. Nếu chỉ đổi tên hàm thành `greet`, URL vẫn là /hello.

## Thực hành

Từ thư mục gốc, chạy server trong terminal thứ nhất.

```sh
uv run uvicorn app.main:app --reload
```

Trong terminal thứ hai, dự đoán kết quả trước khi chạy từng lệnh. Cờ `-i` hiển thị cả dòng trạng thái và các header.

```sh
curl -i http://127.0.0.1:8000/hello
curl -i -X POST http://127.0.0.1:8000/hello
curl -i http://127.0.0.1:8000/greet
```

Bạn sẽ thấy 200, 405 rồi 404. Lệnh thứ hai dùng phương thức chưa đăng ký cho đường dẫn đã có. Lệnh thứ ba gọi đường dẫn chưa đăng ký.

## Bài tự làm

1. Đổi tên hàm thành `greet`, giữ nguyên decorator và chạy lại ba lệnh. Giải thích vì sao kết quả không đổi.
2. Tự thêm `GET /welcome` trả về `{"message":"Welcome to LexiFlow!"}`. Giữ cả /hello và /health hoạt động.
3. Dựa vào [test_health.py](../tests/test_health.py), viết test cho /hello kiểm tra mã 200 và nội dung JSON. Chạy `uv run pytest -q`. Thử gõ sai khóa trong hàm để thấy test phát hiện lỗi, sau đó sửa lại và chạy lần nữa.

Khi giải thích được vì sao đổi tên hàm không đổi URL, bạn đã sẵn sàng dùng một phần đường dẫn làm đầu vào cho hàm ở bài tiếp theo.
