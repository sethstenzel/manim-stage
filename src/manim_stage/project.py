"""Project theme and variables (spec F07, backlog 3.2; ADR-0013).

Motion Canvas has project-wide variables. manim-stage puts them, plus a visual
**theme**, in ``.manim-stage/project.json`` next to ``cues.json``, and gives scenes a
Manim-style API::

    from manim_stage import project

    theme = project.theme()               # semantic colours, fonts, code style
    Square(color=theme.accent)
    speed = project.var("speed", 1.0, min=0.25, max=4, description="animation speed")

Change the accent colour or a variable in the Studio's Project panel (or the file):
every scene that uses them re-renders with the new value, without source edits.
Plain ``manim render`` reads the same file, so CLI, Studio and CI agree.

A :class:`~manim_stage.scene.StageScene` also applies the theme's ``background`` and
default ``font`` (for ``Text``/``MarkupText``) when it starts, and restores Manim's
defaults when it ends.

A theme can start from a reusable **style** (``"style": "retro-poster"``; see
:mod:`manim_stage.styles`): the style supplies the palette, font roles, texture and
code/TeX defaults, and the project's own values override them key by key.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .cues import SIDECAR_DIR, project_root

SCHEMA = "manim_stage.project"
VERSION = 1
FILE_NAME = "project.json"

DEFAULT_COLORS: dict[str, str] = {
    "primary": "#58C4DD",  # Manim BLUE
    "secondary": "#5CD0B3",  # TEAL
    "accent": "#FFFF00",  # YELLOW
    "highlight": "#F0AC5F",  # GOLD
    "success": "#83C167",  # GREEN
    "warning": "#FF862F",  # ORANGE
    "error": "#FC6255",  # RED
    "text": "#FFFFFF",
    "muted": "#888888",
    "background": "#000000",
}
VAR_TYPES = ("number", "integer", "boolean", "string", "color", "enum")


class ProjectError(ValueError):
    pass


_INHERITABLE = ("code_font", "code_style", "tex_template")


@dataclass
class Theme:
    colors: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_COLORS))
    font: str | None = None  # default font for Text / MarkupText
    code_font: str | None = None  # AnimatedCode font (None: bundled JetBrains Mono)
    code_style: str | None = None  # Pygments style for AnimatedCode (None: monokai)
    tex_template: str | None = None  # MathTex/Tex template name (typography.tex_templates)
    style: str | None = None  # the style template this theme starts from (styles.get)
    fonts: dict[str, Any] = field(default_factory=dict)  # role -> styles.FontRole
    texture: dict[str, Any] | None = None  # laid over every frame by StageScene
    # what the style (over DEFAULT_COLORS) supplies; to_dict() writes only the changes
    inherited: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    def font_role(self, role: str) -> Any:
        """The :class:`~manim_stage.styles.FontRole` for ``role`` (``text``, ``heading``,
        ``label``, ``script``, ``mono``…); a role the style lacks falls back to ``text``."""
        from .styles import FontRole

        if role == "text" and self.font:
            return FontRole([self.font])
        if role in self.fonts:
            return self.fonts[role]
        if role != "text":
            return self.font_role("text")
        return FontRole([])

    def font_for(self, role: str = "text") -> str:
        """The installed font to use for ``role`` (``""`` = Pango's default)."""
        return self.font_role(role).name

    def text_kwargs(self, role: str = "text") -> dict[str, Any]:
        """``Text(..., **theme.text_kwargs("heading"))``: font, slant and weight of a role."""
        return self.font_role(role).text_kwargs()

    def color(self, name: str) -> str:
        try:
            return self.colors[name]
        except KeyError:
            raise ProjectError(
                f"theme has no colour {name!r}; known: {sorted(self.colors)}"
            ) from None

    def __getattr__(self, name: str) -> str:
        colors = self.__dict__.get("colors", {})
        if name in colors:
            return colors[name]
        raise AttributeError(name)

    @property
    def background(self) -> str:
        return self.colors.get("background", DEFAULT_COLORS["background"])

    def to_dict(self) -> dict[str, Any]:
        """The theme as stored in project.json: with a style, only what differs from it."""
        inh = self.inherited
        d: dict[str, Any] = {}
        if self.style:
            d["style"] = self.style
            base = inh.get("colors", DEFAULT_COLORS)
            d["colors"] = {k: v for k, v in self.colors.items() if base.get(k) != v}
        else:
            d["colors"] = dict(self.colors)
        if self.font:
            d["font"] = self.font
        for k in _INHERITABLE:
            if getattr(self, k) and getattr(self, k) != inh.get(k):
                d[k] = getattr(self, k)
        style_fonts = inh.get("fonts", {})
        own = {r: f.to_json() for r, f in self.fonts.items() if style_fonts.get(r) != f}
        if own:
            d["fonts"] = own
        if self.texture != inh.get("texture"):
            d["texture"] = self.texture if self.texture else False
        return d


@dataclass
class Variable:
    name: str
    type: str
    value: Any = None
    default: Any = None
    min: float | None = None
    max: float | None = None
    options: list[Any] | None = None
    description: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d = {k: v for k, v in self.__dict__.items() if v is not None and k != "name"}
        return d


@dataclass
class Project:
    root: Path
    path: Path
    theme: Theme = field(default_factory=Theme)
    variables: dict[str, Variable] = field(default_factory=dict)
    settings: dict[str, Any] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)  # scenes, assets, … kept as-is

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"schema": SCHEMA, "version": VERSION}
        if self.settings:
            d["settings"] = self.settings
        d["theme"] = self.theme.to_dict()
        if self.variables:
            d["variables"] = {n: v.to_dict() for n, v in sorted(self.variables.items())}
        d.update(self.extra)
        return d


