# Phân tích và thiết kế: thiết bị dùng chung

## 1. Phân tích Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ (trường hợp thường) | Trả về trong các bẫy (5 bẫy) |
|---|---|---|---|
| `shared_devices(logins, limit)` | `logins`: `list[tuple[str, str]]` — danh sách cặp `(mã tài khoản, mã thiết bị)` theo thứ tự thời gian.<br>`limit`: `int` — ngưỡng số tài khoản tối thiểu trên 1 thiết bị (`limit >= 2`). | `dict[str, list[str]]` ánh xạ `mã thiết bị chuẩn hóa -> list mã tài khoản khác nhau chuẩn hóa` (giữ thứ tự thiết bị xuất hiện lần đầu trong `logins` và thứ tự tài khoản gặp lần đầu trên thiết bị đó), chỉ gồm thiết bị có `len(accounts) >= limit`. | - **Bẫy 1 (đăng nhập lại):** cặp `(device, account)` lặp lại bị bỏ qua, chỉ tính 1 lần.<br>- **Bẫy 2 (viết khác kiểu):** chuẩn hóa `.strip().upper()` trước khi gộp nên `"dev-a1"`, `"DEV-A1 "` cùng là `"DEV-A1"`; `"kh006"` thành `"KH006"`.<br>- **Bẫy 3 (tài khoản ở nhiều thiết bị):** tài khoản vẫn được liệt kê trong danh sách của từng thiết bị đáng ngờ mà nó xuất hiện.<br>- **Bẫy 4 (`limit < 2` / `logins` rỗng):** `limit <= 1` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins == []` (với `limit >= 2`) trả về `{}`.<br>- **Bẫy 5 (dữ liệu lớn):** 400.000 lượt / 50.000 thiết bị trả về đúng `dict` 50.000 khóa trong < 3 giây. |
| `suspicious_accounts(logins, limit)` | `logins`: `list[tuple[str, str]]`<br>`limit`: `int` | `list[str]` gồm các mã tài khoản chuẩn hóa nằm trên các thiết bị đáng ngờ, không trùng lặp, theo đúng thứ tự xuất hiện lần đầu trong kết quả của `shared_devices(logins, limit)`. | - **Bẫy 1 & 2:** kế thừa trực tiếp từ `shared_devices` (đã chuẩn hóa và bỏ đăng nhập lặp trên cùng thiết bị).<br>- **Bẫy 3 (tài khoản ở nhiều thiết bị đáng ngờ):** dùng `set` kiểm tra đã thêm chưa nên mỗi tài khoản chỉ xuất hiện đúng 1 lần (ở vị trí gặp đầu tiên).<br>- **Bẫy 4:** `limit <= 1` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins == []` hoặc không có thiết bị nào đạt ngưỡng trả về `[]`.<br>- **Bẫy 5:** duyệt tuyến tính trên kết quả `shared_devices`, chạy nhanh dưới 3 giây. |
| `alert_lines(logins, limit)` | `logins`: `list[tuple[str, str]]`<br>`limit`: `int` | `list[str]`, mỗi thiết bị đáng ngờ tạo đúng 1 dòng theo mẫu:<br>`"Thiết bị <DEV>: <số lượng> tài khoản (<KH1>, <KH2>, ...)"`, giữ nguyên thứ tự thiết bị và tài khoản từ `shared_devices`. | - **Bẫy 1, 2, 3:** kế thừa kết quả đã chuẩn hóa và lọc từ `shared_devices`.<br>- **Bẫy 4:** `limit <= 1` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins == []` hoặc không có thiết bị nào đạt ngưỡng trả về `["Không có thiết bị đáng ngờ"]`.<br>- **Bẫy 5:** sinh chuỗi tuyến tính theo số thiết bị/tài khoản đáng ngờ. |

## 2. Thiết kế giải pháp: Khóa `tuple` và kiểm tra đăng nhập lại

- **Cấu trúc dữ liệu sử dụng trong `shared_devices`:**
  1. `accounts_of: dict[str, list[str]]` ánh xạ `device -> list` các tài khoản khác nhau theo đúng thứ tự gặp lần đầu. Từ Python 3.7 trở đi, `dict` bảo toàn thứ tự chèn khóa, nên thứ tự các thiết bị trong `accounts_of` cũng chính là thứ tự thiết bị xuất hiện lần đầu trong nhật ký.
  2. `seen_pairs: set[tuple[str, str]]` lưu các cặp `(device, account)` đã chuẩn hóa (`.strip().upper()`). Trước khi thêm một tài khoản vào `accounts_of[device]`, ta kiểm tra `pair in seen_pairs`. Nhờ bảng băm (`set`), cả thao tác kiểm tra tồn tại (`in`) và thêm mới (`add`) đều có chi phí trung bình $O(1)$.
- **Cấu trúc dữ liệu bổ trợ trong `suspicious_accounts`:**
  - Dùng thêm `seen_accounts: set[str]` kết hợp `result: list[str]` để vừa kiểm tra trùng tài khoản giữa nhiều thiết bị đáng ngờ trong $O(1)$ trung bình, vừa giữ nguyên thứ tự xuất hiện đầu tiên trong kết quả của `shared_devices`.
- **Vì sao khóa trong `set` phải là `tuple` `(device, account)` mà không phải `list` `[device, account]`?**
  - Phần tử của `set` (và khóa của `dict`) trong Python bắt buộc phải **hashable** (có giá trị băm cố định trong suốt vòng đời của đối tượng).
  - `tuple` gồm các phần tử bất biến (`str`) là **bất biến (immutable)** nên cài đặt `__hash__`, có thể tính hàm băm và lưu vào `set`.
  - Ngược lại, `list` là kiểu **khả biến (mutable)** — nội dung có thể thay đổi sau khi chèn, khiến giá trị băm thay đổi và phá vỡ vị trí lưu trong bảng băm. Vì vậy Python không cho phép băm `list` và sẽ ném `TypeError: unhashable type: 'list'` nếu cố dùng `[device, account]` làm phần tử của `set`.

## 3. Chạy tay `shared_devices(logins, 3)`

Dữ liệu kịch bản mẫu ở cuối `thiet_bi_chung.py`:
```python
logins = [
    ("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"),
    ("KH001", "DEV-A1"), ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"),
    ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7"),
]
```

Đầu hàm: kiểm tra `limit = 3 < 2` -> sai (hợp lệ). Khởi tạo `seen_pairs = set()`, `accounts_of = {}`.

| Lượt | Bản ghi gốc -> Chuẩn hóa | Hành động | `seen_pairs` (các cặp `(device, account)` đã gặp) | `accounts_of` (tài khoản theo thiết bị) |
|---|---|---|---|---|
| 1 | `("KH001", "dev-a1")` -> `("KH001", "DEV-A1")` | Mới -> thêm | `{("DEV-A1", "KH001")}` | `{"DEV-A1": ["KH001"]}` |
| 2 | `("KH002", "DEV-B7")` -> `("KH002", "DEV-B7")` | Mới -> thêm | `{("DEV-A1", "KH001"), ("DEV-B7", "KH002")}` | `{"DEV-A1": ["KH001"], "DEV-B7": ["KH002"]}` |
| 3 | `("KH003", "DEV-A1")` -> `("KH003", "DEV-A1")` | Mới -> thêm | `{..., ("DEV-A1", "KH003")}` | `{"DEV-A1": ["KH001", "KH003"], "DEV-B7": ["KH002"]}` |
| 4 | `("KH001", "DEV-A1")` -> `("KH001", "DEV-A1")` | **Trùng** trong `seen_pairs` -> bỏ qua | *(không đổi, 3 phần tử)* | `{"DEV-A1": ["KH001", "KH003"], "DEV-B7": ["KH002"]}` |
| 5 | `("KH004", "DEV-A1 ")` -> `("KH004", "DEV-A1")` | Mới -> thêm | `{..., ("DEV-A1", "KH004")}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002"]}` |
| 6 | `("KH005", "DEV-C3")` -> `("KH005", "DEV-C3")` | Mới -> thêm | `{..., ("DEV-C3", "KH005")}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002"], "DEV-C3": ["KH005"]}` |
| 7 | `("KH002", "DEV-C3")` -> `("KH002", "DEV-C3")` | Mới -> thêm | `{..., ("DEV-C3", "KH002")}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002"], "DEV-C3": ["KH005", "KH002"]}` |
| 8 | `("kh006", "DEV-B7")` -> `("KH006", "DEV-B7")` | Mới -> thêm | `{..., ("DEV-B7", "KH006")}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006"], "DEV-C3": ["KH005", "KH002"]}` |
| 9 | `("KH005", "DEV-B7")` -> `("KH005", "DEV-B7")` | Mới -> thêm | `{..., ("DEV-B7", "KH005")}` (8 phần tử) | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"], "DEV-C3": ["KH005", "KH002"]}` |

