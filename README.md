# SocialCollage

Bóc một video có người nói thành nhiều bộ **ảnh ghép 4 hoặc 6 khung, có lời thoại trên ảnh**, sẵn để đăng Facebook,
Instagram, Threads.

| 4 khung (2x2, tỉ lệ 4:5) | 6 khung (2 cột x 3 hàng) |
|---|---|
| ![Ảnh mẫu 4 khung](docs/anh/mau-4-khung.jpg) | ![Ảnh mẫu 6 khung](docs/anh/mau-6-khung.jpg) |

*Ảnh mẫu do lệnh `demo` tự vẽ, lời thoại hư cấu.*

## Tool này làm gì

Bạn đưa video cho trợ lý AI (Claude Code, Antigravity, Cursor...). AI là người nghĩ kịch bản, còn SocialCollage làm phần
máy móc:

1. Phiên âm video thành từng câu có mã và mốc giây.
2. Nghe lại những đoạn khó nghe bằng nhiều cách để AI so sánh.
3. Trải khung hình ra bảng để AI chọn khoảnh khắc đẹp, tránh người nhắm mắt.
4. Soát kịch bản: chữ trên ảnh phải đúng lời đã nói, không được bịa hay đảo ý.
5. Xuất ảnh hoàn chỉnh, và cảnh báo khi chữ che mặt, nền quá sáng hoặc ảnh bị mờ.

Mọi thứ chạy trên máy của bạn. Video không bị gửi đi đâu, không cần API key. Trợ lý AI chỉ đọc lời thoại và bảng khung hình.

## Mặc định cố định

- **Chữ:** Be Vietnam Pro ExtraBold, màu trắng, không viền, đổ bóng đen nhẹ.
- **Khung:** AI tự chọn 4 hay 6 khung theo nội dung. Ảnh 4 khung luôn là 1080x1350 (4:5).
- **Số lượng:** AI bóc ra nhiều phương án nhất có thể để bạn chọn.

Logo là tùy chọn, xem [assets/brand/README.md](assets/brand/README.md).

## Cài đặt

**Máy không có card đồ họa vẫn dùng được.** Tool tự kiểm tra cấu hình rồi chọn chế độ phù hợp.

Cách nhanh nhất: mở trợ lý AI trong một thư mục trống và dán đoạn này:

> Cài giúp tôi tool SocialCollage từ https://github.com/kdminh11o2/SocialCollage. Tải repo về, đọc file
> HUONG-DAN-CAI-DAT.md trong đó rồi làm đúng từng bước, kiểm tra kết quả sau mỗi bước. Giải thích ngắn gọn bằng tiếng
> Việt việc bạn đang làm.

Hướng dẫn chi tiết từng bước: [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md).

## Dùng hằng ngày

Mở trợ lý AI **trong thư mục SocialCollage** rồi nhắn bằng lời thường:

> Làm ảnh từ video "D:\video\phong-van.mp4". Bóc nhiều phương án nhất có thể.

AI sẽ trả về thư mục ảnh, kịch bản dạng chữ, và danh sách những chỗ nó nghe chưa chắc để bạn nghe lại trước khi đăng.
Muốn sửa thì cứ nói: "bộ 03 đổi khung 2 sang lúc cô ấy cười", "thêm logo góc trên bên phải".

## Yêu cầu máy

| | Tối thiểu | Nên có |
|---|---|---|
| Hệ điều hành | Windows 10/11, macOS 14 trở lên, Linux | |
| RAM | 8 GB (ít hơn vẫn chạy bằng model nhỏ, nghe kém hơn) | 16 GB |
| Ổ đĩa trống | 6 GB | 15 GB |
| Card đồ họa | Không cần | NVIDIA từ 6 GB, để phiên âm nhanh và nghe tốt hơn |

Đã chạy thử trên Windows 10, ở cả chế độ có card và không card. Bản cho macOS và Linux có gói cài sẵn nhưng **chưa được chạy thử**.

## Tài liệu

| File | Nội dung |
|---|---|
| [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md) | Cài đặt từng bước, cho cả người và AI |
| [AGENTS.md](AGENTS.md) | Luật và quy trình cho trợ lý AI (Claude Code và Gemini tự trỏ tới file này) |
| [docs/QUY-TRINH.md](docs/QUY-TRINH.md) | Từ video tới ảnh: nghe lại, nghĩ ý, chọn khung hình |
| [docs/DINH-DANG-KICH-BAN.md](docs/DINH-DANG-KICH-BAN.md) | Cách viết file kịch bản JSON |
| [docs/LENH.md](docs/LENH.md) | Các lệnh và ý nghĩa mã lỗi |
| [docs/XU-LY-LOI.md](docs/XU-LY-LOI.md) | Lỗi hay gặp và cách sửa |
| [LICENSES.md](LICENSES.md) | Giấy phép của font, model và thư viện |

## Trước khi đăng ảnh

- Nghe lại những câu AI đánh dấu "cần nghe lại". Máy phiên âm có thể nghe nhầm, nhất là khi có gió, nhạc hoặc giọng địa phương.
- Hỏi ý người có mặt trong ảnh, nhất là khi có trẻ em hoặc chuyện riêng tư.
