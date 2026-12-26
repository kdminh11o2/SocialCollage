# Quy trình: từ video tới ảnh

Dành cho trợ lý AI. Đọc `AGENTS.md` trước để nắm luật.

## 1. Phiên âm

```
uv run collage ingest "<video>" -p <tên dự án> --prompt "tên người, địa danh, từ chuyên môn"
```

Có tên riêng hay từ khó mà người dùng đã nhắc thì cho vào `--prompt`. Đọc `projects/<dự án>/loi-thoai.txt`. Video dài thì chạy ở
chế độ nền.

## 2. Nghe lại

Phiên âm lần đầu chỉ để biết video nói gì. **Mọi câu định đưa lên ảnh phải nghe lại:**

```
uv run collage relisten <dự án> --all                  # video dưới ~3 phút
uv run collage relisten <dự án> --window 0,6.5 --window 21,27   # video dài: chỉ các câu định dùng
```

Cách đọc kết quả:

- Các cách nghe giống nhau, câu tròn nghĩa, khớp với lần phiên âm đầu: dùng được.
- Từ nằm trong `[ngoặc vuông]`: các cách nghe không thống nhất. Nghĩ ra 2-4 khả năng hợp ngữ cảnh rồi chấm điểm trên âm thanh,
  viết **cả câu**, không chỉ một từ:

  ```
  uv run collage relisten <dự án> --window 0,6.5 --try "cả câu với khả năng 1" --try "cả câu với khả năng 2"
  ```

  Điểm gần 0 hơn là khớp hơn. Chênh dưới 0,3 coi như không phân biệt được.
- Các cách nghe giống nhau mà câu vô nghĩa: vẫn có thể cùng sai. Thử cửa sổ lệch đi 0,5-1 giây.
- Vẫn không chắc: chỉ dùng phần chắc chắn, chỗ còn lại thay bằng `...`, và ghi `check`.

**Máy không có card (hồ sơ `cpu`, `cpu-lite`)** dùng model nhẹ, hay nghe sai mà vẫn trôi chảy, và mọi cách nghe đều giống nhau
nên không có `[ngoặc vuông]` nào báo trước. Ví dụ thật: "nắm tay nhau" bị model small nghe thành "ấm tay nhau". Vì vậy chọn một
trong hai:

- Nghe các câu sẽ lên ảnh thêm một lần bằng `--model large-v3` (lần đầu tải 3,1 GB; nên có từ 16 GB RAM). Hỏi người dùng trước khi tải.
- Không tải được thì ghi `check` cho **mọi** câu và nói rõ người dùng cần nghe lại toàn bộ trước khi đăng.

## 3. Xem hình

```
uv run collage frames <dự án>                 # cả video, để biết có những cảnh nào
uv run collage frames <dự án> --range 12,18   # quanh câu định dùng
```

Mở ảnh bảng trong `projects/<dự án>/khung-hinh/`. Lệnh còn in tâm khuôn mặt của từng khung, dùng để đặt `crop`.

## 4. Nghĩ phương án: nhiều nhất có thể

Đi lần lượt qua các góc dưới đây. Góc nào video có chất liệu thì viết thành bộ, có thể nhiều bộ cho một góc.

| Góc | Cách làm | Thường hợp |
|---|---|---|
| Trọn câu chuyện | Mở, diễn biến, bước ngoặt, kết | 6 khung |
| Một câu đắt nhất | Chia một câu ra 4 nhịp, khung cuối là chữ đau hoặc đẹp nhất | 4 khung |
| Lật ý | Hai khung đầu khiến người xem nghĩ A, hai khung sau thành B | 4 khung |
| Đối lập | Trước/sau, dài/ngắn, buồn/vui, hai người hai ý | 4 khung |
| Hỏi và đáp | Khung hỏi, khung đáp, xen phản ứng | 4 hoặc 6 khung |
| Lời và phản ứng | Người nói xen người nghe (dùng `moment`) | 4 hoặc 6 khung |
| Lời khuyên, danh sách | Mỗi khung một ý, cùng cấu trúc câu | 4 hoặc 6 khung |
| Một nhân vật | Chỉ lời và nét mặt của một người | 4 khung |
| Hài hoặc tréo ngoe | Câu nghiêm túc cạnh nét mặt cùng lúc đó | 4 khung |
| Chỉ hình, ít chữ | Chuỗi hành động nhỏ, một câu chốt | 4 hoặc 6 khung |

