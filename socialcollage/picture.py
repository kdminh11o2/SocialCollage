"""Khung hình: lấy (có nhớ đệm), tìm khuôn mặt, tính vùng cắt, ghép bảng xem nhanh."""
from __future__ import annotations

import functools
from pathlib import Path

import numpy as np

from socialcollage.config import DATA
from socialcollage.media import grab
from socialcollage.project import Project

Face = tuple[float, float, float, float]


def cached(proj: Project, src: dict, t: float) -> np.ndarray:
    """grab() nhớ trong cache/ (theo dung lượng + ngày sửa của video): đổi chữ hay vùng cắt không phải giải mã lại."""
    st = Path(src["path"]).stat()
    f = proj.path("cache", f"{src['id']}_{st.st_size:x}_{int(st.st_mtime):x}_{round(t * 1000):07d}.npy")
    if f.exists():
        return np.load(f)
    rgb = grab(src["path"], t)
    np.save(f, rgb)
    return rgb


@functools.lru_cache(maxsize=1)
def _detector():
    import cv2
    try:
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except AttributeError:
        pass
    # nạp từ bộ nhớ: OpenCV trên Windows không mở được đường dẫn có dấu tiếng Việt
    onnx = np.frombuffer((DATA / "face_detection_yunet_2023mar.onnx").read_bytes(), np.uint8)
    return cv2.FaceDetectorYN.create("onnx", onnx, np.empty(0, np.uint8), (540, 540), 0.6, 0.3, 50)


def faces(rgb: np.ndarray, score: float = 0.6) -> list[Face]:
    """Khuôn mặt (x, y, w, h) theo tỉ lệ của ảnh, từ trái sang phải."""
    import cv2
    h, w = rgb.shape[:2]
    dw, dh = 540, max(2, round(540 * h / w))
    det = _detector()
    det.setInputSize((dw, dh))
    _, found = det.detect(cv2.resize(rgb[..., ::-1], (dw, dh), interpolation=cv2.INTER_AREA))
    return sorted((float(f[0]) / dw, float(f[1]) / dh, float(f[2]) / dw, float(f[3]) / dh)
                  for f in (found if found is not None else []) if f[14] >= score)


def window(W: int, H: int, aspect: float, crop: dict, fs: list[Face]) -> tuple[int, int, int, int]:
    """Vùng cắt (x, y, w, h) px đúng tỉ lệ khung, luôn nằm trong hình. Không có x/y thì bám theo khuôn mặt."""
    w = min(crop.get("w", 1.0) * W, W, H * aspect)
    h = w / aspect
    fx = np.mean([f[0] + f[2] / 2 for f in fs]) if fs else 0.5
    fy = np.mean([f[1] + f[3] / 2 for f in fs]) if fs else 0.45
    cx = crop.get("x", fx) * W
    cy = crop["y"] * H if "y" in crop else fy * H + 0.12 * h  # mặt hơi cao hơn giữa khung, chừa chỗ cho chữ
    return round(min(max(cx - w / 2, 0), W - w)), round(min(max(cy - h / 2, 0), H - h)), round(w), round(h)


def tile(pics: list[tuple[str, np.ndarray]], cols: int, w: int) -> np.ndarray:
    import cv2
    out = []
    for label, im in pics:
        im = cv2.resize(im, (w, round(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
        for col, th in (((0, 0, 0), 4), ((255, 255, 0), 2)):
            cv2.putText(im, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, th)
        out.append(im)
    h = max(i.shape[0] for i in out)
    out = [np.pad(i, ((0, h - i.shape[0]), (0, 0), (0, 0))) for i in out]
    out += [np.zeros_like(out[0])] * (-len(out) % cols)
    return np.vstack([np.hstack(out[k:k + cols]) for k in range(0, len(out), cols)])


def save(path: Path, rgb: np.ndarray, quality: int = 95) -> Path:
    from PIL import Image
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).save(path, quality=quality, subsampling=0)
    return path
