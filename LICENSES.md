# Giấy phép

Mã nguồn SocialCollage: chủ repo chưa công bố giấy phép. Muốn sửa rồi phát hành lại hoặc đưa vào sản phẩm khác thì hỏi chủ repo.

## Có sẵn trong repo

| Thành phần | Giấy phép | Ghi chú |
|---|---|---|
| Be Vietnam Pro ExtraBold (`assets/fonts/`) | SIL OFL 1.1 | `assets/fonts/OFL-BeVietnamPro.txt` |
| YuNet, bộ dò khuôn mặt (`socialcollage/data/`) | MIT | `socialcollage/data/LICENSE-YuNet.txt`, từ OpenCV Zoo |
| Ảnh mẫu (`docs/anh/`) | tự vẽ bằng code | không có người thật |

## Tải khi cài

| Thành phần | Giấy phép |
|---|---|
| faster-whisper, CTranslate2, onnxruntime, jsonschema, pytest | MIT |
| Model Whisper small / medium / large-v3 (bản chuyển đổi của Systran) | MIT |
| Silero VAD (đi kèm faster-whisper) | MIT |
| OpenCV (opencv-python-headless), tokenizers, huggingface-hub | Apache 2.0 |
| NumPy, psutil, PyAV | BSD 3-Clause |
| Pillow | MIT-CMU |
| NVIDIA cuBLAS, cuDNN (**chỉ khi cài gói `gpu`**) | Giấy phép độc quyền của NVIDIA (CUDA EULA), miễn phí, không đóng gói lại trong repo này |

## Phần mềm ngoài

| Thành phần | Giấy phép |
|---|---|
| FFmpeg | LGPL/GPL tùy bản. Người dùng tự cài, tool chỉ gọi lệnh |
| uv | MIT / Apache 2.0 |