**Bước lọc cuối (`len(accounts) >= 3`):**
- `"DEV-A1"`: 3 tài khoản $\ge 3$ -> giữ.
- `"DEV-B7"`: 3 tài khoản $\ge 3$ -> giữ.
- `"DEV-C3"`: 2 tài khoản $< 3$ -> loại.

**Kết quả trả về:** `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}`.

## 4. So sánh kiểm tra đăng nhập lại: `list` vs `set` các cặp

Giả sử một thiết bị `device` hiện đã có $m$ tài khoản khác nhau trong `accounts_of[device]`:

| Tiêu chí | `account in accounts_of[device]` (`list`) | `(device, account) in seen_pairs` (`set`) |
|---|---|---|
| Cơ chế | Tìm kiếm tuyến tính từ đầu đến cuối `list`. | Tính hash của tuple `(device, account)` và tra bảng băm. |
| Chi phí 1 lần kiểm tra | $O(m)$ (trung bình và xấu nhất; đặc biệt khi tài khoản mới chưa có trong `list`, luôn phải duyệt hết toàn bộ $m$ phần tử). | $O(1)$ trung bình (không phụ thuộc vào $m$; xấu nhất $O(u)$ nếu va chạm băm cực đoan, rất hiếm gặp). |
| Chi phí nếu thiết bị nhận $k$ lượt đăng nhập (với $m$ tài khoản khác nhau) | Lên tới $O(k \cdot m)$; trường hợp xấu nhất khi $n$ lượt dồn vào 1 thiết bị có $O(n)$ tài khoản sẽ thành $O(n^2)$. | $O(k)$ trung bình; tổng toàn nhật ký luôn là $O(n)$ trung bình. |
| Bộ nhớ phụ | Không tốn thêm `set`, chỉ lưu `accounts_of`. | Tốn thêm $O(u)$ để lưu `seen_pairs` ($u \le n$ là số cặp duy nhất). |

