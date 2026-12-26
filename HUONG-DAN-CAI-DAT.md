# Hướng dẫn cài SocialCollage

Tài liệu này viết cho cả hai: **người dùng** đọc phần A, **trợ lý AI** làm theo phần B.

---

## A. Cho người dùng (không cần biết lập trình)

1. **Được mời vào repo.** Nếu bạn mở https://github.com/kdminh11o2/SocialCollage mà thấy trang 404, repo đang để riêng tư.
   Hãy đăng ký tài khoản miễn phí ở https://github.com, gửi tên tài khoản cho người chia sẻ, rồi bấm **Accept invitation**
   trong email mời.
2. **Có một trợ lý AI chạy được lệnh trên máy**, ví dụ Claude Code, Antigravity hoặc Cursor.
3. **Tạo một thư mục trống**, ví dụ `D:\AI`, mở trợ lý AI trong thư mục đó và dán:

   > Cài giúp tôi tool SocialCollage từ https://github.com/kdminh11o2/SocialCollage. Tải repo về, đọc file
   > HUONG-DAN-CAI-DAT.md trong đó rồi làm đúng từng bước, kiểm tra kết quả sau mỗi bước. Giải thích ngắn gọn bằng tiếng
   > Việt việc bạn đang làm.

4. AI sẽ xin phép trước khi cài phần mềm, bạn đọc rồi bấm đồng ý. Nếu hiện cửa sổ đăng nhập GitHub, chọn đăng nhập bằng
   trình duyệt. **Tự bạn đăng nhập, không đưa mật khẩu cho AI.**
5. Nếu AI bảo mở lại ứng dụng, hãy đóng hẳn rồi mở lại và nhắn "tiếp tục cài SocialCollage".
6. Cài xong, mở **thư mục SocialCollage** trong trợ lý AI và nhắn: `Làm ảnh từ video "<đường dẫn video>"`.

**Máy không có card đồ họa thì sao?** Vẫn dùng được đầy đủ. Khác biệt là phiên âm chậm hơn và nghe kém hơn một chút, nên cần
nghe lại kỹ hơn trước khi đăng. Khâu xuất ảnh không cần card.

---

## B. Cho trợ lý AI

Làm đúng thứ tự. Sau mỗi bước chạy lệnh **Kiểm tra**; chưa đạt thì chưa sang bước sau. Xin phép người dùng trước khi cài phần
mềm vào máy. Không đoán cấu hình máy: bước 4 sẽ tự đo và chọn.

> **Mặc định coi như máy KHÔNG có card đồ họa.** Đừng cài CUDA, PyTorch hay gói `gpu` trước. Chỉ cài gói `gpu` khi lệnh
> `setup` ở bước 4 yêu cầu.

### Bước 1. Git và uv

`uv` là trình quản lý Python. Nó tự tải đúng bản Python cần dùng, nên **không cần cài Python**.

