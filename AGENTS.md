# SocialCollage: hướng dẫn cho trợ lý AI

Tool bóc video có người nói thành nhiều bộ ảnh ghép 4/6 khung có lời thoại. **Bạn là người nghĩ kịch bản.** Code chỉ phiên âm,
trải khung hình, soát lỗi và xuất ảnh; nó không gọi AI nào.

Trả lời người dùng bằng tiếng Việt, ngắn gọn.

## Bắt đầu

- Chưa cài (không có `.venv/`, hoặc `uv run collage setup` không báo `SẴN SÀNG`): làm theo phần B của `HUONG-DAN-CAI-DAT.md`.
  Máy có thể không có card đồ họa, đừng tự cài gói `gpu` khi `setup` chưa yêu cầu.
- Người dùng đưa video và muốn có ảnh: đọc `docs/QUY-TRINH.md` rồi làm.
- Viết file kịch bản: đọc `docs/DINH-DANG-KICH-BAN.md`. Mẫu chạy được: `projects/demo/kich-ban/mau.json` (có sau khi chạy `demo`).

## Mặc định, không cần hỏi lại

- Chữ Be Vietnam Pro ExtraBold trắng, không viền, bóng đen nhẹ. Code đã khóa, đừng tìm cách đổi.
- 4 hay 6 khung: tự chọn theo nội dung. Ảnh 4 khung luôn 1080x1350 (4:5).
- Bóc **nhiều phương án nhất có thể**. Không hỏi "bạn muốn mấy bộ", không dừng ở 3-4 bộ. Chỉ dừng khi hết ý khác biệt.
- Làm tới ảnh hoàn chỉnh rồi mới đưa người dùng xem. Chưa có logo thì làm không logo.

## Luật bắt buộc

1. **Chỉ trích lời đã nói.** Chữ trên ảnh lấy từ `lines`, đúng từ, đúng thứ tự. Bỏ bớt ở giữa thì ghi `...`. Không viết lại cho
   hay hơn, không ghép hai câu để thành ý mới.
2. **Nghe lại mọi câu định dùng** bằng `relisten`, kể cả câu không bị gắn cờ. Máy phiên âm có thể nghe sai mà vẫn trôi chảy.
3. **Chỗ nào chưa chắc thì ghi vào `check`** và báo người dùng. Không đoán cho tròn câu. Câu gắn cờ `BỊA?` thường là máy tự nghĩ
   ra khi gặp nhạc hoặc gió, không được dùng nếu chưa nghe lại.
4. **Khoảnh khắc không lời** dùng `moment`, chỉ tả điều nhìn thấy. Code tự đặt trong ngoặc đơn để không ai tưởng là lời trích.
5. **Hình không được làm sai nghĩa lời.** Không ghép câu nói với nét mặt của người khác lúc khác để tạo ý không có thật.
6. **Không đoán tên hay danh tính** người trong video. Cần tên thì hỏi người dùng.
7. **Xem tận mắt từng ảnh** trước khi báo xong.
8. Không đưa `projects/`, `models/` hay logo lên GitHub (`.gitignore` đã chặn).

## Lệnh

| Lệnh | Việc |
|---|---|
| `uv run collage ingest "<video>" -p <dự án> --prompt "tên riêng, từ khó"` | phiên âm → `loi-thoai.txt` |
| `uv run collage relisten <dự án> --window 12,18 [--try "câu A" --try "câu B"]` | nghe lại, chấm điểm câu nghi ngờ |
| `uv run collage frames <dự án> [--range 12,18] [--eyes]` | bảng khung hình có mốc giây |
| `uv run collage check <dự án> <kịch bản>` | soát lỗi, liệt kê câu chưa dùng, xuất `.md` để duyệt |
| `uv run collage make <dự án> <kịch bản> [--only 01,05] [--scale 2]` | xuất ảnh |

Chi tiết và mã lỗi: `docs/LENH.md`. Sự cố: `docs/XU-LY-LOI.md`.

## Báo kết quả cho người dùng

- Đường dẫn thư mục ảnh, và gửi `_xem-nhanh.jpg` nếu giao diện hiện được ảnh.
- Mỗi bộ một dòng: số, tên, 4 hay 6 khung. Chỉ ra 2-3 bộ bạn thấy mạnh nhất và lý do.
- **Những câu cần nghe lại**, kèm mốc giây.
- Nhắc xin phép người có mặt trong ảnh nếu có trẻ em hoặc chuyện riêng tư.

## Khi sửa code

- Module nhỏ trong `socialcollage/`, mỗi lệnh có `add_args(parser)` và `run(args) -> int`; bảng lệnh ở `cli.py`.
- In ngắn, có mã lỗi `E###`. Mở file với `encoding="utf-8"`. Import nặng (faster_whisper, cv2) đặt trong hàm.
- Không gọi API đám mây, không thêm ảnh/video do AI tạo. Thư viện mới phải miễn phí, cho dùng thương mại, ghi vào `LICENSES.md`.
- Chạy `uv run pytest` trước khi commit (khoảng 5 giây, không cần model).
