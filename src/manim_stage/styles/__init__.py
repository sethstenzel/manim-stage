"""Visual style templates (ADR-0015).

A **style** is a reusable look for a project, kept in one JSON file:

- a **palette**: the theme's semantic colours (``primary``, ``accent``, ``background``…)
  plus any extra names the style's helpers use (``paper``, ``ink``…);
- **font roles**: ``text``, ``heading``, ``label``, ``script``, ``mono``, each a list of
  fonts to try in order, so a style renders on any machine;
- an optional **texture** laid over every frame (print grain);
- optional ``code_style``, ``code_font`` and ``tex_template`` defaults.

A project picks one with ``"style"`` in the theme of ``.manim-stage/project.json``. The
project's own ``colors`` (and fonts) then override the style's, key by key::

    {"schema": "manim_stage.project", "version": 1,
     "theme": {"style": "retro-poster", "colors": {"accent": "#E0B060"}}}

Styles are looked up, first match wins, in:

1. the project's ``.manim-stage/styles/<name>.json``;
2. the user's style folder: ``MANIM_STAGE_STYLES`` or ``~/.manim-stage/styles``;
3. the styles that ship with manim-stage (``builtin/``).

``MANIM_STAGE_STYLE=<name>`` overrides the project's choice for one render.
:mod:`manim_stage.styles.kit` has the drawing helpers (grain, hand-cut edges, two-tone
shading, layered lettering) that read the current style.
"""

from __future__ import annotations

import functools
import json
import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SCHEMA = "manim_stage.style"
VERSION = 1
BUILTIN_DIR = Path(__file__).resolve().parent / "builtin"
FONT_ROLES = ("text", "heading", "label", "script", "mono")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
_SLANTS = ("NORMAL", "ITALIC", "OBLIQUE")
_WEIGHTS = ("THIN", "ULTRALIGHT", "LIGHT", "BOOK", "NORMAL", "MEDIUM", "SEMIBOLD", "BOLD",
            "ULTRABOLD", "HEAVY", "ULTRAHEAVY")  # fmt: skip


class StyleError(ValueError):
    pass


@dataclass
class FontRole:
    """Fonts to try for one role, in order, plus the slant and weight to use."""

    fonts: list[str] = field(default_factory=list)
    slant: str = "NORMAL"
    weight: str = "NORMAL"

    @property
    def name(self) -> str:
        """The first installed font of :attr:`fonts` (``""`` = Pango's default)."""
        return first_installed(*self.fonts)

    def text_kwargs(self) -> dict[str, Any]:
        """Keyword arguments for ``Text``/``MarkupText`` that select this role."""
        return {
            "font": self.name,
            "slant": self.slant,
            "weight": self.weight,
            "warn_missing_font": False,
        }

    def to_json(self) -> Any:
        if self.slant == "NORMAL" and self.weight == "NORMAL":
            return list(self.fonts)
        d: dict[str, Any] = {"fonts": list(self.fonts)}
        if self.slant != "NORMAL":
            d["slant"] = self.slant
        if self.weight != "NORMAL":
            d["weight"] = self.weight
        return d


@dataclass
class Style:
    name: str
    title: str = ""
    description: str = ""
    colors: dict[str, str] = field(default_factory=dict)
    fonts: dict[str, FontRole] = field(default_factory=dict)
    texture: dict[str, Any] | None = None
    code_style: str | None = None
    code_font: str | None = None
    tex_template: str | None = None
    path: Path | None = None
    origin: str = "builtin"  # "project" | "user" | "builtin" | "file"

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"schema": SCHEMA, "version": VERSION, "name": self.name}
        if self.title:
            d["title"] = self.title
        if self.description:
            d["description"] = self.description
        d["colors"] = dict(self.colors)
        if self.fonts:
            d["fonts"] = {r: f.to_json() for r, f in self.fonts.items()}
        if self.texture:
            d["texture"] = self.texture
        for k in ("code_style", "code_font", "tex_template"):
            if getattr(self, k):
                d[k] = getattr(self, k)
        return d


# -- fonts ---------------------------------------------------------------------------------


@functools.lru_cache(maxsize=1)
def _installed() -> frozenset[str]:
    try:
        import manimpango

        return frozenset(manimpango.list_fonts())
    except Exception:  # no Pango: every role falls back to the default font
        return frozenset()


def first_installed(*names: str) -> str:
    """The first of ``names`` that is installed (``""`` = Pango's default font)."""
    fonts = _installed()
    return next((n for n in names if n in fonts), "")


# -- parsing -------------------------------------------------------------------------------


def _font_role(role: str, v: Any, where: str) -> FontRole:
    if isinstance(v, str):
        v = [v]
    if isinstance(v, list):
        v = {"fonts": v}
    if not isinstance(v, dict) or not all(isinstance(f, str) for f in v.get("fonts", [])):
        raise StyleError(f"{where}: font role {role!r} must be a list of font names")
    slant = str(v.get("slant", "NORMAL")).upper()
    weight = str(v.get("weight", "NORMAL")).upper()
    if slant not in _SLANTS:
        raise StyleError(f"{where}: font role {role!r}: slant must be one of {_SLANTS}")
    if weight not in _WEIGHTS:
        raise StyleError(f"{where}: font role {role!r}: unknown weight {weight!r}")
    return FontRole(list(v.get("fonts", [])), slant, weight)


