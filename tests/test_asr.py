from socialcollage import asr, frames, relisten


def W(text, s, e, p=0.9, **kw):
    return {"w": text, "s": s, "e": e, "p": p, **kw}


def test_sentences_split_on_punctuation_and_pauses():
    ws = [W("xin", 0, .3), W("chào.", .3, .6), W("em", .7, .9), W("là", .9, 1.1), W("Lan", 1.1, 1.4), W("rồi", 3.0, 3.3)]
    ss = asr.sentences(ws, "V1", 5)
    assert [s["text"] for s in ss] == ["Xin chào.", "Em là Lan", "Rồi"]
    assert [s["id"] for s in ss] == ["S005", "S006", "S007"] and ss[1]["s"] == 0.7 and ss[1]["e"] == 1.4


def test_long_speech_without_pauses_is_still_split():
    ws = [W("a", k * 0.3, k * 0.3 + 0.3) for k in range(100)]
    assert max(s["e"] - s["s"] for s in asr.sentences(ws)) <= asr.MAX_S + 0.31


def test_invented_and_unclear_sentences_are_flagged():
    ws = [W("Hãy", 0, .3), W("subscribe", .3, .6), W("cho", .6, .8), W("kênh.", .8, 1), W("mờ", 2.5, 2.8, p=0.3)]
    ss = asr.sentences(ws)
    assert ss[0]["flags"] == ["BỊA?"] and ss[1]["flags"] == ["nghe chưa rõ"]
    assert asr.is_fake("Để không bỏ lỡ những video hấp dẫn") and not asr.is_fake("Em cảm ơn sếp đã tin em")


def test_windows_merge_and_stay_short():
    ws = relisten.windows([(0.0, 4.0), (4.2, 12.0), (30.0, 31.0)], 40.0)
    assert ws[0][0] == 0 and all(b - a <= relisten.SPAN + 0.5 for a, b in ws)
    assert ws[-1] == (29.7, 31.3) and len(ws) == 3


def test_agree_brackets_the_words_in_doubt():
    heard = ["em vẫn pha trà", "em vẫn pha cà", "em vẫn pha chè"]
    assert relisten.agree(heard) == "em vẫn pha [trà]"
    assert relisten.agree(["một câu"]) == "một câu" and relisten.agree([]) == ""


def test_frame_times_are_capped():
    assert len(frames.times(0, 600, 0.2)) == frames.MAX
    assert frames.times(10, 11, 0.5) == [10.0, 10.5]
