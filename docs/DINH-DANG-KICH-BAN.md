# Định dạng file kịch bản

File JSON (UTF-8) đặt ở `projects/<dự án>/kich-ban/<tên>.json`. Luật đầy đủ nằm ở
[kichban.schema.json](../socialcollage/schemas/kichban.schema.json); lệnh `check` soát theo đó. Mẫu chạy được: chạy
`uv run collage demo` rồi mở `projects/demo/kich-ban/mau.json`.

```json
{
  "lines": {
    "L01": {"start_s": 0.0, "end_s": 4.0, "source": ["S001"],
            "text": "Ngày đầu đi làm, sếp hỏi em biết làm gì, em nói em biết pha cà phê"},
    "L02": {"start_s": 8.0, "end_s": 12.0, "source": ["S003"],
            "text": "Cảm ơn sếp, vì hôm đó đã không cười em",
            "check": "từ 'cười' nghe chưa rõ, giây 11"}
  },
  "sets": [
    {
      "id": "01",
      "title": "Ly cà phê ngày đầu",
      "note": "Lật ý: tưởng bị chê, hóa ra được cảm ơn",
      "panels": [
        {"t": 0.5, "line": "L01", "text": ["Ngày đầu đi làm", "sếp hỏi em", "biết làm gì"]},
        {"t": 2.5, "line": "L01", "text": ["Em nói", "em biết", "pha cà phê"], "crop": {"x": 0.32, "y": 0.5, "w": 0.62}},
        {"t": 3.0, "moment": ["Mặt sếp lúc đó"], "crop": {"x": 0.7, "y": 0.46, "w": 0.58}},
        {"t": 10.5, "line": "L02", "text": ["Cảm ơn sếp...", "đã không cười em"]}
      ]
    }
  ]
}
```

## `lines`: lời đã nói, đã nghe kiểm tra

| Trường | Ý nghĩa |
|---|---|
| `start_s`, `end_s` | mốc giây của câu trong video |
| `text` | lời đúng như đã nói, sau khi nghe lại |
| `source` | mã câu trong `loi-thoai.txt`. Để `[]` nếu máy không phiên âm ra, khi đó bắt buộc có `check` |
| `check` | chỗ nghe chưa chắc. Hiện ở đầu file `.md` để người dùng nghe lại |
| `src` | `V2`, `V3`... nếu dự án có nhiều video (mặc định `V1`) |

## `sets`: mỗi bộ là một ảnh

| Trường | Ý nghĩa |
|---|---|
| `id` | hai chữ số, không trùng |
| `title` | tên ý tưởng, dùng đặt tên file, không hiện trên ảnh |
| `note` | ghi chú cho người duyệt, không hiện trên ảnh |
| `panels` | đúng 4 hoặc 6 khung, đọc trái sang phải rồi trên xuống dưới |

## Một khung

| Trường | Ý nghĩa |
|---|---|
| `t` | giây của khung hình trong video |
| `line` + `text` | lời trích: `line` là một mã hoặc danh sách mã theo thứ tự, `text` là từng dòng chữ |
| `moment` | thay cho `line` + `text` khi không có lời: tả điều nhìn thấy, code tự thêm ngoặc đơn |
| `speaker` | tên vai đặt trước lời, ví dụ `"Mẹ"` ra `MẸ: ...` |
| `crop` | `x`, `y` là tâm vùng cắt, `w` là bề ngang, đều từ 0 đến 1 theo khung hình gốc. Bỏ trống thì lấy cả bề ngang và bám theo khuôn mặt |
| `at` | `"bottom"` (mặc định) hoặc `"top"` khi chữ dưới che mặt |
| `src` | video khác, như trên |

Chữ tự viết hoa toàn bộ. Dấu câu và viết hoa không ảnh hưởng tới việc so với lời nói; **từ và thứ tự từ thì có**.

## `style` và `size_6` (không bắt buộc)

| Trường | Mặc định | Ý nghĩa |
|---|---|---|
| `style.logo` | không có | `{"file": "brand/logo.png", "corner": "top-right", "width": 0.18, "margin": 0.03}` |
| `style.color` | `#FFFFFF` | màu chữ |
| `style.size` | `0.086` | cỡ chữ lớn nhất, theo bề ngang một khung |
| `style.case` | `upper` | `as_is` để giữ nguyên chữ thường/hoa |
| `style.gap`, `style.gap_color` | `4`, `#FFFFFF` | đường kẻ giữa các khung |
| `size_6` | `[1080, 1350]` | kích thước ảnh **6 khung**. Ảnh 4 khung luôn 1080x1350 |

Font, bóng chữ và việc không có viền là cố định, không có trường nào để đổi.
