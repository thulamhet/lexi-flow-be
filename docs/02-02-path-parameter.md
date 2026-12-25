# Bài 2.2 · Path parameter: lấy một từ theo id

Ở [bài 2.1](02-01-route.md), mỗi URL ứng với đúng một hàm và trả về dữ liệu cố định. Trong bài này, URL mang theo id của từ cần lấy. Ví dụ `GET /words/1` trả về từ có id 1. Bạn cũng sẽ phân biệt ba lỗi thường gặp: 404 vì không có route, 404 vì không có dữ liệu và 422 vì dữ liệu gửi lên sai kiểu.

Nên làm xong phần bài tự làm của bài 2.1 trước, để file [app/main.py](../app/main.py) đã có `/health` và `/hello`.

## 1. Dữ liệu trong RAM

Chưa có database, nên ta lưu từ vựng trong một biến Python. Thêm đoạn sau vào `app/main.py`, bên dưới class `HealthResponse`.

```python
class Word(BaseModel):
    id: int
    term: str
    meaning: str


WORDS: dict[int, Word] = {
    1: Word(id=1, term="hello", meaning="xin chào"),
    2: Word(id=2, term="resilient", meaning="kiên cường"),
}
```

1. `class Word(BaseModel)` khai báo dạng dữ liệu của một từ. Bạn có thể hình dung nó như `struct Word: Codable` trong Swift. Pydantic kiểm tra kiểu khi tạo object và chuyển object thành JSON khi trả về.
2. `Word` tạm thời chỉ có ba trường. `EntryRecord` trong app Swift có nhiều trường hơn. Bài 5 sẽ thiết kế bảng database đầy đủ.
3. `WORDS: dict[int, Word]` là dictionary có khóa là id và giá trị là `Word`, tương tự `[Int: Word]` trong Swift. Tra theo khóa rất nhanh nên hợp với việc tìm theo id.
4. Tên viết hoa toàn bộ là quy ước Python cho giá trị cấp module. Đây chỉ là quy ước. Python không cấm sửa biến này như `let` trong Swift.

Biến này nằm trong bộ nhớ của tiến trình Uvicorn. Mỗi lần server khởi động lại, kể cả khi `--reload` tự khởi động lại sau khi bạn lưu file, dữ liệu trở về hai từ ban đầu. Bài 4 sẽ chuyển sang PostgreSQL để giải quyết chuyện này.

## 2. Route có path parameter

Sửa dòng import FastAPI rồi thêm route bên dưới các route cũ.

```python
from fastapi import FastAPI, HTTPException
```

```python
@app.get("/words/{word_id}", tags=["words"])
def get_word(word_id: int) -> Word:
    word = WORDS.get(word_id)
    if word is None:
        raise HTTPException(status_code=404, detail="Word not found")
    return word
```

1. `"/words/{word_id}"` có một đoạn trong ngoặc nhọn. Đoạn này là path parameter, khớp với bất kỳ giá trị nào giữa hai dấu `/`. `/words/1` và `/words/abc` đều khớp với route này.
2. `word_id: int` có cùng tên với đoạn trong ngoặc nhọn. FastAPI dựa vào tên để biết tham số nào lấy từ URL. Nếu đổi tên tham số thành `id`, FastAPI coi `id` là query parameter bắt buộc. Khi đó `/words/1` trả 422 với `"loc":["query","id"]`.
3. Mọi thứ trong URL đều là chuỗi. Kiểu `int` yêu cầu FastAPI chuyển `"1"` thành số `1` trước khi gọi hàm. Nếu không chuyển được, FastAPI trả lỗi 422 và không gọi hàm.
4. `WORDS.get(word_id)` trả về `Word` hoặc `None` khi không có khóa. `None` tương ứng với `nil`. Viết `WORDS[word_id]` sẽ ném `KeyError` khi không có khóa, và client sẽ nhận lỗi 500.
5. `if word is None:` kiểm tra trường hợp không có dữ liệu. Python dùng `is` để so sánh với `None`. Khối này đóng vai trò giống `guard let word else { ... }` trong Swift.
6. `raise HTTPException(...)` dừng hàm, tương tự `throw` trong Swift. FastAPI bắt exception này và trả về HTTP 404 với JSON `{"detail":"Word not found"}`.
7. `return word` trả về object `Word`. FastAPI dùng kiểu trả về `-> Word` để kiểm tra dữ liệu và chuyển thành JSON.

