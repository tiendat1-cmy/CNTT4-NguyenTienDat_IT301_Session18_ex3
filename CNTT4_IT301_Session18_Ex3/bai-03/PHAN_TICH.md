# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem suất chiếu** | Lựa chọn menu phụ (`str`: `"1"` hoặc `"2"`) | Danh sách các suất đã sắp xếp trên bản chép theo định dạng `<mã> \| <giờ> \| <tên phim> \| <k ghế trống / Hết vé>` và dòng `(xếp xong sau <k> lượt)`. Lịch gốc không thay đổi. | - Nhập khác `1`, `2`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`<br>- **Bẫy 1 (Cùng khóa):** Cùng giờ hoặc cùng số ghế trống thì xếp theo mã suất tăng dần (`S1` trước `S5`).<br>- **Bẫy 2 (Dừng sớm):** Lịch đã xếp chạy 1 lượt; lịch chỉ lệch 1 cặp kề nhau chạy 2 lượt; danh sách rỗng chạy 0 lượt.<br>- **Bẫy 5 (Không sửa lịch gốc):** Xem liên tiếp hai chế độ, thứ tự nhập ban đầu giữ nguyên. |
| **2. Thêm suất chiếu** | Mã suất (`str`), Tên phim (`str`), Giờ chiếu (`str`, dạng `HH:MM`), Số ghế trống (`str` chuyển sang `int` từ `0` đến `200`) | Chuẩn hóa mã suất thành chữ hoa, bỏ khoảng trắng thừa, thêm vào cuối lịch gốc và in `Đã thêm suất <mã>`. | - Mã suất rỗng hoặc trùng (không phân biệt hoa/thường): `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>- Tên phim rỗng: `Lỗi: Tên phim không được để trống`<br>- **Bẫy 3 (Giờ sai):** `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ -> `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>- Số ghế không phải số nguyên hoặc ngoài `0..200`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| **3. Đặt vé** | Mã suất (`str`, không phân biệt hoa/thường), Số vé (`str` chuyển sang `int` từ `1` đến `10`) | Trừ số vé vào số ghế trống của suất tương ứng và in `Đặt vé thành công. Còn <k> ghế`. | - **Bẫy 4 (Đặt quá số ghế / dữ liệu sai):**<br>  + Mã không tồn tại: `Lỗi: Không có suất <mã>`<br>  + Số vé `0`, `11`, chữ: `Lỗi: Số vé phải từ 1 đến 10`<br>  + Số vé lớn hơn số ghế còn lại (kể cả khi suất còn `0` ghế): `Lỗi: Suất <mã> chỉ còn <k> ghế`<br>  + Khi có lỗi, số ghế của suất không bị thay đổi. |
| **4. Thoát** | Lựa chọn `"4"` (`str`) | In `Tạm biệt!` và kết thúc chương trình. | - Nhập lựa chọn menu chính khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo danh sách `shows = make_shows()`.
2. Lặp vô hạn (`while True`):
   - In menu chính (`show_menu()`).
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - **Nếu `choice == "1"` (Xem suất chiếu):**
     - In menu phụ: `1. Theo giờ chiếu`, `2. Theo ghế trống`.
     - Đọc `sub_choice = input("Xếp theo (1-2): ").strip()`.
     - Nếu `sub_choice == "1"` thì `mode = "gio"`; nếu `sub_choice == "2"` thì `mode = "ghe"`; ngược lại in `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` và quay về menu chính.
     - Gọi `ordered_shows, passes = sort_shows(shows, mode)`.
     - Duyệt từng suất in `<mã> | <giờ> | <tên phim> | <Hết vé hoặc k ghế trống>`.
     - In `(xếp xong sau <passes> lượt)`.
   - **Nếu `choice == "2"` (Thêm suất chiếu):**
     - Nhập mã suất, tên phim, giờ chiếu, số ghế trống.
     - Trong khối `try`: gọi `add_show(...)`, in `Đã thêm suất <mã>`.
     - Nếu có `ValueError`: in `Lỗi: <thông báo>`.
   - **Nếu `choice == "3"` (Đặt vé):**
     - Nhập mã suất, số vé.
     - Trong khối `try`: gọi `book(...)`, in `Đặt vé thành công. Còn <k> ghế`.
     - Nếu có `ValueError`: in `Lỗi: <thông báo>`.
   - **Nếu `choice == "4"` (Thoát):**
     - In `Tạm biệt!` và thoát vòng lặp (`break`).
   - **Ngược lại:**
     - In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

## 3. Hàm so sánh cho hai cách xếp

Hàm `_comes_before(show_a, show_b, mode)` trả về `True` nếu `show_a` cần đứng trước `show_b`:

- **Chế độ `"gio"` (theo giờ chiếu tăng dần, cùng giờ theo mã suất tăng dần):**
  - Vì giờ chiếu đã chuẩn hóa đúng định dạng 5 ký tự `HH:MM` (có số `0` đứng đầu, ví dụ `"09:15"`), thứ tự từ điển của chuỗi `HH:MM` trùng khớp hoàn toàn với thứ tự thời gian.
  - So sánh tuple: `(show_a[2], show_a[0].upper()) < (show_b[2], show_b[0].upper())`.
- **Chế độ `"ghe"` (theo số ghế trống giảm dần, cùng số ghế theo mã suất tăng dần):**
  - Đảo dấu số ghế trống thành `-show[3]` để biến tiêu chí giảm dần thành tăng dần, đồng thời giữ mã suất tăng dần.
  - So sánh tuple: `(-show_a[3], show_a[0].upper()) < (-show_b[3], show_b[0].upper())`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. Tạo bản chép `copied_shows = [show[:] for show in shows]` để không làm thay đổi lịch gốc.
2. Gán `total = len(copied_shows)`, `passes = 0`.
3. Lặp `i` từ `0` đến `total - 2`:
   - Đặt cờ `swapped = False`, tăng `passes += 1`.
   - Lặp `j` từ `0` đến `total - 2 - i`:
     - Nếu `_comes_before(copied_shows[j + 1], copied_shows[j], mode)` là `True`:
       - Hoán đổi `copied_shows[j]` và `copied_shows[j + 1]`.
       - Đặt `swapped = True`.
   - Nếu `swapped == False` thì thoát vòng lặp (`break`).
4. Trả về `(copied_shows, passes)`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu sort_shows(shows, mode)"] --> B["Sao chép shows -> copied_shows<br/>total = len(copied_shows), passes = 0, i = 0"]
    B --> C{"i < total - 1 ?"}
    C -- "Không" --> J["Trả về (copied_shows, passes)"]
    C -- "Có" --> D["swapped = False<br/>passes = passes + 1<br/>j = 0"]
    D --> E{"j < total - 1 - i ?"}
    E -- "Có" --> F{"copied_shows[j+1] đứng trước copied_shows[j] ?"}
    F -- "Có" --> G["Hoán đổi copied_shows[j] và copied_shows[j+1]<br/>swapped = True"]
    F -- "Không" --> H["j = j + 1"]
    G --> H
    H --> E
    E -- "Không" --> I{"swapped == False ?"}
    I -- "Có" --> J
    I -- "Không" --> K["i = i + 1"]
    K --> C
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Dữ liệu ban đầu (ghi dạng `Mã(Giờ)`):
`[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

- **Lượt 1 (`i = 0`, duyệt `j = 0..3`):**
  - `j = 0`: `S1(19:30)` vs `S2(09:15)` -> đổi chỗ -> `[S2, S1, S3, S4, S5]`
  - `j = 1`: `S1(19:30)` vs `S3(14:00)` -> đổi chỗ -> `[S2, S3, S1, S4, S5]`
  - `j = 2`: `S1(19:30)` vs `S4(10:45)` -> đổi chỗ -> `[S2, S3, S4, S1, S5]`
  - `j = 3`: `S1(19:30)` vs `S5(21:50)` -> giữ nguyên
  - **Kết quả sau lượt 1:** `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`, cờ `swapped = True`.

- **Lượt 2 (`i = 1`, duyệt `j = 0..2`):**
  - `j = 0`: `S2(09:15)` vs `S3(14:00)` -> giữ nguyên
  - `j = 1`: `S3(14:00)` vs `S4(10:45)` -> đổi chỗ -> `[S2, S4, S3, S1, S5]`
  - `j = 2`: `S3(14:00)` vs `S1(19:30)` -> giữ nguyên
  - **Kết quả sau lượt 2:** `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, cờ `swapped = True`.

- **Lượt 3 (`i = 2`, duyệt `j = 0..1`):**
  - `j = 0`: `S2(09:15)` vs `S4(10:45)` -> giữ nguyên
  - `j = 1`: `S4(10:45)` vs `S3(14:00)` -> giữ nguyên
  - **Kết quả sau lượt 3:** `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, cờ `swapped = False` -> **dừng sớm**.

Tổng số lượt đã chạy: **3 lượt**.

### Vì sao lượt cuối không đổi chỗ mà vẫn phải chạy?

Sau lượt 2, danh sách thực tế đã đúng thứ tự, nhưng trong lượt 2 vẫn xảy ra phép đổi chỗ (`S3` và `S4`) nên cờ `swapped = True`. Thuật toán không thể biết trước liệu sau phép đổi chỗ đó còn cặp nào đứng sai thứ tự nữa hay không. Do đó, nó **bắt buộc phải chạy thêm lượt 3 để kiểm tra xác nhận** tất cả các cặp kề nhau chưa cố định đều đã đúng thứ tự; khi hết lượt 3 mà `swapped` vẫn là `False`, thuật toán mới chắc chắn danh sách đã xếp xong và dừng lại.
