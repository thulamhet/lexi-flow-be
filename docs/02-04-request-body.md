# Bài 2.4 · Request body, Pydantic validation và 201 Created

Code: `WordCreate`, `create_word` trong [app/main.py](../app/main.py). Test: [tests/test_words.py](../tests/test_words.py).

## Contract

```http
POST /words
Content-Type: application/json

{"term": "ephemeral", "meaning": "phù du"}
```

```http
HTTP/1.1 201 Created
Location: /words/3

{"id": 3, "term": "ephemeral", "meaning": "phù du"}
```

| Trường | Ràng buộc |
|---|---|
| `term`, `meaning` | Bắt buộc, kiểu chuỗi, bỏ khoảng trắng hai đầu, sau đó dài 1 đến 100 ký tự |
| Trường khác (kể cả `id`) | Bị từ chối |

Mọi vi phạm trả 422 và không thay đổi dữ liệu.

## Luồng của một request

1. Uvicorn nhận byte và chuyển cho FastAPI.
2. FastAPI thấy tham số `payload: WordCreate` là Pydantic model, nên lấy nó từ body.
3. Body được parse thành JSON. JSON hỏng trả 422 `json_invalid`.
4. Pydantic kiểm tra JSON theo `WordCreate`. Sai bất kỳ trường nào trả 422, liệt kê **tất cả** lỗi cùng lúc, mỗi lỗi có `loc` như `["body","term"]`.
5. Chỉ khi hợp lệ, `create_word` mới chạy. Trong hàm, `payload.term` chắc chắn là chuỗi đã được làm sạch.
6. Giá trị trả về được kiểm tra theo `Word`, chuyển thành JSON và gửi kèm 201.

Giống `JSONDecoder().decode(WordCreate.self, from: data)` bên Swift, nhưng FastAPI tự gọi, tự trả lỗi 422 có cấu trúc, và còn kiểm tra cả ràng buộc giá trị chứ không chỉ kiểu.

## Quyết định thiết kế

**Tách model vào (`WordCreate`) và model ra (`Word`).** Client không được chọn `id`. Nếu dùng chung một model, client có thể gửi `id` để ghi đè từ khác. Về sau model ra sẽ có thêm `created_at`, `user_id`, còn model vào có thể có trường chỉ dùng khi tạo. Mẫu phổ biến là một model cho mỗi hướng: `Create`, `Update`, `Read`.

**`extra="forbid"`.** Body chứa trường lạ thì trả 422, ngược với query parameter, nơi FastAPI im lặng bỏ qua trường lạ (bài 2.3). Lý do: gửi `{"meanning": "..."}` do gõ nhầm sẽ bị phát hiện ngay. Cái giá là client cũ gửi thêm trường mà server bỏ đi sẽ bị lỗi, nên khi gỡ trường khỏi API cần có lộ trình.

**Chuẩn hóa ở biên.** `strip_whitespace=True` biến `"  hello "` thành `"hello"` trước khi kiểm tra độ dài. Chuỗi toàn khoảng trắng bị từ chối. Dữ liệu vào kho luôn sạch, mọi chỗ đọc sau không phải xử lý lại.

**Pydantic không tự ép kiểu số sang chuỗi.** `{"term": 123}` trả 422. Pydantic có ép một số kiểu khác, ví dụ `"1"` thành `1` cho trường `int`, và chế độ `strict` sẽ chặn cả việc đó.

**201 kèm `Location`.** 200 nghĩa là thành công chung. 201 nói rõ đã tạo tài nguyên mới, và `Location` chỉ địa chỉ của nó. Client biết ngay id và URL mà không phải gọi thêm. Body vẫn trả tài nguyên đầy đủ để client khỏi phải gọi `GET`.

## Server cấp id và chuyện đồng thời

```python
with WORDS_LOCK:
    word_id = max(WORDS, default=0) + 1
    ...
    WORDS[word_id] = word
```

Hàm khai báo bằng `def` (không phải `async def`) được FastAPI chạy trong thread pool. Hai request POST đến cùng lúc có thể chạy song song trên hai thread. Không có khóa, cả hai có thể cùng đọc `max = 2`, cùng tạo id 3, và từ sau ghi đè từ trước. Đây là **race condition** kiểu "đọc rồi ghi" (check-then-act).

`Lock` đảm bảo đọc `max`, tạo và ghi là một khối không bị chen ngang, giống `NSLock` hoặc một `actor` trong Swift.

Đây là giải pháp chỉ đúng trong **một tiến trình**. Khi chạy nhiều worker hoặc nhiều máy, mỗi tiến trình có RAM và lock riêng. PostgreSQL giải quyết việc này bằng sequence hoặc identity column (bài 6): database cấp id nguyên tử cho mọi kết nối.

Cách khác là client tự sinh UUID. Cách này hợp với offline-first: app tạo từ khi không có mạng, có id ngay, đồng bộ sau mà không cần server cấp. Bài 10 sẽ quay lại lựa chọn này.

## Test và trạng thái dùng chung

`WORDS` là biến toàn cục. Test tạo từ sẽ làm bẩn dữ liệu cho test sau, và kết quả phụ thuộc thứ tự chạy. Fixture `restore_words` (`autouse=True`) chụp lại `WORDS` trước mỗi test và khôi phục sau đó. Khi có database, thay bằng transaction rollback sau mỗi test hoặc database riêng cho test.

Dữ liệu tạo bằng POST trên server đang chạy sẽ mất khi `--reload` khởi động lại tiến trình.

## Câu hỏi thiết kế

1. Gửi `POST` hai lần cùng `{"term": "hello"}` sẽ có hai từ trùng. Nên trả `409 Conflict`, trả lại từ cũ với 200, hay cho phép trùng? App Swift của bạn đang xử lý trùng thế nào giữa các thiết bị?
2. App gửi `POST`, mạng rớt trước khi nhận response. App không biết từ đã được tạo hay chưa. Gửi lại thì có thể tạo trùng. `Idempotency-Key` hoặc UUID do client sinh giải quyết việc này ra sao?
3. Giới hạn 100 ký tự đặt ở API. Có nên đặt thêm ở database không? Nếu chỉ đặt ở một nơi thì nơi nào?
