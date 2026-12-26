"""`collage relisten`: nghe lại đoạn khó (gió, nhạc, giọng địa phương) bằng nhiều cách rồi so sánh.

Với mỗi cửa sổ 4-7 giây, Whisper đưa ra vài cách nghe trên âm thanh gốc. Từ nào các cách nghe không thống nhất thì
nằm trong [ngoặc vuông]. `--try "câu A" --try "câu B"` chấm điểm từng câu trên chính âm thanh đó (gần 0 = khớp hơn).
"""
from __future__ import annotations

import argparse
import difflib
import re

import numpy as np

from socialcollage import media
from socialcollage.asr import is_fake, load_model
from socialcollage.config import machine
from socialcollage.project import Project

SPAN = 6.5  # giây mỗi cửa sổ: dài hơn thì Whisper dễ bịa
SR = 16000


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("project")
    p.add_argument("--window", action="append", metavar="a,b", help="nghe đoạn a-b giây (dùng nhiều lần được); mặc định: các câu bị gắn cờ")
    p.add_argument("--all", action="store_true", help="nghe lại cả video")
    p.add_argument("--try", dest="tries", action="append", metavar="CÂU", help="chấm điểm câu này trên âm thanh (dùng nhiều lần được)")
    p.add_argument("--src", default="V1")
    p.add_argument("--model", help="ép dùng model khác, ví dụ large-v3: nghe tốt hơn, chậm hơn khi chạy CPU")


def windows(spans: list[tuple[float, float]], end: float, span: float = SPAN) -> list[tuple[float, float]]:
    """Gộp các đoạn chạm nhau, nới 0,3 s mỗi bên, rồi chia thành cửa sổ không quá `span` giây."""
    merged: list[list[float]] = []
    for a, b in sorted(spans):
        a, b = max(0.0, a - 0.3), min(end, b + 0.3)
        if merged and a <= merged[-1][1] + 0.2:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    out = []
    for a, b in merged:
        n = max(1, int(np.ceil((b - a) / span)))
        step = (b - a) / n
        out += [(round(max(a, a + k * step - (0.4 if k else 0)), 2), round(a + (k + 1) * step, 2)) for k in range(n)]
    return out


def agree(heard: list[str]) -> str:
    """Cách nghe tốt nhất, từ nào dưới 60 % các cách nghe còn lại đồng ý thì để trong [ngoặc vuông]."""
    split = [h.split() for h in heard]
    norm = [[re.sub(r"\W", "", w.lower()) for w in s] for s in split]
    if not split:
        return ""
    votes = np.zeros(len(split[0]))
    for other in norm[1:]:
        for m in difflib.SequenceMatcher(None, norm[0], other, autojunk=False).get_matching_blocks():
            votes[m.a:m.a + m.size] += 1
    sure = votes >= 0.6 * (len(split) - 1)
    out = " ".join(w if ok else f"[{w}]" for w, ok in zip(split[0], sure))
    return out.replace("] [", " ")


def listen(model, audio: np.ndarray, language: str, tries: list[str]) -> tuple[list[tuple[float, str]], list[tuple[float, str]]]:
    """-> ([(điểm, cách nghe)], [(điểm, câu thử)]) cho một cửa sổ ngắn."""
    from faster_whisper.tokenizer import Tokenizer
    tok = Tokenizer(model.hf_tokenizer, model.model.is_multilingual, task="transcribe", language=language)
    feat = model.feature_extractor(media.level(audio))
    n = min(feat.shape[-1], 3000)
    enc = model.encode(np.pad(feat[:, :3000], ((0, 0), (0, 3000 - n))))
    res = model.model.generate(enc, [[*tok.sot_sequence, tok.no_timestamps]], beam_size=8, num_hypotheses=6,
                               return_scores=True, max_length=120)[0]
    heard, seen = [], set()
    for score, ids in zip(res.scores, res.sequences_ids):
        text = tok.decode(ids).strip()
        key = re.sub(r"\W", "", text.lower())
        if key and key not in seen:
            seen.add(key)
            heard.append((round(float(score), 2), text))
    rated = []
    for t in tries:
        ids = tok.encode(" " + t.strip())
        p = np.array(model.model.align(enc, tok.sot_sequence, [ids], n)[0].text_token_probs)
        rated.append((round(float(np.log(p + 1e-9).mean()), 2), t))
    return heard, sorted(rated, reverse=True)


def run(args: argparse.Namespace) -> int:
    proj = Project.open(args.project)
    src, meta = proj.source(args.src), proj.meta()
    if args.window:
        spans = [tuple(float(x) for x in w.split(",")) for w in args.window]
        wins = [(max(0.0, a), min(src["duration"], b)) for a, b in spans]
    elif args.all:
        wins = windows([(0.0, src["duration"])], src["duration"])
    else:
        wins = windows([(s["s"], s["e"]) for s in meta["sentences"] if s["src"] == src["id"] and s["flags"]], src["duration"])
        if not wins:
            print("OK không có câu nào bị gắn cờ. Vẫn muốn nghe lại: thêm --all hoặc --window a,b")
            return 0
    audio, model = media.read_audio(src["path"]), load_model(args.model)
    lines = []
    for a, b in wins:
        heard, rated = listen(model, audio[int(a * SR):int(b * SR)], meta["language"], args.tries or [])
        real = [h for h in heard if not is_fake(h[1])]
        lines.append(f"[{a:.1f}-{b:.1f}] " + (agree([t for _, t in real]) if real else "(không nghe ra lời: nhạc, gió hoặc vỗ tay)"))
        lines += [f"    {s:.2f} {t}" for s, t in real[:4]]
        lines += [f"    thử {s:.2f} {t}" for s, t in rated]
    proj.path("nghe-lai.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:60]))
    if len(lines) > 60:
        print(f"... xem hết trong {proj.root / 'nghe-lai.txt'}")
    print("Từ trong [ngoặc vuông] phải ghi vào `check` để người dùng nghe lại. Các cách nghe giống nhau vẫn có thể cùng sai: câu nào không tròn nghĩa thì cũng ghi `check`.")
    used = args.model or machine()["model"]
    if not used.startswith("large"):
        print(f"LƯU Ý model {used} hay nghe sai mà mọi cách nghe vẫn giống nhau. Câu sẽ lên ảnh nên nghe thêm bằng --model large-v3 (tải 3,1 GB), "
              "hoặc ghi `check` cho mọi câu để người dùng nghe lại.")
    return 0
