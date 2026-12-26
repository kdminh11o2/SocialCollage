import copy

from socialcollage import script

LINE = {"start_s": 1.0, "end_s": 5.0, "source": ["S001"], "text": "Ba năm sau, em vẫn pha cà phê, nhưng là pha cho cả đội"}
PANEL = {"t": 2.0, "line": "L01", "text": ["Em vẫn", "pha cà phê"]}
PLAN = {"lines": {"L01": LINE}, "sets": [{"id": "01", "title": "Cà phê", "panels": [PANEL] * 4}]}


def errors(plan, sids=("S001",)):
    return script.check(plan, {"V1": 10.0}, set(sids))


def edited(**kw):
    p = copy.deepcopy(PLAN)
    p["sets"][0]["panels"][0] = {**PANEL, **kw}
    return p


def test_quote_needs_the_spoken_words_in_order():
    said = LINE["text"]
    assert script.quoted("EM VẪN PHA CÀ PHÊ", said)
    assert script.quoted("Ba năm sau... pha cho cả đội", said)  # có cắt, có đánh dấu
    assert not script.quoted("Ba năm sau pha cho cả đội", said)  # cắt mà giấu
    assert not script.quoted("Pha cho cả đội... ba năm sau", said)  # đảo thứ tự
    assert not script.quoted("Em thích pha cà phê", said) and not script.quoted("...", said)


def test_check_reports_bad_references():
    assert errors(PLAN) == []
    assert errors(edited(text=["Em ghét cà phê"]))[0].startswith("E402 01#1")
    assert errors(edited(line="L09"))[0].startswith("E201 01#1")
    assert errors(edited(t=11))[0].startswith("E301 01#1")
    assert errors(PLAN, sids=())[0].startswith("E201 L01")
    five = copy.deepcopy(PLAN)
    five["sets"][0]["panels"].append(PANEL)
    assert errors(five)[0].startswith("E101")


def test_line_without_sentence_id_needs_a_check_note():
    p = copy.deepcopy(PLAN)
    p["lines"]["L01"]["source"] = []
    assert errors(p)[0].startswith("E203 L01")
    p["lines"]["L01"]["check"] = "máy không nghe ra, người dùng nghe lại"
    assert errors(p) == []


def test_font_and_shadow_are_fixed():
    assert errors({**PLAN, "style": {"font": "fonts/khac.ttf"}})[0].startswith("E101")
    assert errors({**PLAN, "style": {"shadow": 0}})[0].startswith("E101")


def test_unused_sentences_are_listed():
    ss = [{"id": i, "text": t, "flags": f} for i, t, f in (("S001", "a b c d", []), ("S002", "một câu chưa dùng", []),
                                                        ("S003", "hãy subscribe cho kênh", ["BỊA?"]), ("S004", "dạ", []))]
    assert script.unused(PLAN, ss) == ["S002"]


def test_missing_logo_is_an_error():
    p = {**PLAN, "style": {"logo": {"file": "brand/khong-co.png"}}}
    assert errors(p)[0].startswith("E500")


def test_export_flags_far_pictures_and_doubtful_words():
    p = edited(t=9.5)
    p["lines"]["L01"]["check"] = "nghe lại 'đội'"
    p["sets"][0]["panels"][1] = {"t": 3, "moment": ["Cả hai cười"]}
    md = script.export(p, "thu")
    assert "| 1 | 9.5 | Em vẫn pha cà phê | hình khác lúc nói; cần nghe lại |" in md
    assert "| 2 | 3 | (Cả hai cười) | khoảnh khắc, không phải lời trích |" in md
    assert "nghe lại 'đội'" in md
