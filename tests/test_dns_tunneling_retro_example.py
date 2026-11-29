"""The retro-poster DNS tunneling explainer (examples/dns_tunneling_retro) renders."""

from pathlib import Path

import numpy as np
from PIL import Image

from manim_stage import web
from manim_stage.runner import run_capture

FILE = (
    Path(__file__).resolve().parent.parent
    / "examples"
    / "dns_tunneling_retro"
    / "dns_tunneling_retro.py"
)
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


def test_dns_tunneling_retro_renders_with_its_cues_chapters_and_style(tmp_path):
    r = run_capture(
        FILE, "DnsTunnelingRetro", fps=10, width=192, height=108, cache_dir=tmp_path / "c"
    )
    tl = r.timeline
    assert not tl.warnings, tl.warnings
    assert len(r.frames) == tl.duration_frames > 0
    assert 40 <= tl.duration_frames / 10 <= 75
    assert [e.label for e in tl.events if e.kind == "cue"] == CUES
    assert [c.title for c in web.chapters(tl.to_dict())] == SECTIONS
    # background from the retro-poster style (print grain specks it a little)
    im = np.asarray(Image.open(r.frames[0]).convert("RGB"), dtype=float)
    assert np.abs(im[:8, :8].mean(axis=(0, 1)) - [0x26, 0x2B, 0x33]).max() < 10
    assert im.std() > 0.5  # the grain is there (frame 0 is otherwise empty)
