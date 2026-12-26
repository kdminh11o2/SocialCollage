"""`collage setup`: kiểm tra máy, chọn hồ sơ, nói rõ còn thiếu gì và lệnh cài cho đúng hệ điều hành.

Dòng cuối luôn là `SẴN SÀNG` (mã thoát 0) hoặc `CHƯA XONG` (mã thoát 1) để AI biết khi nào dừng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import time

from socialcollage import media
from socialcollage.config import ASSETS, MACHINE, MODEL_GB, PROFILES, ROOT, setup_env

FFMPEG = {
    "Windows": "winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements",
    "Darwin": "brew install ffmpeg-full && echo 'export PATH=\"$(brew --prefix ffmpeg-full)/bin:$PATH\"' >> ~/.zprofile",
    "Linux": "sudo apt-get update && sudo apt-get install -y ffmpeg",
}


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--profile", choices=["auto", *sorted(PROFILES)], help="ép hồ sơ máy (được nhớ); auto = tự chọn lại")
    p.add_argument("--download", action="store_true", help="tải sẵn model Whisper và chạy thử")
    p.add_argument("--model", help="dùng model Whisper khác: small, medium, large-v3")


def nvidia() -> list[dict]:
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return []
    rows = [[x.strip() for x in ln.split(",")] for ln in r.stdout.splitlines()] if r.returncode == 0 else []
    return [{"name": a, "vram_mb": int(float(b)), "driver": c} for a, b, c in (x for x in rows if len(x) == 3)]


def choose(gpus: list[dict], ram_gb: float, system: str) -> str:
    vram = max((g["vram_mb"] for g in gpus), default=0) if system != "Darwin" else 0
    if vram >= 6000:
        return "gpu"
    if vram >= 4000:
        return "gpu-lite"
    return "cpu" if ram_gb >= 7.5 else "cpu-lite"


def decide(profile: str | None, model: str | None, saved: dict, auto: str) -> dict:
    """Hồ sơ sẽ ghi: lựa chọn ép tay được nhớ qua các lần chạy, `auto` thì bỏ và chọn lại theo máy."""
    keep = saved if saved.get("forced") and profile is None and saved.get("profile") in PROFILES else {}
    name = keep.get("profile") or (profile if profile and profile != "auto" else auto)
    out = {"profile": name, **PROFILES[name], "model": model or keep.get("model") or PROFILES[name]["model"]}
    return {**out, "forced": bool(keep or model or (profile and profile != "auto"))}


def has_model(name: str) -> bool:
    setup_env()
    from faster_whisper.utils import download_model
    try:
        download_model(name, local_files_only=True)
        return True
    except Exception:  # noqa: BLE001 - chưa tải
        return False


def run(args: argparse.Namespace) -> int:
    import psutil
    system = platform.system()
    ram = psutil.virtual_memory().total / 2**30
    free = shutil.disk_usage(ROOT).free / 2**30
    gpus = nvidia()
    try:
        saved = json.loads(MACHINE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    prof = decide(args.profile, args.model, saved, choose(gpus, ram, system))
    MACHINE.parent.mkdir(parents=True, exist_ok=True)
    MACHINE.write_text(json.dumps(prof, indent=1), encoding="utf-8")
    todo, warn = [], []

    print(f"[máy] {system} {platform.release()} {platform.machine()}, Python {platform.python_version()}, RAM {ram:.0f} GB, ổ đĩa trống {free:.0f} GB")
    print("[card] " + ("; ".join(f"{g['name']} {g['vram_mb'] / 1024:.0f} GB (driver {g['driver']})" for g in gpus) or "không có NVIDIA, sẽ chạy bằng CPU"))
    print(f"[hồ sơ] {prof['profile']}: Whisper {prof['model']} trên {prof['device']}"
          + (" (đã chọn tay; muốn máy tự chọn lại: --profile auto)" if prof["forced"] else ""))

    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        ver = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, errors="replace").stdout.split("\n")[0][:60]
        hdr = media.hdr_filter()
        print(f"[ffmpeg] {ver}; video HDR: {({'gpu': 'được, bằng GPU', 'cpu': 'được, bằng CPU'}).get(hdr, 'KHÔNG')}")
        if not hdr:
            warn.append(f"FFmpeg này không đổi được màu video HDR (iPhone), ảnh sẽ nhạt. Cài bản đầy đủ: {FFMPEG.get(system, FFMPEG['Linux'])}")
    else:
        print("[ffmpeg] CHƯA CÓ")
        todo.append(f"cài FFmpeg, rồi MỞ TERMINAL MỚI: {FFMPEG.get(system, FFMPEG['Linux'])}")

    from socialcollage.picture import _detector
    _detector()
    font = ASSETS / "fonts" / "BeVietnamPro-ExtraBold.ttf"
    print(f"[font, bộ dò khuôn mặt] {'có' if font.exists() else 'THIẾU font'}")
    if not font.exists():
        todo.append("thiếu font trong assets/fonts: chạy `git checkout assets/fonts`")

    if prof["device"] == "cuda" and not importlib.util.find_spec("nvidia"):
        todo.append("cài thư viện cho card NVIDIA (~1,2 GB): uv sync --extra gpu")
    if free < 6:
        warn.append("ổ đĩa trống dưới 6 GB, có thể không đủ chỗ cho model")

    if args.download and not todo:
        import numpy as np

        from socialcollage.asr import load_model
        t0 = time.perf_counter()
        model = load_model(prof["model"])
        t1 = time.perf_counter()
        list(model.transcribe(np.zeros(16000 * 3, np.float32), language="vi", vad_filter=False)[0])
        print(f"[whisper] chạy được trên {model.model.device}: nạp {t1 - t0:.0f} s, nghe thử {time.perf_counter() - t1:.0f} s")
    elif has_model(prof["model"]):
        print(f"[whisper] đã có model {prof['model']}")
    else:
        print(f"[whisper] chưa có model {prof['model']}")
        todo.append(f"tải model Whisper {prof['model']} (~{MODEL_GB.get(prof['model'], '?')} GB): uv run collage setup --download")

    for w in warn:
        print(f"WARN {w}")
    for k, t in enumerate(todo, 1):
        print(f"CẦN {k}. {t}")
    print("CHƯA XONG: làm lần lượt các mục CẦN ở trên rồi chạy lại `uv run collage setup`" if todo else "SẴN SÀNG. Thử tiếp: uv run collage demo")
    return 1 if todo else 0