def project_file(anchor: str | os.PathLike[str] | None = None) -> Path:
    override = os.environ.get("MANIM_STAGE_PROJECT")
    if override:
        return Path(override)
    anchor = Path(anchor) if anchor else Path.cwd() / "__scene__.py"
    return project_root(anchor) / SIDECAR_DIR / FILE_NAME


def load(path: str | os.PathLike[str]) -> Project:
    path = Path(path)
    root = path.parent.parent
    if not path.exists():
        return Project(root, path)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ProjectError(f"{path} is not valid JSON: {e}") from e
    return from_dict(d, path)


def from_dict(d: dict[str, Any], path: str | os.PathLike[str]) -> Project:
    """A :class:`Project` from a project document (as stored at ``path``)."""
    path = Path(path)
    root = path.parent.parent
    if d.get("schema") != SCHEMA or d.get("version") != VERSION:
        raise ProjectError(f"{path}: not a manim-stage project file v{VERSION}")
    theme = parse_theme(d.get("theme", {}), root, where=str(path))
    variables = {}
    for name, v in d.get("variables", {}).items():
        if v.get("type") not in VAR_TYPES:
            raise ProjectError(f"variable {name!r}: unknown type {v.get('type')!r}")
        variables[name] = Variable(
            name, **{k: v.get(k) for k in Variable.__dataclass_fields__ if k != "name"}
        )
    extra = {
        k: v
        for k, v in d.items()
        if k not in ("schema", "version", "settings", "theme", "variables")
    }
    return Project(root, path, theme, variables, d.get("settings", {}), extra)


def style_base(style: str | None, root: str | os.PathLike[str] | None) -> dict[str, Any]:
    """What a theme inherits from ``style``: colours (over DEFAULT_COLORS), font roles,
    texture and code/TeX defaults. No style: Manim's defaults only."""
    if not style:
        return {"colors": dict(DEFAULT_COLORS), "fonts": {}, "texture": None}
    from . import styles

    try:
        st = styles.get(style, root)
    except styles.StyleError as e:
        raise ProjectError(str(e)) from None
    base: dict[str, Any] = {
        "colors": {**DEFAULT_COLORS, **st.colors},
        "fonts": dict(st.fonts),
        "texture": st.texture,
        "path": st.path,
    }
    for k in _INHERITABLE:
        base[k] = getattr(st, k)
    return base


def parse_theme(
    t: dict[str, Any],
    root: str | os.PathLike[str] | None,
    *,
    where: str = "theme",
    style: str | None = None,
) -> Theme:
    """A :class:`Theme` from project.json's ``theme`` object. ``style`` replaces the
    object's own style choice (as ``MANIM_STAGE_STYLE`` does)."""
    from .styles import StyleError, parse_fonts

    name = style or t.get("style") or None
    base = style_base(name, root)
    try:
        own_fonts = parse_fonts(t.get("fonts"), where)
    except StyleError as e:
        raise ProjectError(str(e)) from None
    texture = t.get("texture", base["texture"])
    return Theme(
        {**base["colors"], **t.get("colors", {})},
        t.get("font"),
        *(t.get(k) or base.get(k) for k in _INHERITABLE),
        name,
        {**base["fonts"], **own_fonts},
        texture or None,
        base,
    )


def save(project: Project) -> Path:
    """Atomic write with a ``.bak`` copy of the previous version."""
    path = project.path
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".project-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(project.to_dict(), indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)
    return path