Nguyên tắc:

- Các bộ phải khác nhau về **ý**, không chỉ đổi thứ tự khung. Một câu hay được phép xuất hiện ở nhiều bộ với vai trò khác nhau.
- Đọc riêng 4 hoặc 6 dòng chữ, không xem video, vẫn phải hiểu chuyện. Không hiểu thì sửa hoặc bỏ.
- Khung 1 phải khiến người ta dừng lại. Khung cuối phải có cái để nhớ.
- Một ý gọn thì 4 khung. Có diễn biến hoặc nhiều người thì 6 khung. Đừng kéo giãn 4 ý thành 6 khung.
- Không ép đủ số: bộ yếu thì bỏ. Mốc tham khảo: một video 54 giây có 8 câu nghe được đã bóc ra 11 bộ.
- `check` in dòng `CHƯA DÙNG` liệt kê câu chưa bộ nào trích. Xem lại từng câu trước khi kết luận là hết ý.

## 5. Chữ trên ảnh

- Mỗi khung 1-3 dòng, mỗi dòng nên từ 19 ký tự trở xuống. Cả bộ dùng chung một cỡ chữ, nên một dòng dài làm nhỏ chữ của cả bộ.
- Ngắt dòng theo cụm nghĩa: "em vẫn / pha cà phê", không phải "em vẫn pha / cà phê".
- Tên người nói (`speaker`) chỉ cần khi có hơn một người nói và dễ nhầm. Dùng vai như "Mẹ", "Sếp".

## 6. Chọn khung hình

- Ưu tiên khung đúng lúc câu được nói. `kich-ban/<tên>.md` ghi "hình khác lúc nói" khi lệch hơn 3 giây; được phép khi cùng người,
  cùng cảnh và không làm đổi nghĩa.
- Trong một bộ, xen cỡ cảnh: toàn, trung, cận. Đổi bằng `crop`.
- Soi mắt trước khi chốt: `frames --range <t-0.5>,<t+0.5> --eyes`. Bỏ khung nhắm mắt, há miệng xấu, tóc che mặt, nhòe.
- Đừng để đầu bị cắt ngang, hay nửa mặt người lạ ở mép khung.
- `crop.w` nhỏ thì phóng to nhiều. Video 1080p nên giữ `w` từ 0,35 trở lên. Lệnh `make` cảnh báo khi quá sát.

## 7. Viết, soát, xuất

Viết `projects/<dự án>/kich-ban/<tên>.json` theo [DINH-DANG-KICH-BAN.md](DINH-DANG-KICH-BAN.md), rồi:

```
uv run collage check <dự án> <tên>
uv run collage make <dự án> <tên>
```

Mở `out/<tên>/_xem-nhanh.jpg`, rồi mở **từng ảnh**. Với mỗi ảnh tự hỏi:

- Chữ có đọc được ở cỡ điện thoại, có che mặt không?
- Mọi người có mở mắt, có ai bị cắt đầu không?
- Đọc bốn hoặc sáu khung có ra một ý trọn vẹn không?

Sửa rồi xuất lại riêng bộ đó: `make <dự án> <tên> --only 03`. Dòng `WARN chữ che mặt` có thể báo nhầm: nhìn ảnh để quyết định.

## 8. Giao

Theo mục "Báo kết quả" trong `AGENTS.md`. Người dùng chốt bộ nào thì có thể xuất lớn gấp đôi bằng `--only ... --scale 2`; với video
1080p, ảnh to hơn nhưng không nét thêm.
