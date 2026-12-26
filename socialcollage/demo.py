"""`collage demo`: tạo video hoạt hình mẫu (nhân vật vẽ bằng code, lời thoại hư cấu) rồi làm thử 1 ảnh 4 khung + 1 ảnh 6 khung.

Dùng để biết máy đã cài đúng phần hình mà không cần video thật. Không dùng Whisper.
"""
from __future__ import annotations

import argparse
import json
import subprocess

from socialcollage import collage, media
from socialcollage.project import Project

W, H, FPS, HOLD = 720, 1280, 10, 2  # mỗi cảnh HOLD giây
# (cô nói?, mắt cô, miệng cô, mắt sếp, miệng sếp, ôm nhau?)
SCENES = [("mo", "noi", "mo", "ngang"), ("cuoi", "cuoi", "mo", "tron"), ("mo", "noi", "cuoi", "cuoi"),
          ("cuoi", "noi", "mo", "ngang"), ("mo", "cuoi", "cuoi", "noi"), ("cuoi", "cuoi", "cuoi", "cuoi")]
LINES = {
    "L01": {"start_s": 0.0, "end_s": 4.0, "source": ["S001"], "text": "Ngày đầu đi làm, sếp hỏi em biết làm gì, em nói em biết pha cà phê"},
    "L02": {"start_s": 4.0, "end_s": 8.0, "source": ["S002"], "text": "Ba năm sau, em vẫn pha cà phê, nhưng là pha cho cả đội của em"},
    "L03": {"start_s": 8.0, "end_s": 12.0, "source": ["S003"], "text": "Cảm ơn sếp, vì hôm đó đã không cười em", "check": "ví dụ về ghi chú: nghe lại từ 'cười'"},
}
SETS = [
    {"id": "01", "title": "Ly cà phê ngày đầu", "panels": [
        {"t": 0.5, "line": "L01", "text": ["Ngày đầu đi làm", "sếp hỏi em", "biết làm gì"]},
        {"t": 2.5, "line": "L01", "text": ["Em nói", "em biết", "pha cà phê"], "crop": {"x": 0.32, "y": 0.5, "w": 0.62}},
        {"t": 3.0, "moment": ["Mặt sếp lúc đó"], "crop": {"x": 0.7, "y": 0.46, "w": 0.58}},
        {"t": 10.5, "line": "L03", "text": ["Cảm ơn sếp...", "đã không cười em"]}]},
    {"id": "02", "title": "Ba năm sau", "panels": [
        {"t": 0.8, "line": "L01", "text": ["Ngày đầu đi làm"], "crop": {"y": 0.53}},
        {"t": 2.2, "line": "L01", "text": ["Em nói em biết", "pha cà phê"], "crop": {"x": 0.32, "y": 0.56, "w": 0.7}},
        {"t": 4.5, "line": "L02", "text": ["Ba năm sau"], "crop": {"y": 0.53}},
        {"t": 6.5, "line": "L02", "text": ["Em vẫn", "pha cà phê"], "crop": {"x": 0.34, "y": 0.56, "w": 0.7}},
        {"t": 8.5, "line": "L02", "text": ["Nhưng là pha", "cho cả đội của em"], "crop": {"y": 0.53}},
        {"t": 11.0, "moment": ["Cả hai cùng cười"], "crop": {"y": 0.53}}]},
]


