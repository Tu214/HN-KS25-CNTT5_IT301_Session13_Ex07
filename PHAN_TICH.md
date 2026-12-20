# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

Mã hiện tại khởi tạo `groups = dict.fromkeys(["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"], [])`. Cả ba quận cùng trỏ vào **một** list `L`. Mỗi chuyến thuộc quận được theo dõi làm `L.append(code)`, chuyến ngoài danh sách thì `groups["Khác"] = [code]` (gán list mới, ghi đè).

| Chuyến | groups sau chuyến |
|---|---|
| `CX101`, Ba Đình | `Ba Đình`, `Cầu Giấy`, `Hai Bà Trưng` đều là `['CX101']` |
| `CX102`, Cầu Giấy | cả ba quận đều là `['CX101', 'CX102']` |
| `CX103`, Ba Đình | cả ba quận đều là `['CX101', 'CX102', 'CX103']` |
| `CX104`, Long Biên (ngoài danh sách) | ba quận như trên; thêm `Khác = ['CX104']` |
| `CX105`, Cầu Giấy | cả ba quận đều là `['CX101', 'CX102', 'CX103', 'CX105']`; `Khác = ['CX104']` |
| `CX106`, Ba Đình | cả ba quận đều là `['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `Khác = ['CX104']` |
| `CX107`, Gia Lâm (ngoài danh sách) | ba quận như trên; `Khác = ['CX107']` (list cũ bị ghi đè) |

Có **1** đối tượng list cho cả ba quận (cộng thêm một list riêng của `"Khác"`). Kiểm chứng bằng `id(...)` khi chạy mã hiện tại: `id(groups["Ba Đình"])`, `id(groups["Cầu Giấy"])`, `id(groups["Hai Bà Trưng"])` có cùng một giá trị (trong lần chạy thử là `140089216876288`), và `len({id(...) for ...})` bằng 1.

## 2. Vì sao các quận dùng chung list

`[]` trong `dict.fromkeys(districts, [])` chỉ được tạo **một lần** trước khi gọi hàm, rồi `fromkeys` gán đúng đối tượng đó làm giá trị cho mọi khóa. Gán không sao chép, nên ba khóa là ba "tên" của cùng một list; `append` qua tên nào cũng thấy ở cả ba tên.

Viết lại phần khởi tạo để mỗi quận có list riêng:

```python
groups = {district: [] for district in districts}
```

Biểu thức `[]` nằm trong vế giá trị của dict comprehension nên được tính lại cho **từng** khóa, tạo ra một list mới mỗi lần.

## 3. Lỗi của khóa "Khác"

Dòng `groups["Khác"] = [code]` trong nhánh `else`. Mỗi chuyến ngoài danh sách **gán lại** khóa `"Khác"` bằng một list mới chỉ có chuyến đó, nên list cũ (kể cả `CX104`) bị ghi đè và cuối cùng chỉ còn chuyến cuối là `CX107`.

Sửa bằng `setdefault`:

```python
groups.setdefault("Khác", []).append(code)
```

Lần đầu khóa chưa có nên `setdefault` tạo list rỗng gắn vào `"Khác"` rồi trả list đó; các lần sau trả lại đúng list đã có để `append` tiếp. Hoặc sửa bằng `if`:

```python
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

Hai cách cùng độ phức tạp: mỗi chuyến tốn O(1) trung bình (tra khóa trong bảng băm rồi `append`). Cách `setdefault` chỉ tra khóa một lần nhưng luôn tạo một list `[]` tạm (bỏ đi nếu khóa đã có); cách `if` tra khóa hai lần nhưng không tạo list thừa. Chênh lệch là hằng số, không đổi Big-O.

## 4. max(groups, key=len) so sánh gì

`max` duyệt qua các **khóa** của dict (tên quận), và `key=len` lấy `len(khóa)`, tức là **số ký tự của tên quận**, không phải số chuyến. Với kịch bản:

| Khóa | `len(khóa)` |
|---|---|
| Ba Đình | 7 |
| Cầu Giấy | 8 |
| Hai Bà Trưng | 12 |
| Khác | 4 |

`Hai Bà Trưng` có tên dài nhất (12 ký tự) nên được chọn, dù quận đó không có chuyến nào.

Viết lại `busiest` bằng vòng lặp:

```python
def busiest(groups):
    best_district = None
    best_count = -1
    for district, codes in groups.items():
        if len(codes) > best_count:      # > : bằng nhau thì giữ quận đứng trước
            best_district = district
            best_count = len(codes)
    return best_district
```

`groups` rỗng thì vòng lặp không chạy và trả `None`. `best_count` bắt đầu bằng `-1` để quận đầu tiên, dù có 0 chuyến, vẫn được chọn.

## 5. Quy tắc khi bằng nhau

