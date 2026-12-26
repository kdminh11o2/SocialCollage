import shutil

import numpy as np
import pytest
from PIL import Image

from socialcollage import collage, picture, setup
from socialcollage.project import slug

PANEL = {"t": 2.0, "line": "L01", "text": ["Em vẫn", "pha cà phê"]}


def test_moment_keeps_both_brackets():
    assert collage.panel_lines({"moment": ["Sếp mỉm cười"]}, "upper") == ["(SẾP MỈM CƯỜI)"]
    assert collage.panel_lines({"moment": ["Cả hai", "cùng cười"]}, "as_is") == ["(Cả hai", "cùng cười)"]
    assert collage.panel_lines({"speaker": "Sếp", "text": ["pha đi em"]}, "upper") == ["SẾP: PHA ĐI EM"]


@pytest.mark.parametrize("aspect", [0.8, 1.2])
def test_window_stays_inside_with_the_panel_aspect(aspect):
    for crop in ({}, {"x": 0.0, "y": 0.0, "w": 0.3}, {"x": 1.0, "y": 1.0, "w": 1.0}):
        for W, H in ((1080, 1920), (1920, 1080)):
            x, y, w, h = picture.window(W, H, aspect, crop, [(0.4, 0.3, 0.1, 0.1)])
            assert x >= 0 and y >= 0 and x + w <= W + 1 and y + h <= H + 1
            assert abs(w / h - aspect) < 0.01


@pytest.mark.parametrize("n", [4, 6])
def test_build_set_fills_the_canvas(n, monkeypatch):
    monkeypatch.setattr(collage, "faces", lambda rgb, score=0.6: [])
    s = {"id": "01", "title": "x", "panels": [{**PANEL, "t": k} for k in range(n)]}
    pic, warn = collage.build_set(s, lambda p: np.full((960, 540, 3), 90, np.uint8), (540, 675), dict(collage.STYLE))
    assert pic.shape == (675, 540, 3) and warn == []
    assert (pic[-1, -1] < 200).all() and (pic[:, 268:272] == 255).all()
    assert (pic > 250).any(axis=2).mean() > 0.01


def test_repeated_frame_is_reported(monkeypatch):
    monkeypatch.setattr(collage, "faces", lambda rgb, score=0.6: [])
    s = {"id": "01", "title": "x", "panels": [PANEL] * 4}
    assert "hai lần" in collage.build_set(s, lambda p: np.zeros((960, 540, 3), np.uint8), (540, 675), dict(collage.STYLE))[1][0]


def test_shadow_darkens_behind_white_text():
    white = np.full((400, 400, 3), 235, np.uint8)
    dark = collage.draw_text(white, ["CHỮ TRẮNG"], 34, "#FFFFFF", "bottom")[2]
    none = collage.draw_text(white, ["CHỮ TRẮNG"], 34, "#FFFFFF", "bottom", shadow=0)[2]
    assert none > 0.9 and dark < collage.BRIGHT


def test_four_panels_are_always_4_by_5():
    plan = {"size_6": [1080, 1920]}
    assert collage.canvas_size(plan, {"panels": [PANEL] * 4}) == (1080, 1350)
    assert collage.canvas_size(plan, {"panels": [PANEL] * 6}) == (1080, 1920)
    assert collage.canvas_size({}, {"panels": [PANEL] * 6}) == (1080, 1350)


def test_logo_goes_to_its_corner(tmp_path, monkeypatch):
    Image.new("RGBA", (100, 50), (255, 0, 0, 255)).save(tmp_path / "logo.png")
    monkeypatch.setattr(collage, "ASSETS", tmp_path)
    pic, box = collage.add_logo(np.zeros((500, 400, 3), np.uint8), {"file": "logo.png", "corner": "bottom-right", "width": 0.25, "margin": 0.05})
    assert box == (280, 430, 380, 480) and tuple(pic[450, 300]) == (255, 0, 0) and pic[10, 10].sum() == 0


def test_profile_follows_the_machine():
    assert setup.choose([{"vram_mb": 8188}], 32, "Windows") == "gpu"
    assert setup.choose([{"vram_mb": 4096}], 16, "Windows") == "gpu-lite"
    assert setup.choose([], 16, "Darwin") == "cpu" and setup.choose([], 6, "Windows") == "cpu-lite"


def test_forced_profile_is_remembered():
    forced = setup.decide("cpu-lite", None, {}, "gpu")
    assert (forced["profile"], forced["model"], forced["forced"]) == ("cpu-lite", "small", True)
    assert setup.decide(None, None, forced, "gpu") == forced
    assert setup.decide("auto", None, forced, "gpu")["model"] == "large-v3"
    assert setup.decide(None, "small", {}, "cpu")["model"] == "small" and not setup.decide(None, None, {}, "cpu")["forced"]


def test_slug_drops_vietnamese_marks():
    assert slug("Đi làm về Đà Lạt!") == "di-lam-ve-da-lat" and slug("???") == "du-an"


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="chưa cài FFmpeg")
def test_demo_makes_two_pictures(tmp_path, monkeypatch, capsys):
    from socialcollage import demo, project
    monkeypatch.setattr(project, "PROJECTS", tmp_path / "Dự án có dấu")
    assert demo.run(type("A", (), {"project": "demo"})()) == 0
    out = tmp_path / "Dự án có dấu" / "demo"
    pics = sorted((out / "out" / "mau").glob("0*.jpg"))
    assert [Image.open(p).size for p in pics] == [(1080, 1350)] * 2
    assert "Ly cà phê" in (out / "kich-ban" / "mau.md").read_text(encoding="utf-8")
    assert "WARN" not in capsys.readouterr().out
