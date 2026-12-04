# Phân tích và thiết kế: tiền điện bậc thang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (2 cách xem) | - Cách xem: `str` (`"1"` hoặc `"2"`)<br>- Cách `2`: mã khách hàng (`str`, không phân biệt hoa/thường) | - Cách `1`: `<MÃ> \| <Tên> \| <kWh> kWh \| <tiền>` cho từng hộ<br>- Cách `2`: từng dòng `Bậc <i>: <kWh> kWh = <tiền>` | - Hộ dùng `0 kWh` (cách `2`): `Tháng này không dùng điện.`<br>- Mã không tồn tại (cách `2`): `Lỗi: Không có khách hàng <MÃ>`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 2 (Ghi chỉ số mới) | - Mã khách hàng: `str`<br>- Chỉ số mới: `str` chuyển thành `int >= 0` | Cập nhật chỉ số mới (chấp nhận bằng chỉ số cũ) và in `Đã ghi <MÃ>: <kWh> kWh, <tiền>.` | - Không tìm thấy mã: `Lỗi: Không có khách hàng <MÃ>`<br>- Không phải số nguyên không âm (`-5`, `1o0`): `Lỗi: Chỉ số phải là số nguyên không âm`<br>- Nhỏ hơn chỉ số cũ: `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)`<br>*(Dữ liệu giữ nguyên khi có lỗi)* |
| 3 (Tổng tiền cả tổ) | Không cần nhập thêm | `Tổng tiền điện cả tổ: <tiền>` | Danh sách rỗng vẫn trả về `0đ`, không lỗi |
| 4 (Hộ dùng nhiều nhất) | Không cần nhập thêm | `Dùng nhiều nhất: <MÃ> - <Tên> (<kWh> kWh)` (bằng nhau lấy hộ đứng trước) | Danh sách rỗng in `Chưa có hộ khách hàng nào.` |
| 5 & Menu chính | Lựa chọn: `str` (`"1"`..`"5"`) | Chọn `5`: `Đã chốt sổ ghi điện. Tạm biệt!` và thoát | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
1. Khởi tạo customers = make_customers() (bản sao 4 hộ mẫu PE001..PE004).
2. Lặp vô hạn:
   a. Gọi show_menu() in menu chính (1..5).
   b. Đọc lựa chọn choice.
   c. Nếu choice == "1": gọi view_menu(customers):
        - Chọn 1: duyệt từng hộ, tính kWh và gọi bill(kwh, TIERS) rồi in.
        - Chọn 2: đọc mã (chuẩn hóa hoa), tìm hộ (không có in lỗi), gọi breakdown(kwh, TIERS); rỗng thì in "Tháng này không dùng điện.", ngược lại in từng bậc.
        - Khác: in "Lựa chọn không hợp lệ."
   d. Nếu choice == "2": đọc mã và chỉ số mới, gọi update_reading(...) trong try/except ValueError.
        - Hợp lệ: in "Đã ghi <MÃ>: <kWh> kWh, <tiền>."
        - Lỗi: in "Lỗi: <thông báo>", dữ liệu giữ nguyên.
   e. Nếu choice == "3": gọi total_bill(customers, TIERS) và in "Tổng tiền điện cả tổ: <tiền>".
   f. Nếu choice == "4": gọi top_user(customers) và in hộ dùng nhiều kWh nhất.
   g. Nếu choice == "5": in "Đã chốt sổ ghi điện. Tạm biệt!" và thoát vòng lặp.
   h. Ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Bốn hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| `bill` | `kwh <= 0` hoặc `tiers == []` -> trả về `0`. | Lấy bậc đầu `(limit, price)`, tính `used = kwh` nếu `limit is None` ngược lại `min(kwh, limit)`; trả về `used * price + bill(kwh - used, tiers[1:])`. | Mỗi lời gọi giảm số bậc trong `tiers` đi 1 (và giảm `kwh` còn lại), nên tối đa sau `len(tiers)` bước sẽ chạm cơ sở. |
| `breakdown` | `kwh <= 0` hoặc `tiers == []` -> trả về `[]`. | Tính `used` ở bậc `level`, ghép `[(level, used, used * price)] + breakdown(kwh - used, tiers[1:], level + 1)`. | Mỗi lời gọi cắt bớt 1 bậc ở đầu `tiers` (và giảm `kwh`), nên chắc chắn dừng sau tối đa `len(tiers)` bước. |
| `total_bill` | `customers == []` -> trả về `0`. | Tính `bill(usage(customers[0]), tiers)` cộng với `total_bill(customers[1:], tiers)`. | Mỗi lời gọi cắt bớt 1 hộ ở đầu `customers`, độ dài giảm 1 mỗi bước và chắc chắn về 0. |
| `top_user` | `customers == []` -> `None`; `len(customers) == 1` -> `customers[0]`. | Gọi `best_rest = top_user(customers[1:])`; nếu `usage(customers[0]) >= usage(best_rest)` thì trả về `customers[0]` (ưu tiên hộ đứng trước khi bằng nhau), ngược lại trả về `best_rest`. | Mỗi lời gọi cắt bớt 1 hộ đầu, độ dài giảm 1 mỗi bước và chắc chắn về 1. |

**Chạy tay `bill(230, TIERS)`:**

| Tầng | kWh còn lại | Bậc | kWh tính ở bậc | Tiền bậc |
|---|---|---|---|---|
| 1 | `230` | Bậc 1 `(50, 1893)` | `50` | `50 × 1.893 = 94.650đ` |
| 2 | `180` | Bậc 2 `(50, 1956)` | `50` | `50 × 1.956 = 97.800đ` |
| 3 | `130` | Bậc 3 `(100, 2271)` | `100` | `100 × 2.271 = 227.100đ` |
| 4 | `30` | Bậc 4 `(100, 2860)` | `30` | `30 × 2.860 = 85.800đ` |
| 5 | `0` | Cơ sở (`kwh <= 0`) | `0` | `0đ` |

Tổng tiền = `94.650 + 97.800 + 227.100 + 85.800 + 0 = 505.350đ`.

## 4. Độ sâu đệ quy

- **Độ sâu đệ quy của `bill`:** Phụ thuộc vào **số bậc giá** (`len(tiers)`), **không** phụ thuộc vào số kWh. Dù một hộ dùng 100.000 kWh, bảng giá EVN chỉ có 6 bậc nên `bill` đi sâu tối đa **7 khung** (6 bậc + 1 khung cơ sở) — tức **$O(1)$** theo số kWh.
- **Độ sâu đệ quy của `total_bill`:** Phụ thuộc tuyến tính vào **số hộ khách hàng `n`** (`len(customers)`), sâu tới `n + 1` khung (cộng thêm tối đa 7 khung khi gọi `bill` ở mỗi hộ) — tức **$O(n)$**.
- **Nếu tổ có 2.000 hộ thì sao?**
  - Giới hạn độ sâu đệ quy mặc định của Python là **1.000 khung** (`sys.getrecursionlimit() == 1000`).
  - Khi gọi `total_bill` (hoặc `top_user`) với 2.000 hộ, ngăn xếp lời gọi vượt quá giới hạn mặc định và chương trình sẽ bị dừng đột ngột với lỗi **`RecursionError: maximum recursion depth exceeded`**.
  - Ngoài ra, việc cắt `customers[1:]` ở mỗi tầng cũng tốn $O(n^2)$ thao tác chép con trỏ. Với dữ liệu lớn như 2.000 hộ, giải pháp thực tế là chuyển `total_bill` và `top_user` sang **vòng lặp** (thời gian $O(n)$, bộ nhớ phụ $O(1)$, không giới hạn độ sâu stack).
