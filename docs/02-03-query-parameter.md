# Bài 2.3 · Collection endpoint và query parameter

Code: `list_words` trong [app/main.py](../app/main.py). Test: [tests/test_words.py](../tests/test_words.py).

## Contract

`GET /words` trả về `list[Word]`.

| Query | Ràng buộc | Mặc định | Vi phạm |
|---|---|---|---|
| `keyword` | 1 đến 50 ký tự; tìm chuỗi con trong `term`, không phân biệt hoa thường | không lọc | 422 |
| `limit` | 1 đến 100 | 20 | 422 |
| `offset` | ≥ 0 | 0 | 422 |

## Path, query, body

Path xác định **tài nguyên nào** (`/words/1`). Query thay đổi **cách xem một collection**: lọc, sắp xếp, phân trang. Body chứa **dữ liệu client gửi lên** để tạo hoặc sửa tài nguyên.

FastAPI quyết định nguồn của một tham số theo chữ ký hàm:

1. Tên có trong đường dẫn: lấy từ path.
2. Kiểu đơn (`int`, `str`...) không có trong đường dẫn: lấy từ query.
3. Pydantic model: lấy từ body.

Phần này không cần khai báo thêm gì. Hệ quả đã thấy ở bài 2.2: đổi tên tham số lệch với `{word_id}` thì tham số đó thành query bắt buộc.

## Quyết định thiết kế

**Lọc rỗng trả `200 []`.** 404 nghĩa là tài nguyên không tồn tại. Collection `/words` vẫn tồn tại, chỉ là kết quả lọc rỗng. Client iOS hiện trạng thái trống thay vì xử lý lỗi.

**Mỗi phần tử mang `id`.** Bản trước trả dict không có id, nên client tìm được từ mà không gọi tiếp `/words/{id}` được. Model `Word` buộc mọi response có đủ trường, và sinh schema OpenAPI chính xác. Từ schema này có thể sinh model Codable cho app Swift.

**Luôn giới hạn `limit`.** Endpoint danh sách không giới hạn sẽ trả cả bảng khi dữ liệu lớn: tốn bộ nhớ server, băng thông và thời gian parse JSON trên điện thoại. `le=100` chặn ở biên.

**Từ chối input vô nghĩa.** `keyword=` bị trả 422 thay vì lặng lẽ trả tất cả. Lỗi đầu vào được bắt ở biên API, trước khi chạm logic nghiệp vụ. Mỗi lỗi 422 có `loc`, ví dụ `["query","limit"]`, để client biết trường nào sai.

**Query lạ bị bỏ qua.** `?foo=1` không gây lỗi. Đây là mặc định của FastAPI. Gõ nhầm tên query, ví dụ `?keywrod=`, sẽ âm thầm thành "không lọc".

## Validation khai báo bằng `Annotated`

```python
limit: Annotated[int, Query(ge=1, le=100)] = 20
```

`Annotated[T, meta]` vẫn là kiểu `T` với type checker. `Query(...)` là metadata để FastAPI kiểm tra giá trị và ghi ràng buộc vào OpenAPI. Ràng buộc nằm trong chữ ký hàm, không rải `if` trong thân hàm. Cách này gần với property wrapper trong Swift: khai báo hành vi ngay tại khai báo.

## Khi chuyển sang PostgreSQL

| Hiện tại (RAM) | Với PostgreSQL |
|---|---|
| Duyệt cả dict, O(n) | `WHERE term ILIKE '%hel%'`, mặc định cũng quét toàn bảng vì B-tree không dùng được cho `%...%` |
| `casefold()` | `ILIKE`, hoặc cột chuẩn hóa sẵn |
| Cắt list `[offset:offset+limit]` | `LIMIT ... OFFSET ...` |

Tìm từ vựng theo chuỗi con nên dùng extension `pg_trgm` với index GIN. Nếu chỉ cần tìm theo tiền tố, ví dụ `hel%`, thì index B-tree thông thường là đủ.

`OFFSET` lớn chậm vì database vẫn phải đọc qua các dòng bị bỏ qua. Ngoài ra trang có thể bị lệch khi dữ liệu thay đổi giữa hai request. Đồng bộ đa thiết bị ở bài 10 sẽ dùng cursor pagination, ví dụ `?after=<updated_at,id>`.

## Câu hỏi thiết kế

1. App cần hiện "Tìm thấy 12 từ". Trả tổng số trong body (`{"items": [...], "total": 12}`) hay trong header (`X-Total-Count`)? Đổi kiểu trả về từ list sang object sau khi app đã phát hành có phải breaking change không?
2. `COUNT(*)` trên bảng lớn tốn chi phí. Có cần total chính xác không, hay chỉ cần biết còn trang sau?
3. Nên tìm trên `term` hay cả `meaning`? Tìm tiếng Việt có dấu và không dấu (`chao` khớp `chào`) cần xử lý gì?
