# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled` | `orders`: `list[tuple[str, str]]` (danh sách các bộ `(mã_đơn, trạng_thái)`). | Số nguyên `int` là số lượng đơn đã hủy bị xóa; đồng thời sửa trực tiếp list `orders` tại chỗ chỉ giữ lại các đơn chưa hủy theo đúng thứ tự ban đầu. | - Danh sách rỗng `[]` hoặc không có đơn hủy nào: giữ nguyên list, trả về `0`.<br>- Tất cả đơn đều hủy: làm rỗng list (`[]`), trả về `len(orders)`.<br>- Hai đơn hủy đứng cạnh nhau hoặc viết hoa/thường lẫn dấu cách (`" cancelled "`): xóa sạch không bỏ sót. |
| `keep_last` | - `orders`: `list` (danh sách đơn hiện tại).<br>- `k`: `int` (số lượng đơn mới nhất ở cuối list cần giữ). | Số nguyên `int` là số đơn cũ ở đầu danh sách đã bị bỏ; sửa trực tiếp `orders` tại chỗ chỉ giữ `k` phần tử cuối. | - `k >= len(orders)`: giữ nguyên toàn bộ list, trả về `0`.<br>- `k <= 0` (ví dụ `k = 0` hoặc `k = -4`): làm rỗng list (`[]`), trả về `len(orders)`.<br>- `orders` rỗng `[]`: trả về `0`. |
| `cleanup_message` | - `orders`: `list[tuple[str, str]]`<br>- `k`: `int` | Chuỗi thông báo dạng: `"Đã xóa <x> đơn hủy, bỏ <y> đơn cũ, còn <z> đơn."` (thực hiện xóa đơn hủy trước, sau đó mới giữ `k` đơn cuối). | - Hoạt động đúng cả khi toàn bộ đơn bị hủy, không có đơn hủy, `k <= 0`, hoặc danh sách lớn `200.000` đơn (xử lý dưới 1 giây). |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

- **Vì sao bản cũ (duyệt xuôi rồi gọi `.remove()` hoặc `.pop(i)` trong vòng lặp) bị bỏ sót đơn hủy:**
  - Khi duyệt bằng chỉ số `i` từ trái sang phải (`0, 1, 2...`), nếu phần tử tại `i` là đơn hủy và bị xóa bằng `pop(i)`, toàn bộ các phần tử đứng sau lập tức **dồn sang trái 1 ô**. Phần tử kế tiếp vốn nằm ở `i + 1` nay tụt xuống nằm ngay tại vị trí `i`.
  - Ở vòng lặp kế tiếp, biến đếm `i` tự động tăng lên `i + 1`, khiến chương trình **nhảy qua và bỏ sót** phần tử vừa tụt xuống vị trí `i`. Vì vậy, nếu có hai đơn hủy đứng liền nhau (như `GF2` và `GF3`), đơn thứ hai chắc chắn bị bỏ sót.
- **Số tham chiếu phải dịch ở bản cũ:**
  - Mỗi lần gọi `pop(i)` trên danh sách $n$ phần tử phải dồn trái trung bình $\frac{n}{2}$ tham chiếu. Nếu có khoảng $m$ đơn hủy (với $m \approx \frac{n}{3}$ như kịch bản $200.000$ đơn), tổng số tham chiếu phải dịch là $\approx \frac{n^2}{6} = O(n^2)$ (hơn $6,6$ tỷ lần dịch tham chiếu), làm treo hệ thống quá 1 giây.

## 3. Cách dọn một lượt; chạy tay ví dụ

- **Cách dọn một lượt (Kỹ thuật hai con trỏ `read_idx` và `write_idx`):**
  - Dùng `read_idx` duyệt tuần tự từng phần tử từ `0` đến `len(orders) - 1`, và dùng `write_idx` đánh dấu vị trí tiếp theo sẽ ghi đơn hợp lệ.
  - Nếu `orders[read_idx]` **không** bị hủy: chép `orders[write_idx] = orders[read_idx]` và tăng `write_idx` lên 1.
  - Nếu `orders[read_idx]` bị hủy: bỏ qua (không tăng `write_idx`).
  - Kết thúc vòng lặp, cắt bỏ toàn bộ phần dư từ `write_idx` đến cuối bằng `del orders[write_idx:]`.

**Chạy tay với `orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE")]`:**

