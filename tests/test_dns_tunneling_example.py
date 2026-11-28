"""The DNS tunneling explainer (examples/dns_tunneling) renders: cues, chapters, theme."""

from pathlib import Path

from PIL import Image

from manim_stage import web
from manim_stage.runner import run_capture

FILE = Path(__file__).resolve().parent.parent / "examples" / "dns_tunneling" / "dns_tunneling.py"
CUES = [
    "blocked",
    "dns_allowed",
    "encode",
    "exfiltrate",
    "commands",
    "polling",
    "detect",
    "defenses",
]
SECTIONS = [
    "Only DNS gets out",
    "Data out in questions",
    "Commands back in answers",
    "Detection and defenses",
]


def test_dns_tunneling_renders_with_its_cues_chapters_and_theme(tmp_path):
    r = run_capture(FILE, "DnsTunneling", fps=10, width=192, height=108, cache_dir=tmp_path / "c")
    tl = r.timeline
    assert not tl.warnings, tl.warnings
    assert len(r.frames) == tl.duration_frames > 0
    assert 40 <= tl.duration_frames / 10 <= 75
    assert [e.label for e in tl.events if e.kind == "cue"] == CUES
    assert [c.title for c in web.chapters(tl.to_dict())] == SECTIONS
    px = Image.open(r.frames[0]).convert("RGB").getpixel((2, 2))
    assert px == (0x11, 0x1A, 0x24)  # background from .manim-stage/project.json
