"""`collage make`: kịch bản JSON -> ảnh ghép 4 khung (2x2) hoặc 6 khung (2 cột x 3 hàng) có chữ."""
from __future__ import annotations

import argparse
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from socialcollage import script
from socialcollage.config import ASSETS
from socialcollage.picture import cached, faces, save, tile, window
from socialcollage.project import Project, slug

# Cố định cho mọi ảnh: font này, không viền, bóng đen nhẹ. Kịch bản không đổi được.
FONT = ASSETS / "fonts" / "BeVietnamPro-ExtraBold.ttf"
SHADOW = 0.6
SIZE = (1080, 1350)  # 4:5; ảnh 4 khung luôn dùng cỡ này, ảnh 6 khung đổi được bằng `size_6`
STYLE = {"case": "upper", "color": "#FFFFFF", "size": 0.086, "gap": 4, "gap_color": "#FFFFFF", "logo": None}
MIN_SIZE = 0.055  # cỡ chữ nhỏ nhất theo bề ngang khung: nhỏ hơn khó đọc trên điện thoại
BRIGHT = 0.62  # nền sau chữ sáng hơn mức này thì chữ trắng bị chìm


def _rgb(c: str) -> tuple[int, int, int]:
    return tuple(int(c[k:k + 2], 16) for k in (1, 3, 5))


def panel_lines(p: dict, case: str) -> list[str]:
    if "moment" in p:
        ls = list(p["moment"])
        ls[0] = "(" + ls[0]
        ls[-1] += ")"
    else:
        ls = list(p["text"])
        if p.get("speaker"):
            ls[0] = f"{p['speaker']}: {ls[0]}"
    ls = [unicodedata.normalize("NFC", s) for s in ls]
    return [s.upper() for s in ls] if case == "upper" else ls


def fit_size(texts: list[list[str]], pw: int, top: float) -> int:
    """Một cỡ chữ cho cả bộ: lớn nhất mà mọi dòng vẫn nằm trong 92 % bề ngang khung."""
    from PIL import ImageFont
    size = round(top * pw)
    while size > MIN_SIZE * pw:
        f = ImageFont.truetype(str(FONT), size)
        if max(f.getlength(s) for t in texts for s in t) <= 0.92 * pw:
            break
        size -= 1
    return size


