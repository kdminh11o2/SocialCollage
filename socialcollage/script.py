"""`collage check`: soát kịch bản JSON (chữ trên ảnh phải là lời đã nói) và xuất kich-ban.md cho người dùng duyệt."""
from __future__ import annotations

import argparse
import json
import re
import unicodedata

from socialcollage.config import ASSETS, SCHEMA
from socialcollage.project import Project

FAR = 3.0  # hình lệch lời quá số giây này thì ghi chú trong kich-ban.md


def words(text: str) -> list[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())


def quoted(text: str, said: str) -> bool:
    """True khi `text` chỉ gồm lời trong `said`, đúng thứ tự, chỗ cắt nào cũng có dấu "..."."""
    src, pos = words(said), 0
    chunks = [w for w in (words(c) for c in re.split(r"\.{3}|…", text)) if w]
    for ch in chunks:
        hit = next((k for k in range(pos, len(src) - len(ch) + 1) if src[k:k + len(ch)] == ch), None)
        if hit is None:
            return False
        pos = hit + len(ch)
    return bool(chunks)


def line_ids(panel: dict) -> list[str]:
    ids = panel.get("line", [])
    return [ids] if isinstance(ids, str) else ids


def check(plan: dict, durations: dict[str, float], sids: set[str]) -> list[str]:
    """Danh sách lỗi, rỗng = đạt."""
    import jsonschema
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errs = [f"E101 {'/'.join(map(str, e.absolute_path)) or 'gốc'}: {e.message[:150]}"
            for e in jsonschema.Draft202012Validator(schema).iter_errors(plan)]
    if errs:
        return errs
    logo = plan.get("style", {}).get("logo", {}).get("file")
    if logo and not (ASSETS / logo).is_file():
        errs.append(f"E500 không thấy logo: assets/{logo}")
    lines = plan["lines"]
    for lid, ln in lines.items():
        errs += [f"E201 {lid}: loi-thoai.txt không có câu {s}" for s in ln["source"] if s not in sids]
        if not ln["source"] and not ln.get("check"):
            errs.append(f"E203 {lid}: câu không có mã S### thì phải ghi `check` (nghe lại chỗ nào)")
        if not ln["start_s"] < ln["end_s"] <= durations.get(ln.get("src", "V1"), 0) + 0.1:
            errs.append(f"E301 {lid}: mốc {ln['start_s']}-{ln['end_s']} s nằm ngoài video")
    if len({s["id"] for s in plan["sets"]}) < len(plan["sets"]):
        errs.append("E202 trùng id bộ ảnh")
    for s in plan["sets"]:
        for k, p in enumerate(s["panels"], 1):
            tag = f"{s['id']}#{k}"
            if p["t"] >= durations.get(p.get("src", "V1"), 0):
                errs.append(f"E301 {tag}: t={p['t']} s nằm ngoài video")
            if "moment" in p:
                continue
            miss = [i for i in line_ids(p) if i not in lines]
            if miss:
                errs.append(f"E201 {tag}: không có câu {', '.join(miss)} trong `lines`")
            elif not quoted(" ".join(p["text"]), " ".join(lines[i]["text"] for i in line_ids(p))):
                errs.append(f"E402 {tag}: chữ khác lời nói trong {', '.join(line_ids(p))} (chỗ cắt phải ghi '...'): {' '.join(p['text'])}")
    return errs


def unused(plan: dict, sentences: list[dict]) -> list[str]:
    """Câu nghe rõ mà chưa bộ ảnh nào trích: gợi ý để bóc thêm phương án."""
    ids = {i for s in plan["sets"] for p in s["panels"] for i in line_ids(p)}
    used = {x for i in ids for x in plan["lines"][i]["source"]}
    return [s["id"] for s in sentences if s["id"] not in used and "BỊA?" not in s["flags"] and len(words(s["text"])) >= 4]


def export(plan: dict, name: str) -> str:
    """Kịch bản dạng Markdown để gửi người dùng duyệt."""
    out = [f"# Kịch bản {name}", "", f"{len(plan['sets'])} bộ ảnh. Mốc giây tính theo video gốc.", ""]
    todo = [(i, ln) for i, ln in plan["lines"].items() if ln.get("check")]
    if todo:
        out += ["## Cần nghe lại trước khi đăng", ""]
        out += [f"- **{ln['start_s']:g}-{ln['end_s']:g} s**: \"{ln['text']}\" ({ln['check']})" for _, ln in todo] + [""]
    for s in plan["sets"]:
        out += [f"## {s['id']}. {s['title']} ({len(s['panels'])} khung)", ""]
        if s.get("note"):
            out += [s["note"], ""]
        out += ["| Khung | Giây | Chữ trên ảnh | Ghi chú |", "|---|---|---|---|"]
        for k, p in enumerate(s["panels"], 1):
            if "moment" in p:
                text, note = f"({' '.join(p['moment'])})", "khoảnh khắc, không phải lời trích"
            else:
                ls = [plan["lines"][i] for i in line_ids(p)]
                text = (f"{p['speaker']}: " if p.get("speaker") else "") + " ".join(p["text"])
                far = p.get("src", "V1") != ls[0].get("src", "V1") or not (
                    min(x["start_s"] for x in ls) - FAR <= p["t"] <= max(x["end_s"] for x in ls) + FAR)
                note = "; ".join((["hình khác lúc nói"] if far else []) + (["cần nghe lại"] if any(x.get("check") for x in ls) else []))
            out.append(f"| {k} | {p['t']:g} | {text} | {note} |")
        out.append("")
    return "\n".join(out)


def load(proj: Project, name: str) -> tuple[dict, str]:
    """Đọc + soát kịch bản; có lỗi thì in ra và dừng. -> (kịch bản, tên không đuôi)."""
    path = proj.script(name)
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise SystemExit(f"E100 {path.name} không phải JSON hợp lệ: {e}") from None
    meta = proj.meta()
    errs = check(plan, {s["id"]: s["duration"] for s in meta["sources"]}, {s["id"] for s in meta["sentences"]})
    if errs:
        raise SystemExit("\n".join(errs[:20]))
    return plan, path.stem


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("project")
    p.add_argument("script", help="tên file trong projects/<dự án>/kich-ban/")


def run(args: argparse.Namespace) -> int:
    proj = Project.open(args.project)
    plan, stem = load(proj, args.script)
    dst = proj.path("kich-ban", f"{stem}.md")
    dst.write_text(export(plan, stem), encoding="utf-8")
    n4 = sum(len(s["panels"]) == 4 for s in plan["sets"])
    print(f"OK {len(plan['sets'])} bộ ảnh hợp lệ ({n4} bộ 4 khung, {len(plan['sets']) - n4} bộ 6 khung) → {dst}")
    rest = unused(plan, proj.meta()["sentences"])
    if rest:
        print(f"CHƯA DÙNG {len(rest)} câu: {', '.join(rest[:20])} → nghe lại rồi thử thêm phương án")
    return 0