Điều kiện `>` chỉ đổi quận được chọn khi quận đang xét có **nhiều chuyến hơn hẳn**, nên khi bằng nhau quận đứng trước (đã được chọn) được giữ. Nếu đổi thành `>=`, quận đứng **sau** thắng khi bằng nhau. Ví dụ `{"Ba Đình": ["CX2"], "Cầu Giấy": ["CX1"]}`: với `>` ra `Ba Đình`, với `>=` ra `Cầu Giấy`.

Đặc tả cần quy tắc rõ ràng cho trường hợp bằng nhau vì nếu không, hai cách cài đặt đều "đúng" nhưng cho kết quả khác nhau, trưởng ca có thể điều xe dự phòng tới hai quận khác nhau với cùng một dữ liệu, và test không thể kiểm tra được.

## 6. Độ phức tạp

n là số chuyến, k là số quận theo dõi.

- Khởi tạo `groups` bằng dict comprehension: O(k).
- Vòng lặp: mỗi chuyến tốn một lần tra khóa và một lần `append`, đều O(1) trung bình, nên O(n).
- Tổng `group_by_district`: **O(k + n)** thời gian (trung bình), và O(k + n) bộ nhớ cho dict cùng các list.
- `busiest`: O(k + 1) = O(k), duyệt mỗi quận một lần (lấy `len` của list là O(1)).

Kiểm tra `district in groups` là tra khóa trong bảng băm, O(1) trung bình. Không kiểm tra `district in districts` vì `districts` là list: phải so từng phần tử, O(k) mỗi chuyến, làm tổng thành O(n·k) (với 60.000 chuyến và 20 quận đã là hàng triệu phép so sánh). Ngoài ra `"Khác"` được thêm vào `groups` chứ không có trong `districts`, nên kiểm tra trong `districts` còn mô tả sai trạng thái thật của dict.

## 7. Thứ tự khóa

Thứ tự khóa là: các quận trong `districts` theo đúng thứ tự (dict comprehension thêm khóa lần lượt, và dict của Python giữ thứ tự thêm vào), rồi `"Khác"` (nếu có) ở cuối.

`"Khác"` luôn đứng cuối mà không cần sắp xếp vì mọi khóa quận đã được tạo **ngay từ lúc khởi tạo**, trước vòng lặp qua chuyến; `"Khác"` chỉ được thêm vào trong vòng lặp, tức là sau tất cả các quận. Khi không có chuyến ngoài danh sách thì `"Khác"` không bao giờ được tạo.

## 8. Bộ dữ liệu thử

Kết quả mong đợi tính tay trước; cột "Sau khi sửa" là kết quả chạy thật.

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Không có chuyến: `trips = []`, `districts = ["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": [], "Cầu Giấy": []}`, không có `"Khác"`; `busiest` ra `Ba Đình` (cùng 0 chuyến, lấy quận đứng trước) | `{'Ba Đình': [], 'Cầu Giấy': []}`, `Ba Đình` |
| Mọi chuyến ở quận ngoài danh sách: `[("CX1","Long Biên"), ("CX2","Gia Lâm")]`, `districts = ["Ba Đình"]` | `{"Ba Đình": [], "Khác": ["CX1", "CX2"]}`; `busiest` ra `Khác` (2 chuyến) | `{'Ba Đình': [], 'Khác': ['CX1', 'CX2']}`, `Khác` |
| Danh sách quận rỗng: `[("CX1","Ba Đình"), ("CX2","Cầu Giấy")]`, `districts = []` | `{"Khác": ["CX1", "CX2"]}` | `{'Khác': ['CX1', 'CX2']}` |
| Hai quận bằng số chuyến: `[("CX1","Cầu Giấy"), ("CX2","Ba Đình")]`, `districts = ["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": ["CX2"], "Cầu Giấy": ["CX1"]}`; `busiest` ra `Ba Đình` (đứng trước trong `districts`) | `{'Ba Đình': ['CX2'], 'Cầu Giấy': ['CX1']}`, `Ba Đình` |
| Quận tên dài nhất nhưng ít chuyến nhất: `[("CX1","Ba Đình"), ("CX2","Ba Đình"), ("CX3","Hai Bà Trưng")]`, `districts = ["Ba Đình", "Hai Bà Trưng"]` | `busiest` ra `Ba Đình` (2 chuyến), không phải `Hai Bà Trưng` (tên dài hơn nhưng 1 chuyến) | `Ba Đình` |

Ngoài ra `python gom_chuyen.py` in đúng 5 dòng ở mục 1 của đề và `pytest -q` báo 5 test đều qua. Lưu ý `busiest({})` trả `None`, và `"Khác"` cũng được tính như một quận khi tìm quận đông nhất (dữ liệu thử thứ hai ra `Khác`).