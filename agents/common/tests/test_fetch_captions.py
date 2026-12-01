import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research"))
import fetch_captions as fc  # noqa: E402


def test_video_id_from_links_and_bare_ids():
    for s in ("https://www.youtube.com/watch?v=nYKpik-o8zI", "https://youtu.be/nYKpik-o8zI?t=5", "https://www.youtube.com/shorts/nYKpik-o8zI", "nYKpik-o8zI", "https://www.youtube.com/watch?v=nYKpik-o8zI&list=PL1"):
        assert fc.video_id(s) == "nYKpik-o8zI"
    assert fc.video_id("not a link") is None and fc.video_id("") is None


def test_vtt_to_text_removes_timestamps_tags_and_repeats():
    vtt = """WEBVTT
Kind: captions
Language: en

00:00:01.000 --> 00:00:03.000 align:start position:0%
Fibonacci levels are <c>38.2</c> and 50

00:00:03.000 --> 00:00:05.000
Fibonacci levels are 38.2 and 50
and 61.8 percent.

2
00:00:05.000 --> 00:00:06.000
and 61.8 percent.
"""
    t = fc.vtt_to_text(vtt)
    assert t == "Fibonacci levels are 38.2 and 50 and 61.8 percent." and "-->" not in t and "<" not in t


def test_pick_vtt_prefers_manual_over_auto_variants():
    files = [Path("x.en-orig.vtt"), Path("x.en.vtt"), Path("x.en-US.vtt")]
    assert fc.pick_vtt(files).name == "x.en.vtt" and fc.pick_vtt([]) is None
