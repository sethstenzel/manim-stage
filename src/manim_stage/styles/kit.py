"""Drawing helpers for styled scenes (ADR-0015).

Plain Manim mobjects that read the current style, so one scene can be re-skinned by
changing ``theme.style`` in ``.manim-stage/project.json``:

- :func:`pick_color`: a theme colour name or a colour;
- :func:`text`: ``Text`` in a style's font **role** (``text``, ``heading``, ``label``,
  ``script``, ``mono``), never warning about a missing font;
- :func:`layered_text`: poster lettering stacked on offset shadow layers;
- :func:`shadow_text`: text with a soft drop shadow (brush-script accents);
- :func:`flat`, :func:`shade`, :func:`rough`: flat colour, two-tone shading on one side,
  a hand-cut wobble on the outline;
- :func:`card`, :func:`sparkle`: a cream label and a four-point star;
- :func:`grain`, :func:`halftone`: print textures, each one mobject however many specks;
- :func:`texture_layer`: the texture a style asks for, over the whole frame (a
  ``StageScene`` adds it by itself; see ``StageScene.use_style_texture``).

Every helper takes ``theme=`` (a ``project.Theme``); without it, the theme of the scene
that calls it is used. Colours may be ``"#RRGGBB"`` or a theme colour name.
"""

from __future__ import annotations

from typing import Any

import numpy as np

__all__ = [
    "card",
    "pick_color",
    "flat",
    "grain",
    "halftone",
    "layered_text",
    "rough",
    "shade",
    "shadow_text",
    "sparkle",
    "text",
    "texture_layer",
]


def _theme(theme: Any = None) -> Any:
    if theme is not None:
        return theme
    from .. import project

    return project.theme()


#: Extra colour names the kit uses, and what stands in for them when a theme has none.
STAND_INS = {"ink": "background", "paper": "text"}


def pick_color(value: Any, theme: Any = None, fallback: str = "#000000") -> Any:
    """A colour: ``"#RRGGBB"``, a Manim colour, or a theme colour name (``"ink"``).

    ``ink`` (dark shading, shadows) and ``paper`` (cream labels) fall back to the
    theme's ``background`` and ``text`` when the style doesn't define them."""
    if value is None:
        return fallback
    if isinstance(value, str) and not value.startswith("#"):
        colors = _theme(theme).colors
        if value not in colors and value in STAND_INS:
            value = STAND_INS[value]
        return colors.get(value, fallback)
    return value


# -- lettering -----------------------------------------------------------------------------


def text(
    s: str,
    size: float = 32,
    *,
    role: str = "text",
    color: Any = None,
    theme: Any = None,
    bold: bool | None = None,
    **kw: Any,
) -> Any:
    """``Text`` in the font, slant and weight of a style's font ``role``.

    ``color`` defaults to the theme's ``text`` colour; ``bold=True`` forces bold."""
    from manim import Text

    th = _theme(theme)
    args = th.text_kwargs(role)
    if bold is not None:
        args["weight"] = "BOLD" if bold else "NORMAL"
    args.update(kw)
    return Text(s, font_size=size, color=pick_color(color or "text", th, "#FFFFFF"), **args)


def layered_text(
    s: str,
    size: float = 64,
    *,
    role: str = "heading",
    colors: tuple[Any, ...] | None = None,
    depth: float = 0.045,
    direction: Any = None,
    theme: Any = None,
    **kw: Any,
) -> Any:
    """Poster lettering on offset shadow layers.

    ``colors`` runs back to front, e.g. ``("ink", "error", "paper")``: the last is the
    face, the others are copies stepped ``depth`` further along ``direction`` (down-right).
    """
    from manim import DOWN, RIGHT, VGroup

    th = _theme(theme)
    colors = colors or ("ink", "error", "paper")
    step = depth * (RIGHT + DOWN if direction is None else np.asarray(direction, dtype=float))
    face = text(s, size, role=role, color=pick_color(colors[-1], th, "#FFFFFF"), theme=th, **kw)
    layers = [
        face.copy().set_color(pick_color(c, th)).shift((len(colors) - 1 - i) * step)
        for i, c in enumerate(colors[:-1])
    ]
    return VGroup(*layers, face)


