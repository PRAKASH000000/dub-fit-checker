import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dub_fit import Cue, check, parse_srt, summarise  # noqa: E402

SRT = """1
00:00:00,000 --> 00:00:03,000
Hello <b>world</b> again

2
00:00:03,500 --> 00:00:05,000
Second line
"""


def test_parse_srt_strips_tags_and_times():
    cues = parse_srt(SRT)
    assert len(cues) == 2
    assert cues[0].text == "Hello world again"
    assert cues[0].duration == 3.0
    assert cues[1].start == 3.5


def test_ok_when_estimate_matches_window():
    src = [Cue(1, 0, 3, "x" * 45)]
    tgt = [Cue(1, 0, 3, "y" * 33)]  # 33/11 = 3.0s Tamil
    assert check(src, tgt, "ta")[0].verdict == "ok"


def test_trim_when_far_too_long():
    src = [Cue(1, 0, 2, "short")]
    tgt = [Cue(1, 0, 2, "y" * 66)]  # 6s of speech in a 2s window
    fit = check(src, tgt, "ta")[0]
    assert fit.verdict == "trim"
    assert "Cut about" in fit.advice


def test_pad_when_far_too_short():
    src = [Cue(1, 0, 4, "a long source line here")]
    tgt = [Cue(1, 0, 4, "yes")]  # tiny target
    assert check(src, tgt, "en")[0].verdict == "pad"


def test_rush_risk_band():
    src = [Cue(1, 0, 3, "x")]
    tgt = [Cue(1, 0, 3, "y" * 38)]  # 38/11=3.45s, ratio 1.15
    assert check(src, tgt, "ta")[0].verdict == "rush-risk"


def test_cps_override():
    src = [Cue(1, 0, 2, "x")]
    tgt = [Cue(1, 0, 2, "y" * 40)]
    assert check(src, tgt, "ta", cps=20)[0].verdict == "ok"


def test_summary_percent():
    fits = check([Cue(1, 0, 3, "x"), Cue(2, 3, 5, "x")],
                 [Cue(1, 0, 3, "y" * 33), Cue(2, 3, 5, "y" * 99)], "ta")
    s = summarise(fits)
    assert s["cues"] == 2 and s["ok"] == 1 and s["fit_percent"] == 50
