"""`collage ingest`: phiên âm video thành câu có mã S### (Whisper, chạy trên máy)."""
from __future__ import annotations

import argparse
import re
import time
import unicodedata
from pathlib import Path

import numpy as np

from socialcollage import media
from socialcollage.config import MODEL_GB, PROFILES, machine, setup_env
from socialcollage.project import Project

PROMPT_VI = "Xin chào các bạn, hôm nay mình sẽ chia sẻ một vài điều."  # gợi cho Whisper viết dấu câu
# Câu Whisper hay bịa khi gặp nhạc, gió, tiếng vỗ tay
FAKE = re.compile(r"subscribe|đăng ký kênh|ghiền mì gõ|la ?la ?school|theo dõi và hẹn gặp|hẹn gặp lại các bạn|"
                  r"video hấp dẫn|video tiếp theo|kênh youtube|ủng hộ kênh|cảm ơn (các bạn|quý vị|mọi người) đã (theo dõi|xem)", re.I)
STRONG_GAP, WEAK_GAP, MIN_S, MAX_S = 1.0, 0.35, 5.0, 12.0


def is_fake(text: str) -> bool:
    return bool(FAKE.search(unicodedata.normalize("NFC", text)))


def load_model(name: str | None = None, log=print):
    """Nạp Whisper theo hồ sơ máy; lần đầu tự tải. GPU lỗi (thiếu thư viện, hết VRAM) thì chuyển sang CPU."""
    setup_env()
    from faster_whisper import WhisperModel
    m = machine()

    def load(model: str, device: str, compute: str):
        try:
            w = WhisperModel(model, device=device, compute_type=compute, local_files_only=True)
        except Exception as e:  # noqa: BLE001 - chưa có model trên máy: tải; lỗi khác sẽ lặp lại ở lần nạp dưới
            if device == "cuda" and "CUDA" in str(e):
                raise
            log(f"Tải model Whisper {model} (~{MODEL_GB.get(model, '?')} GB, chỉ lần đầu)...")
            w = WhisperModel(model, device=device, compute_type=compute)
        if device == "cuda":  # thư viện CUDA chỉ được gọi khi mã hóa: thử ngay để biết lỗi sớm
            w.encode(np.zeros((w.model.n_mels, 3000), np.float32))
        return w

    try:
        return load(name or m["model"], m["device"], m["compute"])
    except (RuntimeError, ValueError, OSError) as e:
        if m["device"] != "cuda":
            raise SystemExit(f"E020 không nạp được Whisper: {str(e)[:200]}") from None
        log(f"WARN GPU không chạy được ({str(e)[:110]}); chuyển sang CPU, sẽ chậm hơn")
        cpu = PROFILES["cpu"]
        return load(name or cpu["model"], cpu["device"], cpu["compute"])


def sentences(words: list[dict], sid: str = "V1", first: int = 1) -> list[dict]:
    """Từ (w, s, e, p, new) -> câu: ngắt ở dấu câu và khoảng nghỉ dài; câu dài thì ngắt ở chỗ nghỉ ngắn."""
    out, cur = [], []

    def close() -> None:
        if cur:
            text = " ".join(w["w"] for w in cur)
            p = float(np.mean([w["p"] for w in cur]))
            flags = (["BỊA?"] if is_fake(text) or any(w.get("fake") for w in cur) else []) + (["nghe chưa rõ"] if p < 0.6 else [])
            out.append({"id": f"S{first + len(out):03d}", "src": sid, "s": round(cur[0]["s"], 2), "e": round(cur[-1]["e"], 2),
                        "text": text[0].upper() + text[1:], "p": round(p, 2), "flags": flags})
            cur.clear()

    for k, w in enumerate(words):
        cur.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        gap = nxt["s"] - w["e"] if nxt else 99
        long = w["e"] - cur[0]["s"]
        weak = gap >= WEAK_GAP or w["w"].endswith(",") or bool(nxt and nxt.get("new"))
        if w["w"].endswith((".", "?", "!", "…")) or gap >= STRONG_GAP or (weak and long >= MIN_S) or long >= MAX_S:
            close()
    close()
    return out