def shadow_text(
    s: str,
    size: float = 40,
    *,
    role: str = "script",
    color: Any = "primary",
    shadow: Any = "ink",
    offset: float = 0.035,
    theme: Any = None,
    **kw: Any,
) -> Any:
    """Text with a hard drop shadow (``offset`` down-right), e.g. a brush-script accent."""
    from manim import DOWN, RIGHT, VGroup

    th = _theme(theme)
    face = text(s, size, role=role, color=color, theme=th, **kw)
    back = face.copy().set_color(pick_color(shadow, th)).shift(offset * (RIGHT + DOWN))
    return VGroup(back, face)


# -- shapes --------------------------------------------------------------------------------


def flat(shape: Any, color: Any, opacity: float = 1.0, *, theme: Any = None) -> Any:
    """Flat fill, no outline (the screen-print look)."""
    return shape.set_style(
        fill_color=pick_color(color, theme) if isinstance(color, str) else color,
        fill_opacity=opacity,
        stroke_width=0,
    )


def rough(m: Any, amp: float = 0.014, seed: float = 0.0) -> Any:
    """Wobble every outline of ``m`` a little, like a hand-cut stencil.

    Deterministic: the offset depends only on each point's position and ``seed``."""
    for sub in m.family_members_with_points():
        if len(sub.points) < 64:
            sub.insert_n_curves(16)
        p = sub.points
        k = seed * 1.7
        sub.points = p + amp * np.stack(
            [
                np.sin(9 * p[:, 1] + 5 * p[:, 0] + k),
                np.cos(8 * p[:, 0] - 6 * p[:, 1] + k),
                0 * p[:, 0],
            ],
            axis=1,
        )
    return m


def shade(
    shape: Any,
    side: Any = None,
    frac: float = 0.42,
    opacity: float = 0.32,
    *,
    color: Any = "ink",
    theme: Any = None,
) -> Any:
    """A dark overlay on one ``side`` (default RIGHT) of ``shape``: two-tone shading."""
    from manim import LEFT, RIGHT, Intersection, Rectangle

    side = RIGHT if side is None else side
    w, h = shape.width, shape.height
    if np.allclose(side, RIGHT) or np.allclose(side, LEFT):
        cut = Rectangle(width=w * frac + 0.05, height=h + 0.2)
    else:
        cut = Rectangle(width=w + 0.2, height=h * frac + 0.05)
    cut.move_to(shape.get_edge_center(side), aligned_edge=side).shift(side * 0.05)
    return flat(Intersection(shape, cut), pick_color(color, theme), opacity)


def card(
    width: float, height: float, color: Any = "paper", *, seed: float = 0.0, theme: Any = None
) -> Any:
    """A label card: rounded, hand-cut edge, a little darker on its right side."""
    from manim import RoundedRectangle, VGroup

    th = _theme(theme)
    base = rough(
        flat(
            RoundedRectangle(corner_radius=0.08, width=width, height=height),
            pick_color(color, th, "#FFFFFF"),
        ),
        0.01,
        seed,
    )
    return VGroup(base, shade(base, frac=0.12, opacity=0.14, theme=th))


def sparkle(
    at: Any, size: float, color: Any = "paper", *, ring: bool = False, theme: Any = None
) -> Any:
    """A four-point star at ``at``; ``ring`` adds a poster star's thin crosshair."""
    from manim import DOWN, LEFT, PI, RIGHT, UP, Circle, Line, Polygon, VGroup

    c_ = pick_color(color, theme, "#FFFFFF")
    pts = []
    for k in range(8):
        r = size if k % 2 == 0 else size * 0.22
        a = k * PI / 4 + PI / 2
        pts.append([at[0] + r * np.cos(a), at[1] + r * np.sin(a), 0])
    star = VGroup(flat(Polygon(*pts), c_))
    if ring:
        c = np.array([at[0], at[1], 0])
        star.add(Circle(radius=size * 0.75).move_to(c).set_stroke(c_, 1.2))
        star.add(Line(c + LEFT * size * 1.8, c + RIGHT * size * 1.8).set_stroke(c_, 1))
        star.add(Line(c + DOWN * size * 1.8, c + UP * size * 1.8).set_stroke(c_, 1))
    return star