def _person(d, cx: int, cy: int, r: int, skin: str, hair: str, cloth: str, eyes: str, mouth: str, long_hair: bool) -> None:
    ink = "#2B2430"
    if long_hair:
        d.rounded_rectangle((cx - r * 1.12, cy - r * 0.7, cx + r * 1.12, cy + r * 1.5), radius=r * 0.7, fill=hair)
    d.rounded_rectangle((cx - r * 1.5, cy + r * 1.15, cx + r * 1.5, cy + r * 7), radius=r * 0.8, fill=cloth)
    d.rectangle((cx - r * 0.3, cy + r * 0.7, cx + r * 0.3, cy + r * 1.35), fill=skin)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=skin)
    d.pieslice((cx - r * 1.08, cy - r * 1.15, cx + r * 1.08, cy + r * 0.75), 180, 360, fill=hair)
    d.ellipse((cx - r * 0.72, cy - r * 0.42, cx + r * 0.72, cy + r * 0.5), fill=skin)
    for s in (-1, 1):
        ex, ey, q = cx + s * r * 0.38, cy + r * 0.08, r * 0.13
        if eyes == "mo":
            d.ellipse((ex - q, ey - q * 1.2, ex + q, ey + q * 1.2), fill=ink)
        else:
            d.arc((ex - q * 1.6, ey - q, ex + q * 1.6, ey + q * 1.8), 190, 350, fill=ink, width=max(3, r // 16))
        d.ellipse((ex - q * 1.6 + s * q, ey + q * 2, ex + q * 1.6 + s * q, ey + q * 3.6), fill="#F2A38F")
    my, m = cy + r * 0.5, r * 0.26
    if mouth == "noi":
        d.ellipse((cx - m * 0.8, my - m * 0.6, cx + m * 0.8, my + m), fill="#8C2F39")
    elif mouth == "tron":
        d.ellipse((cx - m * 0.5, my - m * 0.4, cx + m * 0.5, my + m * 0.9), fill="#8C2F39")
    elif mouth == "cuoi":
        d.arc((cx - m * 1.3, my - m * 1.4, cx + m * 1.3, my + m), 15, 165, fill=ink, width=max(4, r // 13))
    else:
        d.line((cx - m, my, cx + m, my), fill=ink, width=max(4, r // 13))


def _scene(k: int, t: float):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    top, low = ((250, 190, 140), (120, 110, 170)) if k < 2 else ((255, 214, 150), (90, 150, 180))
    for y in range(H):
        q = y / H
        d.line((0, y, W, y), fill=tuple(round(a + (b - a) * q) for a, b in zip(top, low)))
    d.rounded_rectangle((60, 150, 330, 470), radius=16, fill="#FFF1D6")  # cửa sổ
    d.line((195, 150, 195, 470), fill="#C98F6B", width=8)
    d.line((60, 310, 330, 310), fill="#C98F6B", width=8)
    e1, m1, e2, m2 = SCENES[k]
    bob = 5 if int(t * 4) % 2 else 0
    close = 34 if k == 5 else 0
    _person(d, 500 - close, 540, 118, "#EFC3A0", "#3A3A46", "#3F5C8C", e2, m2, False)
    _person(d, 225 + close, 640 + bob, 108, "#F6D0B1", "#5A3327", "#D9694F", e1, m1, True)
    d.rounded_rectangle((300, 1000, 400, 1100), radius=14, fill="#FFFFFF")  # ly cà phê
    d.arc((380, 1020, 440, 1080), 270, 90, fill="#FFFFFF", width=12)
    d.ellipse((308, 990, 392, 1016), fill="#5B3A29")
    return im


def make_video(path) -> None:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "mpeg4", "-q:v", "2", str(path)], stdin=subprocess.PIPE)
    for k in range(len(SCENES)):
        for n in range(HOLD * FPS):
            p.stdin.write(_scene(k, n / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("E503 FFmpeg không tạo được video mẫu")


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--project", default="demo", help=argparse.SUPPRESS)


def run(args: argparse.Namespace) -> int:
    import shutil
    if not shutil.which("ffmpeg"):
        raise SystemExit("E001 không thấy ffmpeg: chạy `uv run collage setup` để xem lệnh cài")
    proj = Project.open(args.project, create=True)
    video = proj.path("video-mau.mp4")
    make_video(video)
    src = {"id": "V1", "path": str(video.resolve()), "name": video.name, **media.probe(video)}
    proj.save({"language": "vi", "sources": [src], "sentences": [
        {"id": ln["source"][0], "src": "V1", "s": ln["start_s"], "e": ln["end_s"], "text": ln["text"], "p": 1.0, "flags": []}
        for ln in LINES.values()]})
    plan = {"note": "Lời thoại hư cấu, chỉ để thử máy", "lines": LINES, "sets": SETS}
    proj.path("kich-ban", "mau.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    rc = collage.run(argparse.Namespace(project=proj.name, script="mau", only=None, scale=1.0))
    print("DEMO XONG: mở 2 ảnh trong thư mục trên, thấy chữ tiếng Việt đủ dấu là phần hình đã chạy đúng.")
    return rc
