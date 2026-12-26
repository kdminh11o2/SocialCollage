# Các lệnh

Chạy trong thư mục SocialCollage. Thêm `-h` để xem tùy chọn, ví dụ `uv run collage make -h`.

## `setup`: kiểm tra máy

```
uv run collage setup [--download] [--profile auto|cpu|cpu-lite|gpu|gpu-lite] [--model medium]
```

Đo cấu hình, chọn hồ sơ, ghi vào `.collage/machine.json`, in những thứ còn thiếu kèm lệnh cài. `--download` tải model và chạy thử.
Mã thoát 0 là `SẴN SÀNG`, 1 là `CHƯA XONG`.

`--profile` và `--model` được nhớ cho các lần sau. Muốn máy tự chọn lại thì dùng `--profile auto`.

## `demo`: thử không cần video

```
uv run collage demo
```

Tự vẽ một video hoạt hình rồi xuất một ảnh 4 khung và một ảnh 6 khung vào `projects/demo/out/mau/`.

## `ingest`: phiên âm

```
uv run collage ingest "<video>" ["<video 2>"] [-p <dự án>] [--prompt "..."] [--lang vi] [--model large-v3]
```

Tạo `projects/<dự án>/loi-thoai.txt`. Chạy lại với video mới để thêm `V2`, `V3` vào cùng dự án. Chạy lại với cùng video thì phiên âm
lại video đó và **đánh số câu lại**.

Video gốc không bị sao chép vào dự án. Chuyển chỗ video thì phải `ingest` lại.

## `relisten`: nghe lại

```
uv run collage relisten <dự án> [--window a,b]... [--all] [--try "câu"]... [--src V2] [--model large-v3]
```

Không có tùy chọn thì nghe lại các câu bị gắn cờ. Kết quả cũng ghi vào `projects/<dự án>/nghe-lai.txt`.

## `frames`: bảng khung hình

```
uv run collage frames <dự án> [--range a,b] [--step 0.2] [--eyes] [--src V2]
```

Tối đa 40 khung mỗi bảng, lưu ở `projects/<dự án>/khung-hinh/`. In kèm `x,y (bề ngang)` của từng khuôn mặt.

## `check`: soát kịch bản

```
uv run collage check <dự án> <tên kịch bản>
```

Đạt thì xuất `kich-ban/<tên>.md` để người dùng duyệt, và liệt kê câu chưa dùng.

## `make`: xuất ảnh

```
uv run collage make <dự án> <tên kịch bản> [--only 01,05] [--scale 2]
```

Tự chạy `check` trước. Ảnh ra `projects/<dự án>/out/<tên>/<số>_<4|6>khung_<tên ý>.jpg`, kèm `_xem-nhanh.jpg`. Với `--only`, ảnh xem
nhanh chỉ còn các bộ vừa xuất.

## Trong một dự án có gì

```
projects/<dự án>/
  project.json      video, câu, mốc giây (máy ghi)
  loi-thoai.txt     lời thoại để đọc
  nghe-lai.txt      lần nghe lại gần nhất
  khung-hinh/       bảng khung hình
  kich-ban/         <tên>.json bạn viết, <tên>.md để duyệt
  out/<tên>/        ảnh hoàn chỉnh
  cache/            khung hình đã giải mã, có thể lớn; xóa được, máy tự tạo lại
```

## Mã lỗi

| Mã | Nghĩa | Cách xử lý |
|---|---|---|
| E001 | không thấy FFmpeg | cài FFmpeg, mở terminal mới |
| E002, E003 | không đọc được hình / tiếng của video | file hỏng hoặc không phải video; thử mở bằng trình phát |
| E010, E011 | sai tên dự án / chưa `ingest` video đó | xem tên đúng trong `projects/` |
| E012 | video gốc đã bị chuyển đi | trả về chỗ cũ hoặc `ingest` lại |
| E013, E014 | không thấy kịch bản / file video | kiểm tra đường dẫn, đặt trong ngoặc kép |
| E020 | không nạp được Whisper | xem [XU-LY-LOI.md](XU-LY-LOI.md) |
| E100, E101 | JSON sai cú pháp / sai cấu trúc | sửa theo vị trí trong thông báo |
| E201 | trỏ tới câu không tồn tại | sửa `line` hoặc `source` |
| E202, E204 | trùng số bộ / không có bộ trong `--only` | sửa `id` |
| E203 | câu không có nguồn mà thiếu `check` | ghi rõ chỗ cần nghe lại |
| E301 | mốc giây nằm ngoài video | sửa `t`, `start_s`, `end_s` |
| E402 | chữ trên ảnh khác lời đã nói | trích lại cho đúng, chỗ cắt ghi `...` |
| E500 | không thấy file logo | đặt vào `assets/brand/` |
| E501, E503 | FFmpeg không lấy được khung hình / không tạo được video mẫu | thử giây khác; cài lại FFmpeg |