**Kết luận:** Dùng `set` các cặp `(device, account)` đánh đổi một lượng bộ nhớ phụ tuyến tính $O(u)$ để hạ chi phí kiểm tra từ $O(m)$ xuống $O(1)$ trung bình, đảm bảo toàn bộ thuật toán đạt $O(n)$ trung bình và đáp ứng tốt dữ liệu lớn.

## 5. Lý do kiểm tra `limit` ở đầu hàm

1. **Thất bại sớm (Fail-fast) trong $O(1)$:** Nếu `limit < 2`, hàm báo `ValueError("Ngưỡng phải từ 2 trở lên")` ngay lập tức mà không lãng phí thời gian CPU và bộ nhớ duyệt hàng trăm nghìn bản ghi trong `logins` rồi mới phát hiện tham số sai.
2. **Đảm bảo tính nhất quán khi `logins` rỗng:** Nếu bỏ qua kiểm tra đầu hàm (hoặc trả sớm `{}` khi `not logins`), lời gọi `shared_devices([], 1)` sẽ im lặng trả về `{}` thay vì báo lỗi `ValueError` như đặc tả nghiệp vụ yêu cầu.
3. **Tránh lặp mã giữa các hàm:** Cả `suspicious_accounts` và `alert_lines` đều gọi `shared_devices(logins, limit)` ở dòng đầu tiên, nên khi `shared_devices` kiểm tra `limit < 2` ngay đầu hàm, cả ba hàm đều tự động tuân thủ cùng một quy tắc kiểm tra hợp lệ.

## 6. Bộ dữ liệu thử

Tất cả các trường hợp dưới đây đã được tính tay trước và kiểm chứng bằng chạy thực tế trên `thiet_bi_chung.py` và `pytest -q` (6/6 test đều đạt).

