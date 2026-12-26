# Lỗi hay gặp

Việc đầu tiên luôn là chạy `uv run collage setup` và đọc các dòng `CẦN`, `WARN`.

## Cài đặt

**`uv`, `git` hoặc `ffmpeg` "is not recognized" / "command not found" dù vừa cài.**
Terminal đang mở chưa biết phần mềm mới. Windows PowerShell chạy:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

Không được thì đóng hẳn ứng dụng AI rồi mở lại.

**`git clone` báo `Repository not found`.** Tài khoản GitHub trên máy chưa được mời vào repo, hoặc đang đăng nhập tài khoản khác.
Người dùng tự kiểm tra email mời và tự đăng nhập.

**Máy không có `winget`.** Cập nhật **App Installer** trong Microsoft Store, hoặc tải bản cài: Git ở https://git-scm.com,
uv ở https://docs.astral.sh/uv, FFmpeg ở https://www.gyan.dev/ffmpeg/builds (bản *full*, giải nén rồi thêm thư mục `bin` vào Path).

**`uv sync` báo không tải được.** Mạng công ty có thể chặn PyPI. Thử mạng khác.

**Tải model bị đứt giữa chừng.** Chạy lại `uv run collage setup --download`, máy tải tiếp phần còn thiếu. Model lấy từ huggingface.co.

**Windows báo thiếu DLL khi nạp Whisper hoặc OpenCV.** Cài Microsoft Visual C++ Redistributable:
`winget install --id Microsoft.VCRedist.2015+.x64 -e`.

## Máy không có card, máy yếu

**Phiên âm rất lâu.** Bình thường với CPU. Có thể đóng bớt ứng dụng, cắt video còn đoạn cần dùng, hoặc dùng model nhỏ hơn bằng
`--model small` (nghe kém hơn, phải nghe lại kỹ).

**Máy treo hoặc báo hết RAM.** `uv run collage setup --profile cpu-lite --download`.

**`setup` in "không có NVIDIA" dù máy có card.** Card AMD, Intel và Mac không được hỗ trợ cho phiên âm, tool chạy bằng CPU là
đúng. Nếu là card NVIDIA, gõ `nvidia-smi`: báo lỗi nghĩa là cần cài hoặc cập nhật driver NVIDIA.

## Máy có card NVIDIA

**`WARN GPU không chạy được ... chuyển sang CPU`.** Tool vẫn chạy tiếp, chỉ chậm hơn. Các nguyên nhân thường gặp:

- Vừa chạy `uv sync` nên thư viện card bị gỡ: chạy `uv sync --extra gpu`.
- Hết bộ nhớ card (`out of memory`): đóng game, trình duyệt, phần mềm dựng phim, hoặc dùng `setup --profile gpu-lite --download`.
- Driver quá cũ: cập nhật driver NVIDIA.

## Lời thoại

**Có câu "Hãy subscribe cho kênh...", "Cảm ơn các bạn đã theo dõi" không hề có trong video.** Máy phiên âm bịa ra khi gặp nhạc, gió,
vỗ tay. Các câu này được gắn `{BỊA?}`; dùng `relisten` để nghe lại đoạn đó.

**Sai tên riêng.** Chạy lại `ingest` với `--prompt "các tên riêng"`.

**Thiếu hẳn một đoạn.** Tiếng quá nhỏ hoặc lẫn nhạc. Dùng `relisten <dự án> --window a,b` cho đoạn đó.

## Ảnh

**Màu nhạt, xám so với xem trên iPhone.** Video quay HDR mà bản FFmpeg đang dùng không đổi màu được. `setup` sẽ in
`video HDR: KHÔNG` kèm lệnh cài bản đầy đủ.

**Chữ nhỏ.** Có một dòng quá dài kéo nhỏ cả bộ. Ngắt dòng đó ra.

**Nền sau chữ quá sáng.** Đổi `crop` để phần tối nằm dưới chữ, hoặc `"at": "top"`, hoặc chọn khung khác.

**Thư mục `projects/` phình to.** Xóa `projects/<dự án>/cache/`. Máy tự tạo lại khi cần.
