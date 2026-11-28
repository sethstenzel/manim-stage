"""The rogue DHCP explainer (examples/rogue_dhcp) renders with its cues, chapters and theme."""

from pathlib import Path

from PIL import Image

from manim_stage import web
from manim_stage.runner import run_capture

FILE = Path(__file__).resolve().parent.parent / "examples" / "rogue_dhcp" / "rogue_dhcp.py"
CUES = [
    "discover",
    "lease",
    "rogue_joins",
    "race",
    "rogue_ack",
    "detour",
    "starvation",
    "snooping",
    "defenses",
]
SECTIONS = ["Normal DHCP", "A rogue server answers first", "What the bad lease does", "Defenses"]


def test_rogue_dhcp_renders_with_its_cues_chapters_and_theme(tmp_path):
    r = run_capture(FILE, "RogueDhcp", fps=10, width=192, height=108, cache_dir=tmp_path / "c")
    tl = r.timeline
    assert not tl.warnings, tl.warnings
    assert len(r.frames) == tl.duration_frames > 0
    assert 40 <= tl.duration_frames / 10 <= 75
    assert [e.label for e in tl.events if e.kind == "cue"] == CUES
    assert [c.title for c in web.chapters(tl.to_dict())] == SECTIONS
    px = Image.open(r.frames[0]).convert("RGB").getpixel((2, 2))
    assert px == (0x14, 0x16, 0x1F)  # background from .manim-stage/project.json
