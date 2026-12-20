# Phân tích lỗi: Bài 3 - Tra cước chuyến đi Xanh SM

## 1. Nội dung ô 6 và ô 3 sau năm lệnh put

Hàm băm `_index`:
- CX0001 → h = ((((((0*31+67)*31+88)*31+48)*31+48)*31+48)*31+49) % 8 = 6
- CX0002 → h % 8 = 2
- CX0009 → h % 8 = 6
- CX0017 → h % 8 = 3
- CX0028 → h % 8 = 3

Sau 5 lệnh put:
- **Ô 6**: `[["CX0001", 125000], ["CX0009", 0]]`
- **Ô 3**: `[["CX0017", 230000], ["CX0028", 61000]]`

## 2. Chạy tay get("CX0028") với mã hiện tại

Mã hiện tại:
```python
def get(self, code, default=None):
    bucket = self._buckets[self._index(code)]
    if bucket and bucket[0][0] == code:
        return bucket[0][1]
    return None
```

Với code = "CX0028":
- `_index("CX0028")` = 3
- bucket = ô 3 = `[["CX0017", 230000], ["CX0028", 61000]]`
- `bucket[0][0]` = "CX0017" ≠ "CX0028" → điều kiện sai
- Hàm trả về `None` (không phải `default`)

**Kết quả**: Trả `None` dù chuyến CX0028 có trong bảng, vì hàm chỉ kiểm tra cặp đầu tiên của ô và không duyệt tiếp.

## 3. Vì sao CX0017 tra được còn CX0028 thì không, dù hai chuyến chung ô?

- CX0017 là cặp đầu tiên trong ô 3 → `bucket[0][0] == "CX0017"` đúng → trả về 230000
- CX0028 là cặp thứ hai trong ô 3 → `bucket[0][0] == "CX0017"` ≠ "CX0028" → bỏ qua, trả None

**Điều gì quyết định**: Chỉ chuyến nằm ở vị trí đầu tiên (`bucket[0]`) của ô mới tra được. Những chuyến sau cùng ô đều bị bỏ qua.

## 4. Dòng nào làm get("CX0099", -1) trả None?

```python
return None
```

Hàm luôn trả `None` khi không tìm thấy cặp đầu tiên khớp, **bỏ qua tham số `default`**. Đặc tả yêu cầu trả `default` khi không có khóa.

Sửa theo đặc tả: duyệt hết các cặp trong ô, nếu không tìm thấy thì trả `default`.

## 5. Sau khi sửa get, CX0009 có hiện đúng chưa? Vì sao fare_message vẫn báo không tìm thấy?

Sau khi sửa `get` để duyệt hết ô và trả `default` khi không tìm thấy:
- `get("CX0009")` → tìm được cặp `["CX0009", 0]` → trả `0` ✅

Nhưng `fare_message` vẫn báo "Không tìm thấy chuyến CX0009" vì:

```python
def fare_message(ledger, code):
    fare = ledger.get(code)
    if fare:          # <-- LỖI: 0 là falsy trong Python
        return "Chuyến " + code + ": " + money(fare) + "đ"
    return "Không tìm thấy chuyến " + code
```

`if fare:` coi `0` (cước miễn phí) là falsy → nhảy vào nhánh "Không tìm thấy".

**Giá trị nào khác cũng bị `if fare:` coi là "không có"**: `""` (chuỗi rỗng), `None`, `[]` (list rỗng), `False`.

## 6. Cách fare_message phân biệt chuyến 0 đồng với chuyến không có

Sửa `if fare:` thành `if fare is not None:`:

```python
def fare_message(ledger, code):
    fare = ledger.get(code)
    if fare is not None:
        return "Chuyến " + code + ": " + money(fare) + "đ"
    return "Không tìm thấy chuyến " + code
```

**So sánh hai cách**:
- `fare is not None`: An toàn, chỉ phân biệt "không có khóa" với "có giá trị (bao gồm 0)".
- Gọi `get(code, -1)` rồi so với `-1`: **Không an toàn** nếu sau này có cước âm (hoàn tiền) — cước -1 sẽ bị nhầm lẫn với "không có chuyến".

**Khuyên dùng**: `fare is not None`.

## 7. Năm bộ dữ liệu thử

| # | Bộ dữ liệu | Kết quả mong đợi |
|---|-----------|-----------------|
| 1 | Chuyến đầu ô: put("CX0001", 125000), get("CX0001") | 125000 |
| 2 | Chuyến thứ hai, thứ ba cùng ô: put("CX0001",...), put("CX0009", 0), get("CX0009") | 0 (không phải None) |
| 3 | Chuyến 0 đồng: put("CX0009", 0), fare_message(ledger, "CX0009") | "Chuyến CX0009: 0đ" |
| 4 | Mã không có, không có default: get("CX0099") | None |
| 5 | Mã không có, có default: get("CX0099", -1) | -1 |

## 8. Hiệu năng get sau khi sửa

Với hàm băm rải đều, get duyệt hết các cặp trong ô. Khi hệ số tải là 0,5 (trung bình 0,5 cặp/ô), một lần get trung bình so sánh **0,5 cặp** — không làm tra cứu chậm đi đáng kể. Độ phức tạp trung bình O(1).
