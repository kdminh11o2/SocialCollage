"""Lệnh `collage <lệnh>`. Kết quả in ngắn, có mã lỗi E###, vì người đọc chính là AI."""
from __future__ import annotations

import argparse
import importlib
import sys

COMMANDS = {
    "setup": ("socialcollage.setup", "kiểm tra máy, còn thiếu gì và cách cài (--download: tải model, chạy thử)"),
    "demo": ("socialcollage.demo", "tự tạo video hoạt hình mẫu và làm thử 2 ảnh, không cần video của bạn"),
    "ingest": ("socialcollage.asr", "phiên âm video -> loi-thoai.txt có mã câu S###"),
    "relisten": ("socialcollage.relisten", "nghe lại đoạn khó, so các cách nghe, chấm điểm câu nghi ngờ"),
    "frames": ("socialcollage.frames", "bảng khung hình có mốc giây để chọn (--eyes: soi mắt)"),
    "check": ("socialcollage.script", "soát kịch bản JSON, xuất kich-ban.md để duyệt"),
    "make": ("socialcollage.collage", "xuất ảnh ghép 4/6 khung từ kịch bản"),
}


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # terminal Windows mặc định không phải UTF-8
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    argv = sys.argv[1:] if argv is None else argv
    chosen = next((a for a in argv if not a.startswith("-")), None)
    ap = argparse.ArgumentParser(prog="collage", description="SocialCollage: bóc video thành ảnh ghép có lời thoại.")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="<lệnh>")
    for name, (mod, help_) in COMMANDS.items():
        p = sub.add_parser(name, help=help_, description=help_)
        if name == chosen:  # chỉ nạp module của lệnh đang chạy
            importlib.import_module(mod).add_args(p)
    args = ap.parse_args(argv)
    return importlib.import_module(COMMANDS[args.cmd][0]).run(args) or 0


if __name__ == "__main__":
    sys.exit(main())