## 3. Luồng chạy của một request

Khi client gọi `GET /words/abc`:

1. FastAPI tìm route có phương thức GET và đường dẫn khớp mẫu `/words/{word_id}`. Ở bước này chưa kiểm tra kiểu nên `abc` vẫn khớp.
2. FastAPI lấy chuỗi `"abc"` và thử chuyển thành `int`. Việc chuyển kiểu thất bại.
3. FastAPI trả về 422 kèm thông tin lỗi. Hàm `get_word` không chạy.

Cách này giống `Int("abc")` trong Swift trả về `nil`. Điểm khác là FastAPI tự xử lý trường hợp lỗi, nên bên trong hàm `word_id` chắc chắn là `int`.

## 4. Thực hành

Chạy server như bài trước. Ở terminal thứ hai, dự đoán mã trạng thái và body trước khi chạy từng lệnh.

```sh
curl -i http://127.0.0.1:8000/words/1
curl -i http://127.0.0.1:8000/words/99
curl -i http://127.0.0.1:8000/words/abc
curl -i http://127.0.0.1:8000/words
```

| Lệnh | Mã | Body | Lý do |
|---|---|---|---|
| `/words/1` | 200 | `{"id":1,"term":"hello","meaning":"xin chào"}` | Có route và có dữ liệu |
| `/words/99` | 404 | `{"detail":"Word not found"}` | Có route, hàm chạy nhưng không có dữ liệu |
| `/words/abc` | 422 | `{"detail":[{"type":"int_parsing","loc":["path","word_id"],...}]}` | Có route nhưng sai kiểu, hàm không chạy |
| `/words` | 404 | `{"detail":"Not Found"}` | Không có route nào khớp |

Hai lỗi 404 khác nhau ở phần `detail`. `Not Found` do FastAPI tự trả khi không tìm thấy route. `Word not found` do code của bạn trả. Trong lỗi 422, `loc` cho biết vị trí lỗi: `path` là nguồn dữ liệu và `word_id` là tên tham số. Client iOS có thể dựa vào `loc` để biết trường nào sai.

Mở Swagger UI. Bạn sẽ thấy **GET /words/{word_id}** với ô nhập `word_id` đánh dấu bắt buộc và có kiểu integer. FastAPI tạo phần này từ chữ ký hàm.

## 5. Bài tự làm

1. Dự đoán kết quả của `/words/01` và `/words/-1`, rồi chạy thử. Giải thích vì sao `01` trả về từ `hello`.
2. id không bao giờ âm hoặc bằng 0. Thêm ràng buộc bằng `Path`:

   ```python
   from typing import Annotated
   from fastapi import Path

   def get_word(word_id: Annotated[int, Path(ge=1)]) -> Word:
   ```

   `Annotated[int, Path(ge=1)]` vẫn là kiểu `int` nhưng kèm thêm thông tin cho FastAPI. `ge` là viết tắt của "greater than or equal". Gọi lại `/words/0` và `/words/-1`. Mã trạng thái chuyển từ 404 sang 422. Hãy giải thích vì sao 422 phù hợp hơn.
3. Tạo file `tests/test_words.py` theo mẫu [test_health.py](../tests/test_health.py). Viết một test cho mỗi trường hợp: 200 kèm đúng body, 404 với `Word not found`, 422 khi id là `abc`. Chạy `uv run pytest -q`.
4. Thêm từ thứ ba vào `WORDS`. Lưu file, đợi server tự khởi động lại rồi gọi id mới. Sau đó thử đặt `Word(id=3, ...)` dưới khóa `4`, rồi gọi `/words/3` và `/words/4`. Bạn sẽ thấy dữ liệu bị lệch vì id được lưu ở hai nơi. Bài 3 sẽ để server tự cấp id nên lỗi này không còn xảy ra.

Khi làm xong, commit route kèm test, ví dụ `feat: add GET /words/{word_id} with in-memory store`.

Bài tiếp theo dùng query parameter để tìm từ, ví dụ `GET /words?keyword=hello`. Khác với path parameter, query parameter thường không bắt buộc.