# -- textures ------------------------------------------------------------------------------


def _dots(xs: Any, ys: Any, rs: Any, color: Any, opacity: float) -> Any:
    """Many circles as **one** mobject (one subpath each): thousands cost one mobject."""
    from manim import Circle, VMobject

    unit = Circle(radius=1).points
    m = VMobject(stroke_width=0, fill_color=color, fill_opacity=opacity)
    if len(xs):
        chunks = [unit * r + [x, y, 0] for x, y, r in zip(xs, ys, rs, strict=True)]
        m.set_points(np.concatenate(chunks))
    return m


def grain(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    *,
    n: int = 4500,
    light: float = 0.07,
    dark: float = 0.2,
    light_color: Any = "paper",
    dark_color: Any = "#000000",
    size: tuple[float, float] = (0.004, 0.013),
    seed: int = 7,
    theme: Any = None,
) -> Any:
    """Print grain over a rectangle: ``n`` light and ``n`` dark specks (two mobjects)."""
    from manim import VGroup

    th = _theme(theme)
    rng = np.random.default_rng(seed)
    out = VGroup()
    for c, opacity in ((light_color, light), (dark_color, dark)):
        xs, ys = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)
        rs = rng.uniform(size[0], size[1], n)
        if opacity > 0:
            out.add(_dots(xs, ys, rs, pick_color(c, th, "#FFFFFF"), opacity))
    return out


def halftone(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    color: Any = "ink",
    corner: Any = None,
    *,
    step: float = 0.2,
    rmax: float = 0.075,
    reach: float = 0.7,
    opacity: float = 1.0,
    theme: Any = None,
) -> Any:
    """Ben-Day dots on a staggered grid, largest at ``corner`` (default: top-left)."""
    corner = (x0, y1) if corner is None else corner
    span = np.hypot(x1 - x0, y1 - y0) * reach
    xs, ys, rs = [], [], []
    for j, y in enumerate(np.arange(y0 + step / 2, y1, step)):
        for x in np.arange(x0 + step / 2 + (step / 2 if j % 2 else 0), x1, step):
            r = rmax * (1 - np.hypot(x - corner[0], y - corner[1]) / span)
            if r > 0.012:
                xs.append(x), ys.append(y), rs.append(r)
    return _dots(xs, ys, rs, pick_color(color, theme), opacity)


def texture_layer(
    theme: Any = None, *, width: float | None = None, height: float | None = None
) -> Any:
    """The texture a style declares (``"texture"`` in its file), over the whole frame.

    ``{"grain": {"density": 1, "light": 0.07, "dark": 0.2, "light_color": "paper",
    "dark_color": "#000000", "size": [0.004, 0.013], "seed": 7}}`` gives print grain
    (``density`` 1 = 4500 specks of each tone on a 16:9 frame); ``{"halftone": {...}}``
    takes :func:`halftone`'s keywords. ``None`` if the style has no texture.
    """
    from manim import VGroup, config

    th = _theme(theme)
    spec = th.texture or {}
    if not spec:
        return None
    w = width or config.frame_width
    h = height or config.frame_height
    x0, x1, y0, y1 = -w / 2, w / 2, -h / 2, h / 2
    layer = VGroup()
    g = spec.get("grain")
    if g:
        g = {} if g is True else dict(g)
        n = int(4500 * float(g.pop("density", 1.0)) * (w * h) / (14.222 * 8.0))
        if "size" in g:
            g["size"] = tuple(g["size"])
        layer.add(grain(x0, x1, y0, y1, n=max(n, 0), theme=th, **g))
    ht = spec.get("halftone")
    if ht:
        ht = {} if ht is True else dict(ht)
        layer.add(halftone(x0, x1, y0, y1, ht.pop("color", "ink"), theme=th, **ht))
    return layer if len(layer) else None
