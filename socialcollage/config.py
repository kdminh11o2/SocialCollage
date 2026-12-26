"""Đường dẫn trong repo, hồ sơ máy và môi trường cho model."""
from __future__ import annotations

import json
import os
import site
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = Path(os.environ.get("COLLAGE_MODELS", ROOT / "models"))
PROJECTS = Path(os.environ.get("COLLAGE_PROJECTS", ROOT / "projects"))
ASSETS = ROOT / "assets"
DATA = Path(__file__).resolve().parent / "data"
SCHEMA = Path(__file__).resolve().parent / "schemas" / "kichban.schema.json"
MACHINE = ROOT / ".collage" / "machine.json"  # do `collage setup` ghi

PROFILES = {
    "gpu": {"model": "large-v3", "device": "cuda", "compute": "int8_float16"},  # NVIDIA >= 6 GB
    "gpu-lite": {"model": "medium", "device": "cuda", "compute": "int8_float16"},  # NVIDIA 4-6 GB
    "cpu": {"model": "medium", "device": "cpu", "compute": "int8"},  # không có NVIDIA, máy Mac
    "cpu-lite": {"model": "small", "device": "cpu", "compute": "int8"},  # RAM < 8 GB
}
MODEL_GB = {"large-v3": 3.1, "medium": 1.5, "small": 0.5, "base": 0.15, "tiny": 0.08}


def machine() -> dict:
    """Hồ sơ máy: {profile, model, device, compute}. Chưa chạy setup thì dùng CPU cho chắc."""
    try:
        return {**PROFILES["cpu"], "profile": "cpu", **json.loads(MACHINE.read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        return {"profile": "cpu", **PROFILES["cpu"]}


def setup_env() -> None:
    """Gọi trước khi nạp model: giữ model trong models/ và cho Windows thấy thư viện CUDA."""
    os.environ.setdefault("HF_HOME", str(MODELS / "hf"))
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    if sys.platform == "win32":
        for base in site.getsitepackages():
            for d in sorted(Path(base).glob("nvidia/*/bin")):
                os.add_dll_directory(str(d))
                if str(d) not in os.environ.get("PATH", ""):
                    os.environ["PATH"] = f"{d}{os.pathsep}{os.environ.get('PATH', '')}"
