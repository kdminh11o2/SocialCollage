"""Gọi FFmpeg/ffprobe: thông tin video, âm thanh, khung hình (kể cả video HDR của iPhone)."""
from __future__ import annotations

import functools
import json
import subprocess
from pathlib import Path

import numpy as np

HDR_TRC = {"arib-std-b67", "smpte2084"}  # HLG (iPhone HDR / Dolby Vision) và PQ
# Đưa HDR về SDR BT.709, nếu không khung hình sẽ xám và nhạt. libplacebo chạy bằng GPU (Vulkan), zscale chạy CPU.
TONEMAP_GPU = "libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=pc:tonemapping=bt.2390:format=rgb24"
TONEMAP_CPU = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,"
               "zscale=t=bt709:m=bt709:r=pc,format=rgb24")


def _run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, **kw)
    except FileNotFoundError:
        raise SystemExit(f"E001 không thấy {cmd[0]}: cài FFmpeg rồi mở terminal mới (xem HUONG-DAN-CAI-DAT.md)") from None


def probe(path: Path) -> dict:
    """{duration, w, h, has_audio, transfer}: w/h đã tính góc xoay của điện thoại."""
    r = _run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    if r.returncode != 0:
        raise SystemExit(f"E002 không đọc được video {Path(path).name}")
    d = json.loads(r.stdout.decode("utf-8", "replace"))
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        raise SystemExit(f"E002 {Path(path).name} không có hình")
    rot = int(float(v.get("tags", {}).get("rotate", 0)))
    for sd in v.get("side_data_list", []):
        rot = int(float(sd.get("rotation", rot)))
    w, h = v["width"], v["height"]
    if abs(rot) % 180 == 90:
        w, h = h, w
    return {"duration": round(float(d["format"].get("duration", 0)), 3), "w": w, "h": h,
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"]), "transfer": v.get("color_transfer", "")}


@functools.lru_cache(maxsize=1)
def hdr_filter() -> str:
    """"gpu" | "cpu" | "" (FFmpeg này không đổi được HDR sang SDR)."""
    r = _run(["ffmpeg", "-v", "error", "-init_hw_device", "vulkan", "-f", "lavfi", "-i", "color=c=gray:s=64x64",
              "-frames:v", "1", "-vf", TONEMAP_GPU, "-f", "null", "-"])
    if r.returncode == 0:
        return "gpu"
    return "cpu" if b" zscale " in _run(["ffmpeg", "-hide_banner", "-filters"]).stdout else ""


@functools.lru_cache(maxsize=64)
def _transfer(path: str) -> str:
    return probe(Path(path))["transfer"]


def grab(path: str, t: float, width: int | None = None) -> np.ndarray:
    """Một khung hình RGB tại giây t (thu về bề ngang `width` nếu có)."""
    import cv2
    pre, tone = [], ""
    if _transfer(str(path)) in HDR_TRC:
        how = hdr_filter()
        pre = ["-init_hw_device", "vulkan"] if how == "gpu" else []
        tone = {"gpu": TONEMAP_GPU + ",", "cpu": TONEMAP_CPU + ",", "": ""}[how]
    vf = f"scale={width}:-2,{tone}format=rgb24" if width else f"{tone}format=rgb24"  # thu nhỏ trước cho nhanh
    r = _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *pre, "-ss", f"{t:.3f}", "-i", str(path),
              "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"])
    img = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR) if r.stdout else None
    if img is None:
        raise SystemExit(f"E501 không lấy được khung hình tại {t} s")
    return img[..., ::-1].copy()


def read_audio(path: Path, sr: int = 16000) -> np.ndarray:
    """Âm thanh mono float32, kéo to vừa đủ để máy nghe rõ hơn (không lọc ồn: lọc hay làm mất chữ)."""
    r = _run(["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr),
              "-f", "f32le", "-"])
    if r.returncode != 0 or not r.stdout:
        raise SystemExit(f"E003 không đọc được tiếng của {Path(path).name}")
    return level(np.frombuffer(r.stdout, np.float32))


def level(a: np.ndarray) -> np.ndarray:
    peak = float(np.percentile(np.abs(a), 99.5)) if len(a) else 0.0
    return np.clip(a * (0.6 / peak), -1, 1).astype(np.float32) if peak > 1e-4 else a.astype(np.float32)
