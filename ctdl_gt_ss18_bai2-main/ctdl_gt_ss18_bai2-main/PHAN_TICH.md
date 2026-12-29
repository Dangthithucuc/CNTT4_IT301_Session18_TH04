# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| --- | --- | --- | --- |
| `1. Xem thứ tự lên máy bay` | Không cần nhập thêm | In danh sách đã xếp trên bản chép (không sửa thứ tự check-in gốc): `<i>. <vé> \| <nhóm> \| ghế <ghế>` | Danh sách rỗng → `Không có hành khách đang chờ.` |
| `2. Check-in hành khách` | `ticket`, `group`, `seat` (`str`) | Chuẩn hóa vé hoa, nhóm chuẩn theo `GROUPS`, ghế hoa; thêm vào `passengers`; in `Đã check-in <MÃ_VÉ>.` | Sai dạng `VJ` + 4 số → `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`; trùng vé → `Lỗi: Hành khách đã check-in: <MÃ>`; nhóm sai → `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`; ghế sai dạng (`1-40` + `A-F`) → `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`; trùng ghế → `Lỗi: Ghế <GHẾ> đã có người` |
| `3. Mời khách lên máy bay` | `k_text` (`str` hoặc `int`) | Lấy `k` khách đầu theo `boarding_order`, xóa khỏi `passengers`; in `Mời lên máy bay: <mã1>, <mã2>, ...` | `k` không nguyên hoặc ngoài `1..len(passengers)` → `Lỗi: Số khách phải từ 1 đến <len>` |
| `4. Thoát` / chọn sai | `choice` (`str`) | Nhập `4` → `Còn <n> khách chờ. Tạm biệt!` rồi thoát | Nhập ngoài `1-4` → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. Khởi tạo `passengers = make_passengers()` gồm 6 hành khách mẫu theo thứ tự check-in.
2. Vòng lặp `while True`: in menu qua `show_menu()` và đọc `choice`.
3. Trong khối `try ... except ValueError as err`:
   - Nhánh `1`: gọi `boarding_order(passengers)` (Insertion sort trên bản chép) và in danh sách đánh số từ `1`.
   - Nhánh `2`: đọc đủ 3 trường (`ticket`, `group`, `seat`) rồi gọi `check_in` kiểm tra lần lượt mã vé, trùng vé, nhóm ưu tiên, định dạng ghế và trùng ghế.
   - Nhánh `3`: đọc `k_text`, gọi `board(passengers, k_text)` mời đúng `k` người đầu và lọc bỏ họ khỏi `passengers`.
   - Nhánh `4`: in số khách còn chờ và thoát.
4. Mọi ngoại lệ `ValueError` được bắt ở `main()` và in chuẩn `Lỗi: <thông báo>`.

## 3. Khóa so sánh ba tiêu chí

Hàm `_boarding_key(passenger)` trả về tuple 3 phần tử (so sánh tăng dần theo thứ tự ưu tiên từ trái sang phải):

```python
row, col = parse_seat(passenger[2])
return (group_rank(passenger[1]), -row, col)
```

1. **Nhóm ưu tiên (`group_rank`)**: `Hỗ trợ đặc biệt` (`0`) < `SkyBoss` (`1`) < `Thường` (`2`).
2. **Hàng ghế từ cuối máy bay lên (`-row`)**: dùng dấu âm để hàng số lớn hơn (ví dụ hàng `31` → `-31`) nhỏ hơn hàng `12` (`-12`) và được lên trước.
3. **Chữ cái ghế (`col`)**: cùng nhóm và cùng hàng ghế thì `A < B < ... < F` (ví dụ `31A` trước `31F`).

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

**Giải thuật:**
1. Sao chép `rows = [p[:] for p in passengers]` để không sửa dữ liệu gốc.
2. Với `i` chạy từ `1` đến `len(rows) - 1`:
   - Lưu `current = rows[i]`, `current_key = _boarding_key(current)`, đặt `j = i - 1`.
   - Trong khi `j >= 0` và `current_key < _boarding_key(rows[j])`: dịch `rows[j + 1] = rows[j]` và giảm `j -= 1`.
   - Chèn `rows[j + 1] = current`.
3. Trả về `rows`.

**Lưu đồ:**
```text
[Bắt đầu boarding_order(passengers)]
                 │
                 ▼
  rows = bản chép passengers; i = 1
                 │
                 ▼
            i < len(rows) ? ──(Không)──► Trả rows
                 │ (Có)
                 ▼
  current = rows[i]; key = _boarding_key(current); j = i - 1
                 │
                 ▼
  Khi j >= 0 và key < _boarding_key(rows[j]):
      rows[j + 1] = rows[j]; j -= 1
                 │
                 ▼
  rows[j + 1] = current; i += 1 ──► quay lại vòng i
```

**Chạy tay trên `make_passengers()`**:

| Bước `i` | Khách đang chèn (`key`) | Số phần tử dịch sang phải | Thứ tự mã vé sau bước |
| --- | --- | --- | --- |
| Ban đầu | — | — | `[VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 1` | `VJ1002 (1, -2, A)` | `1` (`VJ1001`) | `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 2` | `VJ1003 (2, -31, F)` | `1` (`VJ1001`) | `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]` |
| `i = 3` | `VJ1004 (0, -18, B)` | `3` (`VJ1001, VJ1003, VJ1002`) | `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]` |
| `i = 4` | `VJ1005 (2, -31, A)` | `2` (`VJ1001, VJ1003`) | `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]` |
| `i = 5` | `VJ1006 (1, -1, C)` | `3` (`VJ1001, VJ1003, VJ1005`) | `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]` |

Độ phức tạp: thời gian xấu nhất/trung bình $O(n^2)$, tốt nhất $O(n)$ khi danh sách gần như đã xếp đúng thứ tự; bộ nhớ phụ $O(n)$ do tạo bản chép mới `rows`.