| STT | Mục tiêu (Bẫy phủ) | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Trường hợp thường + Bẫy 1 + Bẫy 2 | `shared_devices(LOGINS, 3)` với `LOGINS` kịch bản mẫu | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` (Khớp) |
| 2 | Bẫy 1 (đăng nhập lại) + Bẫy 2 (hoa/thường, khoảng trắng) | `shared_devices([("KH1", "D"), ("KH1", "D"), ("KH1", "d "), ("KH2", "D")], 3)` | `{}` (chỉ có 2 tài khoản duy nhất `KH1`, `KH2` trên `D`, nhỏ hơn 3) | `{}` (Khớp) |
| 3 | Bẫy 3 (tài khoản trên nhiều thiết bị đáng ngờ) | `suspicious_accounts(LOGINS, 2)` | `["KH001", "KH003", "KH004", "KH002", "KH006", "KH005"]` (`KH005`, `KH002` không bị lặp lại từ `DEV-C3`) | `["KH001", "KH003", "KH004", "KH002", "KH006", "KH005"]` (Khớp) |
| 4 | Bẫy 4 (`limit` sai: 1, 0, -3) | `shared_devices(LOGINS, bad)` với `bad in (1, 0, -3)` | Ném `ValueError("Ngưỡng phải từ 2 trở lên")` cho cả 3 giá trị | Ném `ValueError("Ngưỡng phải từ 2 trở lên")` cho cả 3 giá trị (Khớp) |
| 5 | Bẫy 4 (`logins` rỗng & không có thiết bị đạt ngưỡng) | `shared_devices([], 2)`, `suspicious_accounts([], 2)`, `alert_lines([], 2)`, `alert_lines(LOGINS, 9)` | `{}`, `[]`, `["Không có thiết bị đáng ngờ"]`, `["Không có thiết bị đáng ngờ"]` | `{}`, `[]`, `["Không có thiết bị đáng ngờ"]`, `["Không có thiết bị đáng ngờ"]` (Khớp) |
| 6 | Định dạng cảnh báo | `alert_lines(LOGINS, 3)` | `["Thiết bị DEV-A1: 3 tài khoản (KH001, KH003, KH004)", "Thiết bị DEV-B7: 3 tài khoản (KH002, KH006, KH005)"]` | `["Thiết bị DEV-A1: 3 tài khoản (KH001, KH003, KH004)", "Thiết bị DEV-B7: 3 tài khoản (KH002, KH006, KH005)"]` (Khớp) |
| 7 | Bẫy 5 (dữ liệu lớn: 400.000 lượt / 50.000 thiết bị) | `logins = [("KH%06d" % i, "DEV%05d" % (i % 50000)) for i in range(200000)] * 2`; `shared_devices(logins, 4)` | 50.000 thiết bị, `result["DEV00007"] == ["KH000007", "KH050007", "KH100007", "KH150007"]`, thời gian < 3s | `len = 50000`, `result["DEV00007"] == ["KH000007", "KH050007", "KH100007", "KH150007"]`, chạy hết **0.279 giây** (Khớp) |

## 7. Độ phức tạp

Ký hiệu:
- $n$: số lượt đăng nhập trong `logins`.
- $u \le n$: số cặp `(device, account)` duy nhất sau chuẩn hóa.
- $d \le u$: số thiết bị duy nhất.
- $k \le u$: tổng số lượt tài khoản trên các thiết bị đáng ngờ.
- Độ dài mỗi mã tài khoản và mã thiết bị coi là hằng số nhỏ $O(1)$.

| Hàm | Thời gian (trung bình) | Bộ nhớ phụ | Giải thích lý do |
|---|---|---|---|
| `shared_devices(logins, limit)` | $O(n)$ | $O(u)$ | Duyệt `logins` đúng 1 lần ($n$ bước); mỗi bước chuẩn hóa chuỗi $O(1)$, kiểm tra/thêm `seen_pairs` và cập nhật `accounts_of` tốn $O(1)$ trung bình. Bước lọc cuối duyệt $d \le n$ thiết bị tốn $O(d)$. Tổng thời gian $O(n + d) = O(n)$. Bộ nhớ phụ lưu `seen_pairs` ($u$ tuple) và `accounts_of` ($d$ khóa + tổng cộng $u$ phần tử trong các list) nên tổng là $O(u + d) = O(u) \subseteq O(n)$. |
| `suspicious_accounts(logins, limit)` | $O(n)$ | $O(u)$ | Gọi `shared_devices` tốn $O(n)$ thời gian và $O(u)$ bộ nhớ. Sau đó duyệt qua $k \le u \le n$ phần tử trong `flagged_devices.values()`, mỗi phần tử kiểm tra/thêm vào `seen_accounts` tốn $O(1)$ trung bình và `append` vào `result` tốn $O(1)$. Tổng thời gian $O(n + k) = O(n)$, bộ nhớ phụ $O(u + k) = O(u)$. |
| `alert_lines(logins, limit)` | $O(n)$ | $O(u)$ | Gọi `shared_devices` tốn $O(n)$ thời gian và $O(u)$ bộ nhớ. Sau đó duyệt qua các thiết bị đáng ngờ và nối chuỗi `", ".join(accounts)` với tổng số tài khoản là $k \le u \le n$, tốn $O(k)$ thời gian và $O(k)$ bộ nhớ cho các dòng kết quả. Tổng thời gian $O(n + k) = O(n)$, bộ nhớ phụ $O(u + k) = O(u)$. |