def write_dict(path: str | os.PathLike[str], data: dict[str, Any]) -> Path:
    """Validate (by loading) and atomically write a project dict (used by the Studio)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".project-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    try:
        load(tmp)  # reject anything we couldn't read back
    except ProjectError:
        Path(tmp).unlink(missing_ok=True)
        raise
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    os.replace(tmp, path)
    return path


@dataclass
class ProjectEdit:
    """An undoable change to project.json (whole document before/after)."""

    before: dict[str, Any]
    after: dict[str, Any]
    label: str

    def do(self, path: Path) -> None:
        write_dict(path, self.after)

    def undo(self, path: Path) -> None:
        write_dict(path, self.before)


# -- the scene-facing API ------------------------------------------------------------------

_CACHE: dict[Path, tuple[float, Project]] = {}
USED: dict[str, Variable] = {}  # variables read during this process (reported to the Studio)


def _mtime(path: Path | None) -> float:
    try:
        return path.stat().st_mtime if path else -1.0
    except OSError:
        return -1.0


def current(anchor: str | os.PathLike[str] | None = None) -> Project:
    """The project of the scene being rendered (nearest ``.manim-stage/project.json``).

    ``MANIM_STAGE_STYLE=<name>`` replaces the project's style for this process."""
    path = project_file(anchor).resolve()
    override = os.environ.get("MANIM_STAGE_STYLE") or None
    cached = _CACHE.get(path)
    if cached is not None:
        sig, proj = cached
        if sig != (_mtime(path), override, _mtime(proj.theme.inherited.get("path"))):
            cached = None
    if cached is None:
        proj = load(path)
        if override:
            raw = proj.to_dict().get("theme", {})
            proj.theme = parse_theme(raw, proj.root, where=str(path), style=override)
        sig = (_mtime(path), override, _mtime(proj.theme.inherited.get("path")))
        cached = (sig, proj)
        _CACHE[path] = cached
    return cached[1]


def theme(anchor: str | os.PathLike[str] | None = None) -> Theme:
    return current(_caller_file(anchor)).theme


def var(
    name: str,
    default: Any,
    *,
    type: str | None = None,
    min: float | None = None,
    max: float | None = None,
    options: list[Any] | None = None,
    description: str | None = None,
    anchor: str | None = None,
) -> Any:
    """A project variable: its value from ``project.json`` if set, else ``default``.

    The type is inferred from ``default`` (number, integer, boolean, string, colour
    ``"#RRGGBB"``) or given (``"enum"`` with ``options``). Values are validated; an
    invalid stored value is an error naming the variable.
    """
    kind = type or _infer(default, options)
    if kind not in VAR_TYPES:
        raise ProjectError(f"variable {name!r}: unknown type {kind!r}")
    proj = current(_caller_file(anchor))
    stored = proj.variables.get(name)
    value = default if stored is None or stored.value is None else stored.value
    value = _validate(name, kind, value, min, max, options)
    USED[name] = Variable(name, kind, value, default, min, max, options, description)
    return value


def _infer(default: Any, options: list[Any] | None) -> str:
    if options is not None:
        return "enum"
    if isinstance(default, bool):
        return "boolean"
    if isinstance(default, int):
        return "integer"
    if isinstance(default, float):
        return "number"
    if isinstance(default, str) and default.startswith("#") and len(default) in (7, 9):
        return "color"
    return "string"


def _validate(
    name: str, kind: str, value: Any, lo: float | None, hi: float | None, options: list[Any] | None
) -> Any:
    def bad(msg: str) -> ProjectError:
        return ProjectError(f"variable {name!r}: {msg} (got {value!r})")

    if kind in ("number", "integer"):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise bad(f"expected a {kind}")
        if kind == "integer" and float(value) != int(value):
            raise bad("expected an integer")
        value = int(value) if kind == "integer" else float(value)
        if lo is not None and value < lo or hi is not None and value > hi:
            raise bad(f"must be between {lo} and {hi}")
    elif kind == "boolean" and not isinstance(value, bool):
        raise bad("expected true/false")
    elif kind == "color":
        import re

        if not isinstance(value, str) or not re.fullmatch(
            r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?", value
        ):
            raise bad("expected a colour like #58C4DD")
    elif kind == "enum" and value not in (options or []):
        raise bad(f"must be one of {options}")
    elif kind == "string" and not isinstance(value, str):
        raise bad("expected text")
    return value


def _caller_file(anchor: Any) -> Any:
    """Find the scene file that called us (for locating the project)."""
    if anchor:
        return anchor
    import inspect

    here = Path(__file__).resolve().parent
    frame = inspect.currentframe()
    try:
        while frame is not None:
            f = frame.f_code.co_filename
            if not f.startswith("<"):
                p = Path(f).resolve()
                if not p.is_relative_to(here) and "site-packages" not in p.parts:
                    return p
            frame = frame.f_back
    finally:
        del frame
    return None


def reset_cache() -> None:
    _CACHE.clear()
    USED.clear()


def apply_theme(scene: Any, th: Theme) -> Any:
    """Apply the theme's background and Text font to a scene; returns a restore function
    (StageScene calls it at tear_down so other scenes in the process are unaffected)."""
    from manim import MarkupText, MathTex, Tex, Text

    old_bg = None
    with contextlib.suppress(Exception):
        old_bg = scene.camera.background_color
        scene.camera.background_color = th.background
    font = th.font or (th.font_for("text") if "text" in th.fonts else None)
    if font:
        Text.set_default(font=font)
        MarkupText.set_default(font=font)
    if th.tex_template:
        from .typography import tex_template

        template = tex_template(th.tex_template)
        MathTex.set_default(tex_template=template)
        Tex.set_default(tex_template=template)

    def restore() -> None:
        if font:
            Text.set_default()
            MarkupText.set_default()
        if th.tex_template:
            MathTex.set_default()
            Tex.set_default()
        if old_bg is not None:
            with contextlib.suppress(Exception):
                scene.camera.background_color = old_bg

    return restore
