"""Style templates (ADR-0015): style files, the project theme, the kit, StageScene's
texture, the CLI and the Studio's Project panel."""

import json
import os
import time
from pathlib import Path

import pytest
from test_schemas import validator

from manim_stage import project as pj
from manim_stage import styles as st
from manim_stage.styles import kit


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("MANIM_STAGE_STYLES", str(tmp_path / "user-styles"))
    monkeypatch.delenv("MANIM_STAGE_STYLE", raising=False)
    monkeypatch.delenv("MANIM_STAGE_PROJECT", raising=False)
    pj.reset_cache()
    yield
    pj.reset_cache()


def write_project(root: Path, theme: dict) -> Path:
    path = root / ".manim-stage" / "project.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = {"schema": pj.SCHEMA, "version": pj.VERSION, "theme": theme}
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def style_doc(name: str, **kw) -> dict:
    return {"schema": st.SCHEMA, "version": st.VERSION, "name": name, **kw}


@pytest.mark.parametrize("path", sorted(st.BUILTIN_DIR.glob("*.json")), ids=lambda p: p.stem)
def test_builtin_styles_are_valid(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    validator("style.schema.json").validate(doc)
    style = st.load_file(path)
    assert style.name == path.stem and style.title and style.description
    assert {"background", "text", "primary", "accent", "ink", "paper"} <= set(style.colors)
    assert set(st.FONT_ROLES) <= set(style.fonts)
    assert st.get(path.stem).origin == "builtin"


def test_project_theme_starts_from_a_style_and_stores_only_overrides(tmp_path):
    path = write_project(tmp_path, {"style": "retro-poster", "colors": {"accent": "#112233"}})
    proj = pj.load(path)
    th = proj.theme
    retro = st.get("retro-poster")
    assert th.style == "retro-poster" and th.accent == "#112233"
    assert th.background == retro.colors["background"] and th.paper == retro.colors["paper"]
    assert th.code_style == retro.code_style and th.texture == retro.texture
    assert th.font_role("script").slant == "ITALIC"
    assert th.font_role("nonsense") == th.font_role("text")  # unknown roles use text
    # saving writes the choice and the override, not the style's values
    pj.save(proj)
    doc = json.loads(path.read_text(encoding="utf-8"))
    validator("project.schema.json").validate(doc)
    assert doc["theme"] == {"style": "retro-poster", "colors": {"accent": "#112233"}}
    # texture can be turned off; fonts overridden per role
    write_project(tmp_path, {"style": "retro-poster", "texture": False, "fonts": {"mono": ["X"]}})
    th = pj.load(path).theme
    assert th.texture is None and th.fonts["mono"].fonts == ["X"]
    assert th.to_dict()["texture"] is False and th.to_dict()["fonts"] == {"mono": ["X"]}
    validator("project.schema.json").validate({"schema": pj.SCHEMA, "version": 1,
                                               "theme": th.to_dict()})  # fmt: skip


def test_no_style_keeps_the_old_behaviour(tmp_path):
    path = write_project(tmp_path, {"colors": {"accent": "#FF0080"}})
    th = pj.load(path).theme
    assert th.style is None and th.texture is None and th.fonts == {}
    assert th.to_dict()["colors"] == {**pj.DEFAULT_COLORS, "accent": "#FF0080"}


def test_lookup_order_and_errors(tmp_path):
    write_project(tmp_path, {})
    project_style = style_doc("retro-poster", title="Mine", colors={"accent": "#010203"})
    st.write_file(st.project_dir(tmp_path) / "retro-poster.json", project_style)
    st.write_file(st.user_dir() / "house.json", style_doc("house", colors={"text": "#ABCDEF"}))
    found = st.available(tmp_path)
    assert found["retro-poster"].origin == "project" and found["house"].origin == "user"
    assert found["blueprint"].origin == "builtin"
    assert st.get("retro-poster", tmp_path).colors == {"accent": "#010203"}
    assert st.get("retro-poster").origin == "builtin"  # without a project
    with pytest.raises(st.StyleError, match="unknown style 'nope'"):
        st.get("nope", tmp_path)
    path = write_project(tmp_path, {"style": "nope"})
    with pytest.raises(pj.ProjectError, match="unknown style"):
        pj.load(path)
    for bad in (
        {"schema": "x", "version": 1, "name": "a"},
        style_doc("Bad Name"),
        style_doc("a", colors={"accent": "yellow"}),
        style_doc("a", fonts={"text": {"fonts": ["A"], "slant": "SIDEWAYS"}}),
    ):
        with pytest.raises(st.StyleError):
            st.from_dict(bad)
    assert st.slug("  My Retro Look! ") == "my-retro-look"


def test_env_override_and_cache_follow_the_style_file(tmp_path, monkeypatch):
    path = write_project(tmp_path, {"style": "mine"})
    mine = st.project_dir(tmp_path) / "mine.json"
    st.write_file(mine, style_doc("mine", colors={"accent": "#111111"}))
    anchor = tmp_path / "scene.py"
    assert pj.current(anchor).theme.accent == "#111111"
    time.sleep(0.05)
    st.write_file(mine, style_doc("mine", colors={"accent": "#222222"}))
    os.utime(mine, (time.time() + 5, time.time() + 5))  # coarse mtime clocks
    assert pj.current(anchor).theme.accent == "#222222"  # style edit seen without a reset
    monkeypatch.setenv("MANIM_STAGE_STYLE", "blueprint")
    th = pj.current(anchor).theme
    assert th.style == "blueprint" and th.accent == st.get("blueprint").colors["accent"]
    assert json.loads(path.read_text(encoding="utf-8"))["theme"]["style"] == "mine"  # untouched


def test_fonts_fall_back_to_what_is_installed():
    role = st.FontRole(["No Such Font 123", "Also Missing"], "ITALIC", "BOLD")
    assert role.name == ""  # Pango's default
    kw = role.text_kwargs()
    assert kw == {"font": "", "slant": "ITALIC", "weight": "BOLD", "warn_missing_font": False}
    installed = sorted(st._installed())
    if installed:
        assert st.first_installed("No Such Font 123", installed[0]) == installed[0]


def test_kit_colours_text_and_textures(tmp_path):
    th = pj.load(write_project(tmp_path, {"style": "retro-poster"})).theme
    plain = pj.load(write_project(tmp_path / "p", {})).theme
    assert kit.pick_color("ink", th) == th.ink and kit.pick_color("#123456", th) == "#123456"
    assert kit.pick_color("ink", plain) == plain.background  # stand-ins without a style
    assert kit.pick_color("paper", plain) == plain.text
    t = kit.text("Hi", 30, role="mono", color="accent", theme=th)
    assert t.get_fill_color().to_hex().upper() == th.accent.upper()
    layers = kit.layered_text("A", 40, colors=("ink", "error", "paper"), theme=th)
    assert len(layers) == 3 and layers[0].get_center()[1] < layers[2].get_center()[1]
    g = kit.grain(-1, 1, -1, 1, n=50, theme=th)
    assert len(g) == 2 and len(g[0].points) == 50 * len(kit._dots([0], [0], [1], "#fff", 1).points)
    assert kit.texture_layer(plain) is None
    assert kit.texture_layer(th) is not None
    dots = kit.halftone(-1, 1, -1, 1, "ink", theme=th)
    assert len(dots.points) > 0


SCENE = """
from manim import *
from manim_stage import StageScene


class Styled(StageScene):
    def construct(self):
        self.add(Text("hi"))
        self.wait(0.1)


class NoTexture(Styled):
    use_style_texture = False
"""


def test_stage_scene_lays_the_style_texture_over_every_frame(tmp_path, monkeypatch):
    from manim import tempconfig

    from manim_stage.runner import load_scene_class

    write_project(tmp_path, {"style": "retro-poster"})
    (tmp_path / "lesson.py").write_text(SCENE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with tempconfig({"dry_run": True, "disable_caching": True, "frame_rate": 10}):
        scene = load_scene_class(tmp_path / "lesson.py", "Styled")()
        scene.render()
        assert scene.stage_texture is not None
        assert scene.stage_texture in scene.foreground_mobjects
        scene = load_scene_class(tmp_path / "lesson.py", "NoTexture")()
        scene.render()
        assert scene.stage_texture is None and not scene.foreground_mobjects


def test_cli_style_list_show_use_save(tmp_path, capsys):
    from manim_stage.cli import main

    write_project(tmp_path, {"colors": {"accent": "#FF0080", "mine": "#010101"}})
    assert main(["style", "list", "-p", str(tmp_path)]) == 0
    assert "retro-poster" in capsys.readouterr().out
    assert main(["style", "show", "blueprint", "-p", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["name"] == "blueprint"
    assert main(["style", "use", "pulp-comic", "-p", str(tmp_path)]) == 0
    theme = json.loads((tmp_path / ".manim-stage" / "project.json").read_text("utf-8"))["theme"]
    assert theme == {"colors": {"mine": "#010101"}, "style": "pulp-comic"}  # overrides dropped
    assert main(["style", "save", "House Look", "-p", str(tmp_path)]) == 0
    saved = st.get("house-look", tmp_path)
    assert (
        saved.origin == "project" and saved.colors["paper"] == st.get("pulp-comic").colors["paper"]
    )
    assert main(["style", "save", "House Look", "-p", str(tmp_path)]) == 1  # exists
    assert main(["style", "use", "nope", "-p", str(tmp_path)]) == 1
    assert main(["style", "use", "none", "-p", str(tmp_path)]) == 0
    theme = json.loads((tmp_path / ".manim-stage" / "project.json").read_text("utf-8"))["theme"]
    assert "style" not in theme and theme["colors"]["accent"] == pj.DEFAULT_COLORS["accent"]


def test_project_panel_uses_saves_and_imports_styles(qtbot, tmp_path):
    from manim_stage.studio.ui.project_panel import ProjectPanel

    path = write_project(tmp_path, {"colors": {"accent": "#FF0080", "mine": "#010101"}})
    panel = ProjectPanel()
    qtbot.addWidget(panel)
    edits = []
    panel.applyRequested.connect(edits.append)
    panel.set_project(path)
    assert panel.style_box.currentData() == "" and not panel.texture_check.isEnabled()
    names = [panel.style_box.itemData(i) for i in range(panel.style_box.count())]
    assert {"retro-poster", "pulp-comic", "blueprint", "chalkboard"} <= set(names)

    panel.style_box.setCurrentIndex(panel.style_box.findData("retro-poster"))
    assert "Press Use" in panel.style_info.text()
    panel.use_style_btn.click()
    retro = st.get("retro-poster")
    assert panel.style_name == "retro-poster"
    assert panel.color_buttons["background"].value == retro.colors["background"]
    assert panel.texture_check.isEnabled() and panel.texture_check.isChecked()
    panel.color_buttons["accent"].set_value("#123456")
    theme = panel.collected()["theme"]
    assert theme["style"] == "retro-poster"
    assert theme["colors"] == {"accent": "#123456", "mine": "#010101"}  # only differences
    assert "code_style" not in theme  # inherited, not copied
    panel.texture_check.setChecked(False)
    assert panel.collected()["theme"]["texture"] is False
    panel.texture_check.setChecked(True)
    panel.apply_btn.click()
    assert len(edits) == 1
    edits[0].do(path)
    panel.reload()
    assert pj.load(path).theme.style == "retro-poster" and panel.style_name == "retro-poster"

    target = panel.save_style("house", "House")
    assert target == st.project_dir(tmp_path) / "house.json" and target.is_file()
    assert panel.style_name == "house"
    assert panel.collected()["theme"]["colors"] == {}  # the new style holds everything
    house = st.get("house", tmp_path)
    assert house.colors["accent"] == "#123456" and house.texture == retro.texture

    outside = tmp_path / "elsewhere" / "neon.json"
    st.write_file(outside, style_doc("neon", title="Neon", colors={"accent": "#00FFAA"}))
    assert panel.import_style(outside) == st.project_dir(tmp_path) / "neon.json"
    assert panel.style_box.currentData() == "neon"
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    assert panel.import_style(bad) is None and "⚠" in panel.style_info.text()

    panel.style_box.setCurrentIndex(0)
    panel.use_style_btn.click()
    theme = panel.collected()["theme"]
    assert "style" not in theme and theme["colors"]["accent"] == pj.DEFAULT_COLORS["accent"]


def test_style_gallery_example_renders_in_every_style(tmp_path, monkeypatch):
    from manim_stage.runner import run_capture

    file = Path(__file__).resolve().parent.parent / "examples" / "styles" / "style_gallery.py"
    backgrounds = set()
    for name in ("retro-poster", "chalkboard"):
        monkeypatch.setenv("MANIM_STAGE_STYLE", name)
        r = run_capture(
            file, "StyleGallery", fps=5, width=160, height=90, cache_dir=tmp_path / name
        )
        assert not r.timeline.warnings and r.frames
        from PIL import Image

        backgrounds.add(Image.open(r.frames[0]).convert("RGB").getpixel((80, 60)))
    assert len(backgrounds) == 2  # the same code, two looks