| | Windows (PowerShell) | macOS | Linux |
|---|---|---|---|
| Git | `winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements` | `xcode-select --install` | `sudo apt-get install -y git` |
| uv | `winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements` | `brew install uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Máy nào đã có thì bỏ qua. macOS chưa có `brew` thì cài theo https://brew.sh.

Windows: phần mềm vừa cài chỉ hiện trong **terminal mới**. Nếu gõ lệnh báo không tìm thấy, chạy dòng này trong PowerShell đang mở:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

Vẫn không được thì nhờ người dùng đóng hẳn ứng dụng AI rồi mở lại.

**Kiểm tra:** `git --version` và `uv --version` đều in ra số phiên bản.

### Bước 2. Tải repo

```
git clone https://github.com/kdminh11o2/SocialCollage.git
cd SocialCollage
```

- Báo `Repository not found`: tài khoản GitHub chưa được mời hoặc chưa đăng nhập. Nhờ người dùng xem mục A1, không tìm cách khác.
- Trên Windows nên để ở đường dẫn ngắn, không dấu, ví dụ `D:\SocialCollage`.

**Kiểm tra:** trong thư mục có file `pyproject.toml`. Từ đây mọi lệnh đều chạy **bên trong thư mục SocialCollage**.

### Bước 3. Thư viện Python (mọi máy như nhau)

```
uv sync
```

**Kiểm tra:** `uv run collage -h` in ra danh sách lệnh `setup, demo, ingest, relisten, frames, check, make`.

### Bước 4. Đo cấu hình máy và chọn chế độ

```
uv run collage setup
```

Lệnh này xem card NVIDIA, RAM, ổ đĩa, FFmpeg rồi tự chọn một hồ sơ:

| Máy | Hồ sơ | Model phiên âm | Cần tải |
|---|---|---|---|
| Không có card NVIDIA, card AMD/Intel, mọi máy Mac | `cpu` | Whisper medium, chạy CPU | 1,5 GB |
| Như trên nhưng RAM dưới 8 GB | `cpu-lite` | Whisper small, chạy CPU | 0,5 GB |
| NVIDIA có 4 đến dưới 6 GB bộ nhớ | `gpu-lite` | Whisper medium, chạy card | 1,5 GB + 1,2 GB thư viện |
| NVIDIA từ 6 GB bộ nhớ | `gpu` | Whisper large-v3, chạy card | 3,1 GB + 1,2 GB thư viện |

Ví dụ kết quả trên máy không card, lần chạy đầu:

```
[card] không có NVIDIA, sẽ chạy bằng CPU
[hồ sơ] cpu: Whisper medium trên cpu
[ffmpeg] CHƯA CÓ
[whisper] chưa có model medium
CẦN 1. cài FFmpeg, rồi MỞ TERMINAL MỚI: winget install ...
CẦN 2. tải model Whisper medium (~1.5 GB): uv run collage setup --download
CHƯA XONG: làm lần lượt các mục CẦN ở trên rồi chạy lại `uv run collage setup`
```

Việc của bạn: **làm lần lượt các dòng `CẦN`, rồi chạy lại `uv run collage setup`**, lặp tới khi dòng cuối là `SẴN SÀNG`
(mã thoát 0). Mỗi dòng `CẦN` đã ghi sẵn lệnh đúng cho hệ điều hành đó. Các mục có thể gặp:

- **FFmpeg.** Cài xong phải mở terminal mới (hoặc chạy dòng làm mới `Path` ở bước 1).
- **Thư viện cho card NVIDIA:** `uv sync --extra gpu`. Dòng này chỉ hiện khi máy có card phù hợp. Không cần cài CUDA Toolkit.
- **Model Whisper:** `uv run collage setup --download`, tải vào thư mục `models/`. Báo trước cho người dùng dung lượng và chạy
  lệnh ở chế độ nền nếu mạng chậm.

Dòng `WARN` không chặn việc cài. Riêng cảnh báo về video HDR thì nên xử lý, vì iPhone thường quay HDR và ảnh sẽ bị nhạt màu.

**Kiểm tra:** `uv run collage setup` kết thúc bằng `SẴN SÀNG`.

### Bước 5. Chạy thử không cần video

```
uv run collage demo
```

**Kiểm tra:** lệnh in `DEMO XONG`. Mở hai ảnh trong `projects/demo/out/mau/` và **xem tận mắt**: chữ tiếng Việt đủ dấu, một ảnh
4 khung, một ảnh 6 khung, giống ảnh trong README.

### Bước 6. Thử phiên âm

Hỏi người dùng một video ngắn dưới 2 phút, có người nói:

```
uv run collage ingest "<đường dẫn video>" -p thu
```

**Kiểm tra:** `projects/thu/loi-thoai.txt` có lời thoại tiếng Việt đọc được.

Thời gian đo thật với một video dài 54 giây:

| Máy | Phiên âm |
|---|---|
| Có card (RTX 4060 8 GB), model large-v3 | 14 giây |
| Không card (CPU Intel i7-8700, 6 nhân), model medium | 31 giây |

Laptop văn phòng có thể chậm hơn nhiều lần, đó là bình thường, không phải lỗi.

### Bước 7. Báo cho người dùng

Nói ngắn gọn: máy thuộc hồ sơ nào, đã cài những gì, nằm ở đâu, và câu lệnh mẫu để bắt đầu:
`Làm ảnh từ video "<đường dẫn>"`. Trước khi làm ảnh thật, đọc [AGENTS.md](AGENTS.md).

---

## C. Đổi chế độ, cập nhật, gỡ bỏ

**Ép chế độ khác với máy tự chọn**

```
uv run collage setup --profile cpu --download
```

Dùng khi card hay hết bộ nhớ. Các giá trị: `cpu`, `cpu-lite`, `gpu`, `gpu-lite`.
Máy nhớ lựa chọn này; muốn quay về tự chọn thì dùng `--profile auto`.

**Máy không card nhưng cần nghe chính xác hơn**

Thêm `--model large-v3` vào `ingest` hoặc `relisten`. Lần đầu tải thêm 3,1 GB, chạy chậm hơn, nên máy có từ 16 GB RAM.
Cách tiết kiệm: `ingest` bằng model mặc định, rồi chỉ dùng `large-v3` để `relisten` những câu sẽ đưa lên ảnh.

**Cập nhật bản mới**

```
git pull
uv sync
uv run collage setup
```

Máy dùng card thì thay `uv sync` bằng `uv sync --extra gpu`, vì `uv sync` thường sẽ gỡ thư viện card. Dữ liệu trong
`projects/`, `models/` và logo trong `assets/brand/` không bị đụng tới.

**Gỡ bỏ:** chép ảnh cần giữ trong `projects/` ra ngoài rồi xóa thư mục SocialCollage. Model và thư viện đều nằm trong đó.

Gặp lỗi: xem [docs/XU-LY-LOI.md](docs/XU-LY-LOI.md).
