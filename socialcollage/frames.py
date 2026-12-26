"""`collage frames`: bảng khung hình có mốc giây để AI chọn. `--eyes` phóng to khuôn mặt để thấy ai đang nhắm mắt."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from socialcollage.media import grab
from socialcollage.picture import faces, save, tile
from socialcollage.project import Project

MAX = 40  # khung mỗi bảng


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("project")
    p.add_argument("--range", metavar="a,b", help="từ giây a đến giây b (mặc định: cả video, khung thưa)")
    p.add_argument("--step", type=float, help="cách nhau mấy giây (mặc định tự tính, dày nhất 0.17)")
    p.add_argument("--eyes", action="store_true", help="phóng to vùng khuôn mặt để chọn khung mở mắt")
    p.add_argument("--src", default="V1")


def times(a: float, b: float, step: float | None) -> list[float]:
    step = step or max(0.17, (b - a) / 30)
    return [round(float(t), 2) for t in np.arange(a, b, step)][:MAX]


def face_strip(rgb: np.ndarray, fs: list) -> np.ndarray:
    """Dải ngang chứa mọi khuôn mặt, nới thêm nửa mặt mỗi phía."""
    h, w = rgb.shape[:2]
    if not fs:
        return rgb[int(0.2 * h):int(0.6 * h)]
    m = max(f[2] for f in fs)
    x0, x1 = min(f[0] for f in fs) - m / 2, max(f[0] + f[2] for f in fs) + m / 2
    y0, y1 = min(f[1] for f in fs) - m * w / h / 2, max(f[1] + f[3] for f in fs) + m * w / h / 3
    return rgb[int(max(0, y0) * h):int(min(1, y1) * h), int(max(0, x0) * w):int(min(1, x1) * w)]


def run(args: argparse.Namespace) -> int:
    proj = Project.open(args.project)
    src = proj.source(args.src)
    a, b = (float(x) for x in args.range.split(",")) if args.range else (0.0, src["duration"])
    b = min(b, src["duration"] - 0.05)
    if a >= b:
        raise SystemExit(f"E301 khoảng {a}-{b} s nằm ngoài video ({src['duration']:.1f} s)")
    ts = times(a, b, args.step)
    with ThreadPoolExecutor(4) as ex:
        pics = list(ex.map(lambda t: grab(src["path"], t, 720), ts))
    found = [faces(p, 0.7) for p in pics]
    if args.eyes:
        pics = [face_strip(p, f) for p, f in zip(pics, found)]
    land = src["w"] > src["h"] or args.eyes
    sheet = tile([(f"{t:.2f}", p) for t, p in zip(ts, pics)], 5 if land else 6, 320 if land else 256)
    dst = save(proj.path("khung-hinh", f"{src['id']}_{a:g}-{b:g}{'_mat' if args.eyes else ''}.jpg"), sheet, 88)
    print(f"OK {len(ts)} khung → {dst}")
    print("giây: tâm khuôn mặt x,y (bề ngang mặt), tính theo tỉ lệ khung hình, dùng để đặt `crop`")
    for t, fs in zip(ts, found):
        print(f"{t:6.2f}: " + ("  ".join(f"{f[0] + f[2] / 2:.2f},{f[1] + f[3] / 2:.2f} ({f[2]:.2f})" for f in fs[:6]) or "-"))
    return 0