def parse_fonts(d: dict[str, Any] | None, where: str = "fonts") -> dict[str, FontRole]:
    return {role: _font_role(role, v, where) for role, v in (d or {}).items()}


def from_dict(d: dict[str, Any], *, path: Path | None = None, origin: str = "file") -> Style:
    where = str(path) if path else "style"
    if d.get("schema") != SCHEMA or d.get("version") != VERSION:
        raise StyleError(f"{where}: not a manim-stage style file v{VERSION}")
    name = d.get("name") or (path.stem if path else "")
    if not NAME_RE.match(name or ""):
        raise StyleError(f"{where}: style name {name!r} must be lower-case letters, digits, - or _")
    colors = d.get("colors", {})
    for k, v in colors.items():
        if not re.match(r"^[a-z][a-z0-9_]*$", k) or not isinstance(v, str) or not COLOR_RE.match(v):
            raise StyleError(f"{where}: colour {k!r} must be a name and a #RRGGBB value")
    texture = d.get("texture")
    if texture is not None and not isinstance(texture, dict):
        raise StyleError(f"{where}: texture must be an object")
    return Style(
        name,
        d.get("title", ""),
        d.get("description", ""),
        dict(colors),
        parse_fonts(d.get("fonts"), where),
        texture,
        d.get("code_style"),
        d.get("code_font"),
        d.get("tex_template"),
        path,
        origin,
    )


def load_file(path: str | os.PathLike[str], origin: str = "file") -> Style:
    path = Path(path)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise StyleError(f"{path}: {e}") from e
    return from_dict(d, path=path, origin=origin)


def write_file(path: str | os.PathLike[str], style: Style | dict[str, Any]) -> Path:
    """Validate and atomically write a style file (a ``.bak`` keeps the old one)."""
    path = Path(path)
    d = style.to_dict() if isinstance(style, Style) else style
    from_dict(d, path=path)  # reject anything we couldn't read back
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".style-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    os.replace(tmp, path)
    return path


# -- lookup --------------------------------------------------------------------------------


def user_dir() -> Path:
    override = os.environ.get("MANIM_STAGE_STYLES")
    return Path(override) if override else Path.home() / ".manim-stage" / "styles"


def project_dir(project_root: str | os.PathLike[str]) -> Path:
    from ..cues import SIDECAR_DIR

    return Path(project_root) / SIDECAR_DIR / "styles"


def search_path(project_root: str | os.PathLike[str] | None = None) -> list[tuple[str, Path]]:
    dirs = [("project", project_dir(project_root))] if project_root is not None else []
    return [*dirs, ("user", user_dir()), ("builtin", BUILTIN_DIR)]


def available(project_root: str | os.PathLike[str] | None = None) -> dict[str, Style]:
    """Every style that can be used, by name (project styles shadow user and built-in ones).

    Unreadable files are skipped here; :func:`get` reports why."""
    found: dict[str, Style] = {}
    for origin, folder in search_path(project_root):
        if not folder.is_dir():
            continue
        for f in sorted(folder.glob("*.json")):
            if f.stem in found:
                continue
            try:
                found[f.stem] = load_file(f, origin)
            except StyleError:
                continue
    return dict(sorted(found.items(), key=lambda kv: (kv[1].origin != "builtin", kv[0])))


def find(name: str, project_root: str | os.PathLike[str] | None = None) -> Path | None:
    for _, folder in search_path(project_root):
        f = folder / f"{name}.json"
        if f.is_file():
            return f
    return None


def get(name: str, project_root: str | os.PathLike[str] | None = None) -> Style:
    """The style called ``name`` (see the module docstring for where it is looked up)."""
    if not NAME_RE.match(name):
        raise StyleError(f"bad style name {name!r}")
    for origin, folder in search_path(project_root):
        f = folder / f"{name}.json"
        if f.is_file():
            return load_file(f, origin)
    raise StyleError(f"unknown style {name!r}; available: {sorted(available(project_root))}")


def slug(title: str) -> str:
    """A style name from a title: ``"My Look!"`` → ``"my-look"``."""
    s = re.sub(r"[^a-z0-9_-]+", "-", title.strip().lower()).strip("-_")
    return s[:64] or "style"


def from_theme(theme: Any, name: str, *, title: str = "", description: str = "") -> Style:
    """A style that reproduces a project theme (``project.Theme``): its full palette,
    font roles, texture and code/TeX defaults. Used by "Save as style"."""
    fonts = dict(getattr(theme, "fonts", {}) or {})
    if theme.font and "text" not in fonts:
        fonts["text"] = FontRole([theme.font])
    return Style(
        name,
        title or name,
        description,
        dict(theme.colors),
        fonts,
        theme.texture or None,
        theme.code_style,
        theme.code_font,
        theme.tex_template,
    )
