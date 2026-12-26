"""Thư mục dự án projects/<tên>/: project.json, loi-thoai.txt, kich-ban/, khung-hinh/, out/, cache/."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from socialcollage.config import PROJECTS


def slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40].strip("-") or "du-an"


class Project:
    def __init__(self, root: Path):
        self.root, self.name = root, root.name

    @classmethod
    def open(cls, name: str, create: bool = False) -> "Project":
        root = PROJECTS / name if (PROJECTS / name).is_dir() else PROJECTS / slug(name)
        if not root.is_dir():
            if not create:
                have = sorted(p.name for p in PROJECTS.glob("*") if p.is_dir())
                raise SystemExit(f"E010 không có dự án '{name}'. Đang có: {', '.join(have[:12]) or '(chưa có)'}")
            root.mkdir(parents=True)
        return cls(root)

    def path(self, *parts: str) -> Path:
        p = self.root.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def meta(self) -> dict:
        p = self.root / "project.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"language": "vi", "sources": [], "sentences": []}

    def save(self, meta: dict) -> None:
        self.path("project.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    def source(self, sid: str = "V1") -> dict:
        s = next((s for s in self.meta()["sources"] if s["id"] == sid), None)
        if not s:
            raise SystemExit(f"E011 dự án {self.name} không có video {sid}: chạy `collage ingest` trước")
        if not Path(s["path"]).exists():
            raise SystemExit(f"E012 video gốc đã bị chuyển đi: {s['path']}")
        return s

    def script(self, name: str) -> Path:
        """File kịch bản: đường dẫn đầy đủ, hoặc tên trong projects/<p>/kich-ban/."""
        for p in (Path(name), self.root / "kich-ban" / name, self.root / "kich-ban" / f"{name}.json"):
            if p.is_file():
                return p
        raise SystemExit(f"E013 không thấy kịch bản '{name}' trong projects/{self.name}/kich-ban/")
