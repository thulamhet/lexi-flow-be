# LexiFlow Backend

Backend Python độc lập cho LexiFlow. Bài đầu tiên dùng FastAPI để kiểm tra server. Ứng dụng Swift vẫn đồng bộ qua CloudKit.

## Chạy trên máy

Cài uv rồi chạy trong thư mục gốc của repo.

```sh
uv sync --locked
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mở [Swagger UI](http://127.0.0.1:8000/docs) hoặc [đọc bài 1](docs/01-fastapi.md).

## Kiểm thử

```sh
uv run pytest -q
```

Khi server đang chạy, dùng Postman CLI để kiểm tra qua HTTP.

```sh
postman collection run postman/health.postman_collection.json
```