def draw_text(img: np.ndarray, lines: list[str], size: int, color: str, at: str, shadow: float = SHADOW) -> tuple[np.ndarray, tuple, float]:
    """Chữ không viền trên bóng đen mềm -> (ảnh, ô chữ px, độ sáng trung bình sau chữ)."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    ph, pw = img.shape[:2]
    f = ImageFont.truetype(str(FONT), size)
    lh = round(size * 1.24)
    block = lh * len(lines)
    y0 = round(0.045 * pw) if at == "top" else ph - block - round(0.055 * pw)
    mask = Image.new("L", (pw, ph), 0)
    d = ImageDraw.Draw(mask)
    for i, s in enumerate(lines):
        d.text((pw / 2, y0 + lh * (i + 0.5)), s, font=f, anchor="mm", fill=255)
    m = np.asarray(mask, np.float32) / 255
    off = max(1, round(size * 0.05))
    near = cv2.GaussianBlur(np.roll(m, (off, off // 2), (0, 1)), (0, 0), size * 0.07)  # bóng sát mép chữ
    wide = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(1, size // 10)), (0, 0), size * 0.42)
    sh = 1 - (1 - np.clip(near * 1.25, 0, 1) * shadow) * (1 - np.clip(wide, 0, 1) * shadow * 0.75)
    out = img.astype(np.float32) * (1 - sh)[..., None]
    behind = float((out @ np.array([0.2126, 0.7152, 0.0722], np.float32))[m > 0.5].mean() / 255)
    out = out * (1 - m)[..., None] + np.array(_rgb(color), np.float32) * m[..., None]
    wmax = max(f.getlength(s) for s in lines)
    return out.clip(0, 255).astype(np.uint8), (pw / 2 - wmax / 2, y0, pw / 2 + wmax / 2, y0 + block), behind


def add_logo(canvas: np.ndarray, logo: dict) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    from PIL import Image
    H, W = canvas.shape[:2]
    im = Image.open(ASSETS / logo["file"]).convert("RGBA")
    w = round(logo.get("width", 0.18) * W)
    im = im.resize((w, max(1, round(w * im.height / im.width))), Image.Resampling.LANCZOS)
    m, corner = round(logo.get("margin", 0.03) * W), logo.get("corner", "top-left")
    x = m if "left" in corner else W - m - im.width
    y = m if "top" in corner else H - m - im.height
    base = Image.fromarray(canvas).convert("RGBA")
    base.alpha_composite(im, (max(0, x), max(0, y)))
    return np.asarray(base.convert("RGB")).copy(), (x, y, x + im.width, y + im.height)


def _hit(face: tuple, box: tuple) -> bool:
    x, y, w, h = face
    return x < box[2] and x + w > box[0] and y + 0.9 * h > box[1] and y < box[3]


def build_set(s: dict, frame, size: tuple[int, int], st: dict) -> tuple[np.ndarray, list[str]]:
    """-> (ảnh, cảnh báo). frame(panel) trả về khung hình RGB đầy đủ của khung đó."""
    import cv2
    W, H = size
    cols, rows, gap = 2, len(s["panels"]) // 2, st["gap"]
    pw, ph = (W - gap * (cols - 1)) // cols, (H - gap * (rows - 1)) // rows
    texts = [panel_lines(p, st["case"]) for p in s["panels"]]
    fs = fit_size(texts, pw, st["size"])
    canvas = np.full((H, W, 3), _rgb(st["gap_color"]), np.uint8)
    warn = [f"{s['id']}: chữ nhỏ, nên ngắt dòng ngắn lại (<= 19 ký tự)"] if fs <= MIN_SIZE * pw else []
    if len({(p.get("src", "V1"), p["t"]) for p in s["panels"]}) < len(s["panels"]):
        warn.append(f"{s['id']}: có khung hình dùng hai lần")
    people = []
    for k, (p, t) in enumerate(zip(s["panels"], texts)):
        rgb = frame(p)
        c, r = k % cols, k // cols
        x0, y0 = c * (pw + gap), r * (ph + gap)
        w_, h_ = (W - x0 if c == cols - 1 else pw), (H - y0 if r == rows - 1 else ph)  # khung cuối nhận px lẻ
        crop = p.get("crop", {})
        x, y, w, h = window(rgb.shape[1], rgb.shape[0], w_ / h_, crop, [] if {"x", "y"} <= crop.keys() else faces(rgb))
        cut = cv2.resize(rgb[y:y + h, x:x + w], (w_, h_), interpolation=cv2.INTER_AREA if w > w_ else cv2.INTER_CUBIC)
        out, box, behind = draw_text(cut, t, fs, st["color"], p.get("at", "bottom"))
        tag = f"{s['id']}#{k + 1}"
        seen = [(a * w_, b * h_, c_ * w_, d * h_) for a, b, c_, d in faces(cut, 0.8) if c_ > 0.08]  # 0.8: bỏ bàn tay nhận nhầm
        if any(_hit(f, box) for f in seen):
            warn.append(f"{tag}: chữ che mặt")
        if behind > BRIGHT:
            warn.append(f"{tag}: nền sau chữ quá sáng ({behind:.2f})")
        if w < 0.6 * w_:
            warn.append(f"{tag}: cắt quá sát, phóng {w_ / w:.1f} lần sẽ mờ")
        people += [(a + x0, b + y0, c_, d) for a, b, c_, d in seen]
        canvas[y0:y0 + h_, x0:x0 + w_] = out
    if st.get("logo"):
        canvas, box = add_logo(canvas, st["logo"])
        if any(_hit(f, box) for f in people):
            warn.append(f"{s['id']}: logo che mặt")
    return canvas, warn


def canvas_size(plan: dict, s: dict) -> tuple[int, int]:
    return tuple(plan.get("size_6", SIZE)) if len(s["panels"]) == 6 else SIZE


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("project")
    p.add_argument("script", help="tên file trong projects/<dự án>/kich-ban/")
    p.add_argument("--only", help="chỉ làm các bộ này, ví dụ 01,05")
    p.add_argument("--scale", type=float, default=1.0, help="2 = ảnh lớn gấp đôi")


def run(args: argparse.Namespace) -> int:
    proj = Project.open(args.project)
    plan, stem = script.load(proj, args.script)
    st = {**STYLE, **plan.get("style", {})}
    st["gap"] = round(st["gap"] * args.scale)
    sets = [s for s in plan["sets"] if not args.only or s["id"] in args.only.split(",")]
    if not sets:
        raise SystemExit(f"E204 không có bộ {args.only}")
    need = sorted({(p.get("src", "V1"), p["t"]) for s in sets for p in s["panels"]})
    srcs = {i: proj.source(i) for i in {i for i, _ in need}}
    with ThreadPoolExecutor(4) as ex:  # mỗi khung hình chỉ giải mã một lần
        got = dict(zip(need, ex.map(lambda k: cached(proj, srcs[k[0]], k[1]), need)))
    out_dir, done, warns = proj.root / "out" / stem, [], []
    for s in sets:
        size = tuple(round(v * args.scale) for v in canvas_size(plan, s))
        pic, w = build_set(s, lambda p: got[(p.get("src", "V1"), p["t"])], size, st)
        save(out_dir / f"{s['id']}_{len(s['panels'])}khung_{slug(s['title'])}.jpg", pic)
        done.append((s["id"], pic))
        warns += w
    save(out_dir / "_xem-nhanh.jpg", tile(done, min(4, len(done)), 480), 88)
    proj.path("kich-ban", f"{stem}.md").write_text(script.export(plan, stem), encoding="utf-8")
    print(f"OK {len(done)} ảnh ({', '.join(sorted({f'{p.shape[1]}x{p.shape[0]}' for _, p in done}))}) → {out_dir}")
    for w in warns[:15]:
        print(f"WARN {w}")
    return 0