def listing(name: str, meta: dict) -> str:
    """Bản lời thoại cho AI đọc: loi-thoai.txt."""
    out = [f"# {name}: mốc thời gian tính bằng giây. {{BỊA?}} = Whisper có thể bịa, {{nghe chưa rõ}} = phải nghe lại (collage relisten)"]
    for src in meta["sources"]:
        ss = [s for s in meta["sentences"] if s["src"] == src["id"]]
        out.append(f"## {src['id']} {src['name']} ({src['duration']:.0f} s, {src['w']}x{src['h']}, {len(ss)} câu)")
        out += [f"{s['id']} [{s['s']:.1f}-{s['e']:.1f}] {s['text']}" + (f" {{{', '.join(s['flags'])}}}" if s["flags"] else "") for s in ss]
    return "\n".join(out) + "\n"


def transcribe(model, audio: np.ndarray, language: str, prompt: str | None) -> list[dict]:
    lead = PROMPT_VI if language == "vi" else ""
    segs, _ = model.transcribe(audio, language=language, beam_size=5, word_timestamps=True, vad_filter=True,
                               vad_parameters={"min_silence_duration_ms": 500, "speech_pad_ms": 200},
                               condition_on_previous_text=False, initial_prompt=f"{prompt or ''} {lead}".strip() or None)
    words = []
    for seg in segs:
        fake = is_fake(seg.text)
        for k, w in enumerate(w for w in seg.words or [] if w.word.strip()):
            words.append({"w": unicodedata.normalize("NFC", w.word.strip()), "s": round(w.start, 3), "e": round(w.end, 3),
                          "p": round(w.probability, 3), "new": k == 0, "fake": fake})
    return words


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("videos", nargs="+", type=Path, help="file video")
    p.add_argument("-p", "--project", help="tên dự án (mặc định: theo tên video)")
    p.add_argument("--prompt", help="câu gợi ý: tên người, địa danh, từ chuyên môn có trong video")
    p.add_argument("--lang", default="vi", help="ngôn ngữ nói (mặc định vi)")
    p.add_argument("--model", help="ép dùng model khác: small, medium, large-v3")


def run(args: argparse.Namespace) -> int:
    for v in args.videos:
        if not v.is_file():
            raise SystemExit(f"E014 không thấy file {v}")
    proj = Project.open(args.project or args.videos[0].stem, create=True)
    meta = proj.meta()
    meta["language"] = args.lang
    model, t0 = None, time.perf_counter()
    for v in args.videos:
        path = str(v.resolve())
        src = next((s for s in meta["sources"] if s["path"] == path), None)
        if not src:
            src = {"id": f"V{len(meta['sources']) + 1}", "path": path, "name": v.name}
            meta["sources"].append(src)
        src.update(media.probe(v))
        keep = [s for s in meta["sentences"] if s["src"] != src["id"]]
        if src["has_audio"]:
            model = model or load_model(args.model)
            words = transcribe(model, media.read_audio(v), args.lang, args.prompt)
            first = max((int(s["id"][1:]) for s in keep), default=0) + 1
            keep += sentences(words, src["id"], first)
        meta["sentences"] = keep
        proj.save(meta)
    proj.path("loi-thoai.txt").write_text(listing(proj.name, meta), encoding="utf-8")
    bad = [s["id"] for s in meta["sentences"] if s["flags"]]
    print(f"OK {len(meta['sentences'])} câu trong {time.perf_counter() - t0:.0f} s → {proj.root / 'loi-thoai.txt'}")
    if bad:
        print(f"CẦN NGHE LẠI {len(bad)} câu: {', '.join(bad[:12])} → collage relisten {proj.name}")
    return 0