| Bước | Chỉ số đọc (`read_idx`) | Chỉ số ghi (`write_idx`) | Hành động & List `orders` sau bước |
|---|---|---|---|
| Khởi tạo | — | `0` | `[GF1(DONE), GF2(CANC), GF3(canc), GF4(DONE)]` |
| 1 | `0` (`GF1`, DONE) | `0 -> 1` | Giữ lại: ghi `orders[0] = GF1` $\rightarrow$ `[GF1, GF2, GF3, GF4]` |
| 2 | `1` (`GF2`, CANCELLED) | `1` | Bỏ qua đơn hủy (`write_idx` giữ nguyên `1`) $\rightarrow$ `[GF1, GF2, GF3, GF4]` |
| 3 | `2` (`GF3`, cancelled) | `1` | Bỏ qua đơn hủy liền kề (`write_idx` giữ nguyên `1`) $\rightarrow$ `[GF1, GF2, GF3, GF4]` |
| 4 | `3` (`GF4`, DONE) | `1 -> 2` | Giữ lại: ghi `orders[1] = GF4` $\rightarrow$ `[GF1, GF4, GF3, GF4]` |
| Kết thúc | Hết list (`4`) | `2` | Cắt phần dư `del orders[2:]` $\rightarrow$ **`[("GF1", "DONE"), ("GF4", "DONE")]`** (đã xóa `4 - 2 = 2` đơn) |

## 4. `keep_last` có ghi đè không

- **Có thể dùng ghi đè hoặc xóa lát cắt tại chỗ (`del orders[:drop_count]`):**
  - Trong `keep_last(orders, k)`, để giữ lại `k` đơn mới nhất ở cuối danh sách (tức bỏ đi `drop_count = n - k` đơn cũ ở đầu danh sách), nếu tự cài bằng vòng lặp thì ta sẽ **ghi đè** `k` phần tử cuối lên đầu danh sách (`orders[i] = orders[drop_count + i]` với `i` từ `0` đến `k - 1`) rồi cắt phần đuôi `del orders[k:]`.
  - Trong Python, câu lệnh `del orders[:drop_count]` thực hiện chính xác thao tác dịch chuyển `k` tham chiếu từ vị trí `drop_count` lên đầu mảng ở tầng C và thu gọn kích thước list ngay trên vùng nhớ của đối tượng `orders` hiện tại (không tạo list mới, đảm bảo `same is orders` luôn là `True`).

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `ORDERS` (7 đơn, 3 đơn hủy liền nhau), `k = 3` | `"Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn."`, list còn `["GF4", "GF5", "GF7"]`, `same is orders == True` | Đạt |
| Toàn bộ đơn đều hủy: `[("A", "CANCELLED"), ("B", "cancelled")]` | `remove_cancelled` trả về `2`, list trở thành `[]` | Đạt |
| Không có đơn hủy: `[("A", "DONE")]` | `remove_cancelled` trả về `0`, list giữ nguyên `[("A", "DONE")]` | Đạt |
| Biên của `keep_last` trên `[1, 2, 3]` với `k = 5`, `k = 0`, `k = -4` | `k=5` trả về `0` (`[1,2,3]`); `k=0` trả về `3` (`[]`); `k=-4` trả về `3` (`[]`) | Đạt |
| Danh sách lớn `200.000` đơn (`k % 3 == 0` hủy), `k = 1000` | `"Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."`, đơn đầu `"GF198500"`, chạy dưới 1 giây | Đạt (~0.05 giây) |

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ (xóa phần tử trong vòng lặp) | **$O(n^2)$** — mỗi lần xóa dịch chuyển $O(n)$ tham chiếu phía sau. | **$O(1)$** (sửa trực tiếp trên list). |
| `remove_cancelled` (hai con trỏ 1 lượt) | **$O(n)$** — duyệt qua danh sách đúng 1 lần, mỗi phần tử hợp lệ được ghi tối đa 1 lần. | **$O(1)$** — chỉ dùng thêm 2 biến nguyên `read_idx` và `write_idx`, sửa tại chỗ. |
| `keep_last` (xóa lát cắt đầu tại chỗ) | **$O(k)$** (tối đa $O(n)$) — dịch chuyển đúng $k$ phần tử cuối lên đầu mảng. | **$O(1)$** — không cấp phát danh sách mới, sửa trực tiếp trên `orders`. |
```[cite: 26, 27, 28]