"""DNS tunneling, as a set of retro-futurist space posters.

The same story, cues and chapters as ``examples/dns_tunneling``, drawn in the style of
mid-century space-age posters and screen prints:

- a muted, worn palette (charcoal sky, cream, dusty red, faded teal, ochre) and print
  grain over everything;
- no black outlines: shapes are flat colour, shaded on one side, with slightly
  hand-cut, wobbly edges;
- slab-serif lettering stacked on offset shadow layers, with brush-script accents;
- nebula swirls, crosshair stars, crescent-lit planets, cracked ground, and rockets
  with exhaust plumes; the firewall is an energy pylon, the attacker's name server a
  flying saucer.

The look comes from the built-in ``retro-poster`` style (``"style": "retro-poster"`` in
``.manim-stage/project.json``): the palette, the font roles (``heading``, ``script``,
``label``, ``mono``, each a list of fallbacks, so it renders anywhere), and the print
grain that ``StageScene`` lays over every frame. The generic drawing helpers (``flat``,
``shade``, ``rough``, ``card``, ``sparkle``, layered lettering) come from
``manim_stage.styles.kit``; this file only draws the cast and the story.

It's a concept diagram, not a tool. Names use the reserved ``.example`` TLD (RFC 2606);
addresses are documentation ranges (RFC 5737). The encoded labels are illustrative.

    manim-stage studio dns_tunneling_retro.py DnsTunnelingRetro
    manim-stage web dns_tunneling_retro.py DnsTunnelingRetro -q medium_quality
"""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Circle,
    Create,
    DashedLine,
    Difference,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    FadeTransform,
    Indicate,
    Intersection,
    Line,
    ManimColor,
    MoveAlongPath,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    always_redraw,
    interpolate_color,
)

from manim_stage import Signal, StageScene, all_of, chain, project, sequence
from manim_stage.styles.kit import card, flat, layered_text, rough, shade, shadow_text, sparkle
from manim_stage.styles.kit import text as styled_text

NS_IP = "203.0.113.53"
FILE_BYTES = 2400
CHUNKS = [
    "mnxxg5dpnvsxe4zo.0001.t.example",
    "mnzxmcqkmfwgsy3f.0002.t.example",
    "ebwgs3tfmnswy3ds.0003.t.example",
]
L, R = -6.55, 6.7  # where message slips may travel
FIELD_X = 0.55  # the energy pylon (firewall)
ROW = 1.05  # y of the machines
LANE = 2.05  # y of the lane DNS messages travel in
GROUND = -2.95  # top of the ground strip
CAPTION_Y = -3.4


def th():
    return project.theme()


def mix(a, b, t: float) -> ManimColor:
    return interpolate_color(ManimColor(a), ManimColor(b), t)


def words(s: str, size: float, *, role: str = "text", color=None, bold=False, **kw) -> Text:
    """Text in one of the style's font roles: text, heading, label, script, mono."""
    return styled_text(s, size, role=role, color=color, bold=bold, **kw)


def headline(s: str, size: float, *, fill=None, mid=None, depth: float = 0.045) -> VGroup:
    """Slab-serif poster lettering on two offset shadow layers (dark, then a colour)."""
    return layered_text(s, size, colors=("ink", mid or "error", fill or "paper"), depth=depth)


def script(s: str, size: float, color=None) -> Text:
    """A brush-script accent with a soft dark shadow."""
    return shadow_text(s, size, color=color or "primary", offset=0.035)


# ------------------------------------------------------------------ the scenery
def planet(radius: float, color, at, *, ring_color=None) -> VGroup:
    """A planet lit from the upper left: a crescent of shadow, a few craters."""
    ball = flat(Circle(radius=radius), color).move_to([at[0], at[1], 0])
    dark = flat(
        Difference(ball, ball.copy().shift(radius * np.array([-0.35, 0.25, 0]))), th().ink, 0.35
    )
    craters = VGroup(
        *(
            flat(Circle(radius=radius * r), th().ink, 0.18).move_to(
                ball.get_center() + radius * np.array([x, y, 0])
            )
            for x, y, r in ((-0.3, 0.2, 0.18), (0.25, -0.35, 0.12), (0.1, 0.4, 0.09))
        )
    )
    group = VGroup(ball, craters, dark)
    if ring_color is not None:
        ring = Ellipse(width=radius * 3.4, height=radius * 0.8).move_to(ball).rotate(0.3)
        group.add(ring.set_stroke(ring_color, 2.5))
    return group


def swirl(points, color, width: float, opacity: float) -> VMobject:
    """A broad nebula band sweeping across the sky."""
    band = VMobject().set_points_smoothly([np.array([x, y, 0]) for x, y in points])
    return band.set_stroke(color, width, opacity)


def ground(x0: float, x1: float, top: float, bottom: float, color, *, seed: int = 2) -> VGroup:
    """Cracked ground with a rough horizon."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, 40)
    ys = top + 0.08 * np.sin(xs * 1.3) + rng.uniform(-0.04, 0.04, xs.size)
    outline = [[x0, bottom, 0], *([x, y, 0] for x, y in zip(xs, ys, strict=True)), [x1, bottom, 0]]
    land = flat(Polygon(*outline), color)
    cracks = VGroup()
    for _ in range(14):
        x, y = rng.uniform(x0 + 0.3, x1 - 0.3), rng.uniform(bottom + 0.1, top - 0.15)
        pts = [[x, y, 0]]
        for _ in range(3):
            x, y = x + rng.uniform(0.15, 0.4), y + rng.uniform(-0.08, 0.08)
            pts.append([x, min(y, top - 0.1), 0])
        cracks.add(VMobject().set_points_as_corners(pts).set_stroke(th().ink, 1.5, 0.35))
    rim = VMobject().set_points_as_corners(outline[1:-1]).set_stroke(mix(color, th().paper, 0.4), 2)
    return VGroup(land, cracks, rim)


# ------------------------------------------------------------------ the cast
def terminal(color) -> VGroup:
    """The laptop: a space-age terminal whose screen hides two red eyes (the malware)."""
    cab = rough(flat(RoundedRectangle(corner_radius=0.1, width=0.9, height=0.7), color), 0.012, 1)
    screen = flat(RoundedRectangle(corner_radius=0.08, width=0.62, height=0.42), th().ink).shift(
        UP * 0.05
    )
    eyes = VGroup(
        *(
            flat(Ellipse(width=0.13, height=0.07), th().error).move_to([dx, 0.07, 0])
            for dx in (-0.11, 0.11)
        )
    )
    deck = flat(
        Polygon([-0.5, -0.38, 0], [0.5, -0.38, 0], [0.42, -0.5, 0], [-0.42, -0.5, 0]),
        mix(color, th().paper, 0.3),
    )
    return VGroup(deck, cab, screen, eyes, shade(cab))


def mast(color) -> VGroup:
    """The resolver: a radio mast sending waves."""
    legs = VMobject().set_points_as_corners([[-0.28, -0.45, 0], [0, 0.28, 0], [0.28, -0.45, 0]])
    legs.set_stroke(th().paper, 4)
    braces = VGroup(
        Line([-0.18, -0.2, 0], [0.18, -0.2, 0]), Line([-0.09, 0.05, 0], [0.09, 0.05, 0])
    )
    braces.set_stroke(th().paper, 3)
    top = [0, 0.33, 0]
    ball = flat(Dot(top, radius=0.075), th().error)
    waves = VGroup(
        *(
            VMobject()
            .set_points_smoothly(
                [
                    np.array(top) + r * np.array([np.cos(a), np.sin(a), 0])
                    for a in np.linspace(s - 0.6, s + 0.6, 5)
                ]
            )
            .set_stroke(color, 3)
            for r in (0.2, 0.33)
            for s in (0, PI)
        )
    )
    return VGroup(legs, braces, waves, ball)


def saucer(color) -> VGroup:
    """The attacker's name server: a flying saucer."""
    dome = rough(flat(Ellipse(width=0.48, height=0.44), th().primary).move_to([0, 0.1, 0]), 0.01, 2)
    hull = rough(flat(Ellipse(width=1.05, height=0.3), color), 0.01, 3)
    lights = VGroup(
        *(flat(Dot([x, -0.01, 0], radius=0.035), th().accent) for x in (-0.3, -0.1, 0.1, 0.3))
    )
    return VGroup(dome, shade(dome), hull, lights, shade(hull))


def folder(color) -> VGroup:
    """The stolen file: a folder stamped TOP SECRET."""
    tab = flat(Polygon([-0.38, 0.2, 0], [-0.36, 0.3, 0], [-0.12, 0.3, 0], [-0.06, 0.2, 0]), color)
    body = rough(flat(Rectangle(width=0.76, height=0.5).move_to([0, -0.05, 0]), color), 0.008, 4)
    stamp = words("TOP SECRET", 11, role="label", color=th().error, bold=True)
    stamp.rotate(0.18).move_to(body)
    return VGroup(tab, body, shade(body, frac=0.3), stamp)


def rocket(color, trim, *, plume: bool = True) -> VGroup:
    """A finned 1950s rocket, pointing up, with an exhaust plume."""
    hull = flat(Ellipse(width=0.27, height=1.0), color)
    nose = flat(Intersection(hull, Rectangle(width=1, height=0.3).move_to([0, 0.42, 0])), trim)
    band = flat(Intersection(hull, Rectangle(width=1, height=0.07).move_to([0, -0.14, 0])), trim)
    window = flat(Circle(radius=0.055), th().ink).move_to([0, 0.12, 0])
    fins = VGroup(
        flat(Polygon([-0.1, -0.2, 0], [-0.27, -0.52, 0], [-0.07, -0.42, 0]), trim),
        flat(Polygon([0.1, -0.2, 0], [0.27, -0.52, 0], [0.07, -0.42, 0]), trim),
    )
    parts = VGroup(fins, hull, nose, band, window, shade(hull, frac=0.45))
    if plume:
        outer = flat(Polygon([-0.09, -0.48, 0], [0.09, -0.48, 0], [0.0, -1.2, 0]), th().accent)
        inner = flat(Polygon([-0.045, -0.48, 0], [0.045, -0.48, 0], [0.0, -0.85, 0]), th().paper)
        parts.add_to_back(VGroup(outer, inner))
    return parts


def node(name: str, detail: str, icon: VGroup) -> VGroup:
    """A machine: its picture, a condensed-caps title and a typewriter detail."""
    icon.scale(min(1.05 / icon.height, 1.2 / icon.width))
    title = words(name.upper(), 25, role="label", bold=True)
    sub = words(detail, 15, role="mono", color=th().muted, bold=True, line_spacing=0.8)
    labels = VGroup(title, sub).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
    return VGroup(icon, labels).arrange(RIGHT, buff=0.2)


def packet(label: str, color, font_size: float = 14) -> VGroup:
    """A DNS message: a cream tag with a coloured punch-hole, in typewriter type."""
    text = words(label, font_size, role="mono", color=th().ink, bold=True, line_spacing=0.8)
    tag = card(text.width + 0.5, text.height + 0.26)
    hole = flat(Circle(radius=0.07), color).move_to(tag[0].get_left() + RIGHT * 0.17)
    text.move_to(tag[0]).shift(RIGHT * 0.1)
    return VGroup(tag, hole, text)


def courier(color, heading=RIGHT) -> VGroup:
    """One more message in a fast stream: a little rocket."""
    r = rocket(th().paper, color).scale(0.6)
    return r.rotate(-PI / 2 if heading is RIGHT else PI / 2)


def balloon(text: str, at, tail_to) -> VGroup:
    """A cream speech balloon centred at ``at`` with its tail pointing at ``tail_to``."""
    at, tail_to = (np.array([*p[:2], 0], dtype=float) for p in (at, tail_to))
    t = words(text, 17, role="label", color=th().ink, bold=True, line_spacing=0.8).move_to(at)
    a, b = (t.width + 0.7) / 2, (t.height + 0.5) / 2
    oval = rough(flat(Ellipse(width=2 * a, height=2 * b).move_to(at), th().paper), 0.012, 5)
    theta = np.arctan2(*(tail_to - at)[1::-1])
    base = [
        at + 0.9 * np.array([a * np.cos(theta + d), b * np.sin(theta + d), 0])
        for d in (-0.22, 0.22)
    ]
    tail = flat(Polygon(base[0], tail_to, base[1]), th().paper)
    return VGroup(tail, oval, t)


def starburst(radius: float, color, *, spikes: int = 13, seed: int = 4) -> VMobject:
    """A jagged starburst for sound effects."""
    rng = np.random.default_rng(seed)
    pts = []
    for k in range(2 * spikes):
        r = radius * (1.0 if k % 2 == 0 else 0.62) * (1 + 0.14 * rng.uniform(-1, 1))
        a = k * PI / spikes
        pts.append([r * np.cos(a), 0.78 * r * np.sin(a), 0])
    return flat(Polygon(*pts), color)


def path(*points) -> VMobject:
    """A polyline through ``points``, for ``MoveAlongPath``."""
    return VMobject().set_points_as_corners([np.array(p, dtype=float) for p in points])


class DnsTunnelingRetro(StageScene):
    def sky(self) -> VGroup:
        """Nebula swirls, planets and stars behind everything."""
        t = th()
        haze = mix(t.background, t.secondary, 0.35)
        bands = VGroup(
            swirl([(-7, 1.8), (-3, 3.1), (1.5, 2.2), (5, 3.4), (7.2, 2.6)], haze, 70, 0.35),
            swirl([(-7, -1.2), (-2.5, 0.4), (2.5, -0.9), (7.2, 0.6)], haze, 55, 0.25),
            swirl(
                [(0.8, -2.4), (3.5, -1.3), (7.2, -2.2)], mix(t.background, t.error, 0.3), 40, 0.25
            ),
        )
        rng = np.random.default_rng(11)
        dots = VGroup(
            *(
                flat(
                    Dot([x, y, 0], radius=rng.uniform(0.012, 0.03)), t.paper, rng.uniform(0.4, 0.9)
                )
                for x, y in zip(rng.uniform(-6.8, 6.8, 70), rng.uniform(-2.8, 3.7, 70), strict=True)
            )
        )
        stars = VGroup(
            sparkle((2.35, -2.0), 0.17, t.paper, ring=True),
            sparkle((6.35, 0.1), 0.12, t.paper),
            sparkle((1.4, 2.65), 0.1, t.paper),
            sparkle((3.75, -2.5), 0.09, t.paper),
        )
        moons = VGroup(
            planet(0.32, t.error, (6.1, -2.1)),
            planet(0.14, t.accent, (6.4, -0.55)),
        )
        return VGroup(bands, dots, stars, moons)

    def cover(self) -> VGroup:
        """The cover poster: headline, script subtitle, a rocket launch, a saucer."""
        t = th()
        title = headline("THE SECRET TUNNEL", 70, depth=0.06).move_to([0, 2.65, 0])
        sub = script("a DNS tunneling adventure", 52).move_to([0.9, 1.65, 0]).rotate(0.04)
        issue = words("No. 53  ·  10¢", 18, role="label", color=t.paper, bold=True).move_to(
            [-5.7, 3.55, 0]
        )
        land = ground(-6.95, 6.95, -1.9, -3.9, t.accent, seed=5)
        far = flat(
            Polygon(
                [-6.95, -1.9, 0],
                [-5.2, -1.2, 0],
                [-4.2, -1.55, 0],
                [-3.4, -1.0, 0],
                [-2.2, -1.9, 0],
            ),
            mix(t.primary, t.background, 0.35),
        )
        far2 = flat(
            Polygon(
                [2.6, -1.9, 0], [3.8, -1.35, 0], [4.6, -1.6, 0], [5.6, -0.95, 0], [6.95, -1.9, 0]
            ),
            mix(t.primary, t.background, 0.5),
        )
        ship = rocket(t.paper, t.error).scale(2.4).rotate(-0.6).move_to([-1.6, -0.55, 0])
        trail = flat(
            Polygon(
                [-2.35, -1.55, 0],
                [-2.0, -1.3, 0],
                [-4.4, -3.0, 0],
                [-5.4, -3.2, 0],
                [-4.9, -2.6, 0],
            ),
            t.paper,
            0.55,
        )
        puff = VGroup(
            *(
                flat(Circle(radius=r), t.paper, 0.6).move_to([x, y, 0])
                for x, y, r in ((-5.0, -3.0, 0.45), (-4.3, -3.15, 0.35), (-5.7, -3.2, 0.3))
            )
        )
        ufo = saucer(t.error).scale(1.8).move_to([4.6, 0.6, 0]).rotate(0.12)
        big = planet(0.75, t.secondary, (-4.9, 0.6), ring_color=t.accent)
        return VGroup(
            VGroup(far, far2, land), big, VGroup(trail, puff, ship), ufo, title, sub, issue
        )

    def construct(self):
        t = th()
        ok, bad, info, muted = t.success, t.error, t.primary, t.muted
        frame = RoundedRectangle(corner_radius=0.12, width=13.9, height=7.7).set_stroke(t.paper, 3)
        sky = self.sky()

        caption = [Text(" ", font_size=20).move_to([0, CAPTION_Y, 0])]

        def say(text: str):
            """Swap the caption printed on the ground strip."""
            new = words(text.upper(), 24, role="label", color=t.ink, bold=True)
            if new.width > 12.4:
                new.scale_to_fit_width(12.4)
            old = caption[0]
            caption[0] = new.move_to([0, CAPTION_Y, 0])
            return chain(FadeOut(old, run_time=0.25), FadeIn(new, shift=UP * 0.1, run_time=0.35))

        def hop(label: str, color, x0: float, x1: float, run_time=0.9, size=14):
            """A message tag along the lane from ``x0`` to ``x1``, kept inside the frame."""
            pkt = packet(label, color, size)
            half = pkt.width / 2 + 0.05
            route = path(*([float(np.clip(x, L + half, R - half)), LANE, 0] for x in (x0, x1)))
            pkt.move_to(route.get_start())
            self.play(FadeIn(pkt, scale=0.6), run_time=0.2)
            self.play(MoveAlongPath(pkt, route), run_time=run_time)
            return pkt

        # --------------------------------------------------- 1: cover, then only DNS gets out
        self.next_section("Only DNS gets out")
        cover = self.cover()
        self.play(FadeIn(sky), FadeIn(frame), FadeIn(cover[0]), FadeIn(cover[1]), run_time=0.8)
        self.play(
            sequence(
                0.3,
                FadeIn(cover[4], shift=DOWN * 0.3),
                FadeIn(cover[5], shift=RIGHT * 0.4),
                FadeIn(cover[2], shift=UP * 0.8 + RIGHT * 0.5),
                FadeIn(cover[3], shift=LEFT * 0.6),
                FadeIn(cover[6]),
            )
        )
        self.wait(1.6)
        self.play(FadeOut(cover), run_time=0.6)

        title = VGroup(
            headline("DNS TUNNELING", 40),
            script("smuggling data through DNS", 36),
        ).arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        title.move_to([0, 3.32, 0])
        land = ground(-6.95, 6.95, GROUND, -3.9, t.accent)
        office = rough(
            flat(
                RoundedRectangle(corner_radius=0.25, width=FIELD_X - 0.3 + 6.65, height=5.55), t.sky
            ).move_to([(-6.65 + FIELD_X - 0.3) / 2, -0.05, 0]),
            0.015,
            6,
        )
        office_tag = script("the office network", 32, t.paper).move_to([-4.85, 2.48, 0])
        net_tag = script("out on the internet ...", 32, t.paper).move_to([5.0, 2.48, 0])

        # The energy pylon: three pieces, so the middle one can open for DNS.
        def pylon(y0, y1):
            col = flat(Rectangle(width=0.3, height=y1 - y0), t.warning).move_to(
                [FIELD_X, (y0 + y1) / 2, 0]
            )
            bands = VGroup(
                *(
                    flat(Rectangle(width=0.3, height=0.07), bad).move_to([FIELD_X, y, 0])
                    for y in np.arange(y0 + 0.2, y1 - 0.1, 0.35)
                )
            )
            glow = flat(Rectangle(width=0.75, height=y1 - y0), t.warning, 0.14).move_to(col)
            return VGroup(glow, col, bands, shade(col, frac=0.45))

        gap = 0.36
        low, mid, high = (
            pylon(GROUND, LANE - gap),
            pylon(LANE - gap, LANE + gap),
            pylon(LANE + gap, 2.85),
        )
        pylon_tag = (
            words("FIREWALL", 20, role="label", color=t.ink, bold=True)
            .rotate(PI / 2)
            .move_to([FIELD_X, -1.9, 0])
        )
        sign = VGroup(
            card(1.15, 0.36, ok), words("DNS ONLY", 15, role="label", color=t.ink, bold=True)
        )
        sign[1].move_to(sign[0])
        sign.next_to([FIELD_X, LANE - gap, 0], DOWN + RIGHT, buff=0.1)

        laptop = node("Laptop", "runs hidden\nmalware", terminal(info)).move_to([-4.85, ROW, 0])
        resolver = node("Office resolver", "internal DNS", mast(info)).move_to([-1.75, ROW, 0])
        ns = node("ns1.t.example", f"attacker's name\nserver {NS_IP}", saucer(bad)).move_to(
            [4.55, ROW, 0]
        )
        c2 = node("Attacker's server", "203.0.113.66", planet(0.3, bad, (0, 0), ring_color=t.paper))
        c2.move_to([4.4, -1.15, 0])

        links = VGroup(
            DashedLine(
                [laptop[0].get_x(), LANE, 0], [FIELD_X - 0.35, LANE, 0], color=muted, stroke_width=2
            ),
            DashedLine(
                [FIELD_X + 0.35, LANE, 0], [ns[0].get_x(), LANE, 0], color=muted, stroke_width=2
            ),
        )
        lx, rx, nx = laptop[0].get_x(), resolver[0].get_x(), ns[0].get_x()

        self.play(FadeIn(office), FadeIn(land), FadeIn(title, shift=DOWN * 0.2), run_time=0.8)
        self.play(
            sequence(
                0.15,
                *(
                    FadeIn(m, shift=UP * 0.2)
                    for m in (office_tag, laptop, resolver, VGroup(low, mid, high, pylon_tag))
                ),
            ),
            FadeIn(net_tag),
            FadeIn(ns, shift=LEFT * 0.4),
            FadeIn(c2, shift=LEFT * 0.4),
        )
        self.play(say("This office is guarded by a firewall: no direct connections out!"))

        self.cue("blocked")
        conn = packet("connect 203.0.113.66:443", info)
        stop_x = FIELD_X - conn.width / 2 - 0.25
        direct = path(laptop[0].get_bottom(), [lx, -0.55, 0], [stop_x, -0.55, 0])
        conn.move_to(direct.get_start())
        direct_line = direct.copy().set_stroke(muted, 2.5)
        self.play(Create(direct_line), FadeIn(conn, scale=0.6))
        self.play(MoveAlongPath(conn, direct), run_time=1.2)
        zap = VGroup(
            rough(starburst(1.05, t.accent), 0.02, 7),
            headline("ZZAP!", 38, fill=t.paper, mid=bad).rotate(-0.12),
        )
        zap.move_to([FIELD_X + 0.05, -0.55, 0])
        x = VGroup(
            Line(conn.get_corner(LEFT + UP), conn.get_corner(RIGHT + DOWN)),
            Line(conn.get_corner(LEFT + DOWN), conn.get_corner(RIGHT + UP)),
        ).set_stroke(bad, 6)
        curses = balloon("CURSES!\nBLOCKED!", (-2.7, -1.75), (-4.3, ROW - 0.55))
        self.play(
            FadeIn(zap, scale=0.3),
            Create(x),
            say("The malware tries to call home ... and is stopped cold!"),
        )
        self.play(FadeIn(curses, scale=0.7), run_time=0.5)
        self.wait(0.6)
        self.play(FadeOut(VGroup(conn, x, direct_line, zap, curses)), run_time=0.5)

        self.cue("dns_allowed")
        self.play(
            FadeOut(mid),
            FadeIn(sign, scale=0.7),
            Create(links),
            say("But DNS must work, so the resolver may send lookups out!"),
        )
        q = hop("A? www.example.com", t.accent, lx, rx)
        self.play(
            FadeOut(q), Indicate(resolver[0], color=t.accent, scale_factor=1.15), run_time=0.5
        )
        q = hop("A? www.example.com", t.accent, rx, nx, run_time=1.1)
        self.play(FadeOut(q), run_time=0.3)
        self.play(say("And whoever runs a domain's name server sees every lookup for its names!"))
        self.play(Indicate(ns[0], color=t.accent, scale_factor=1.25), run_time=0.9)

        # --------------------------------------------------- 2: data out in questions
        self.next_section("Data out in questions")
        self.cue("encode")
        doc = node("customers.csv", f"{FILE_BYTES:,} bytes", folder(t.accent)).move_to(
            [-5.15, -0.75, 0]
        )
        self.play(FadeIn(doc, shift=UP * 0.2), say("The malware seizes a secret file ..."))
        labels = VGroup(
            *(words(c, 13, role="mono", color=t.paper, bold=True) for c in CHUNKS),
            words("... 150 names in all", 13, role="mono", color=muted, bold=True),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        labels.next_to(doc, RIGHT, buff=0.3).align_to(doc, UP)
        room = FIELD_X - 0.45 - labels.get_left()[0]
        if labels.width > room:
            labels.scale_to_fit_width(room).align_to(doc, UP)
        self.play(
            say("... and hides each chunk of it inside a domain name!"),
            sequence(0.25, *(FadeIn(m, shift=RIGHT * 0.3) for m in labels)),
        )

        received = Signal(0)
        meter_head = words("REASSEMBLED", 18, role="label", bold=True)
        meter_head.next_to(ns, DOWN, buff=0.3).align_to(ns, LEFT)
        bar_bg = flat(Rectangle(width=3.9, height=0.24), t.ink, 0.6)
        bar_bg.next_to(meter_head, DOWN, buff=0.1, aligned_edge=LEFT)
        bar = always_redraw(
            lambda: flat(
                Rectangle(width=max(0.001, 3.9 * received() / FILE_BYTES), height=0.24), bad
            ).move_to(bar_bg, aligned_edge=LEFT)
        )
        count = always_redraw(
            lambda: words(
                f"{int(received()):,} / {FILE_BYTES:,} bytes", 14, role="mono", bold=True
            ).next_to(meter_head, RIGHT, buff=0.25)
        )
        self.play(FadeOut(c2), FadeIn(meter_head), FadeIn(bar_bg), FadeIn(bar), FadeIn(count))

        self.cue("exfiltrate")
        self.play(say("Each name is looked up. No cache has it, so out it goes!"))
        q = hop(f"A? {CHUNKS[0]}", t.accent, lx, rx)
        self.play(FadeOut(q), run_time=0.25)
        q = hop(f"A? {CHUNKS[0]}", t.accent, rx, nx, run_time=1.1)
        self.play(FadeOut(q), received.animate.set_value(16), run_time=0.4)
        self.play(say("The attacker's name server decodes the label and keeps the chunk!"))

        span = np.array([nx - lx, 0, 0])
        stream = [courier(info).move_to([nx, LANE, 0]) for _ in range(10)]
        whoosh = script("whoosh!", 44, t.accent).rotate(0.08).move_to([-1.2, 2.62, 0])
        self.play(
            say("Lookup after lookup, the whole file slips away!"),
            sequence(0.25, *(FadeIn(p, shift=span, run_time=0.9) for p in stream)),
            FadeIn(whoosh, scale=0.5, run_time=0.6),
            received.animate(run_time=3.2).set_value(FILE_BYTES),
        )
        self.play(FadeOut(VGroup(*stream, whoosh)), Indicate(count, color=t.accent), run_time=0.6)
        self.wait(0.4)

        # --------------------------------------------------- 3: commands back in answers
        self.next_section("Commands back in answers")
        self.cue("commands")
        self.play(
            FadeOut(VGroup(labels, doc)),
            say("Answers can carry data too: TXT records hold any text!"),
        )
        q = hop("TXT? poll.0042.t.example", t.accent, lx, rx)
        self.play(FadeOut(q), run_time=0.25)
        q = hop("TXT? poll.0042.t.example", t.accent, rx, nx, run_time=1.0)
        self.play(FadeOut(q), run_time=0.25)
        ans = hop('TXT "bglzdcbmawxlcw=="', bad, nx, rx, run_time=1.0)
        self.play(FadeOut(ans), run_time=0.25)
        ans = hop('TXT "bglzdcbmawxlcw=="', bad, rx, lx, run_time=0.9)
        cmd = (
            packet("decoded: list files", bad, 15)
            .next_to(laptop, DOWN, buff=0.3)
            .align_to(laptop, LEFT)
        )
        self.play(FadeTransform(ans, cmd), say("Decoded, the answer is a command to run!"))

        self.cue("polling")
        heh = balloon(
            "HEH, HEH ... A TWO-WAY LINE,\nMADE OF NOTHING BUT DNS!",
            (-2.35, -1.55),
            (-4.05, ROW - 0.6),
        )
        polls = [
            courier(info if i % 2 == 0 else bad, RIGHT if i % 2 == 0 else LEFT) for i in range(6)
        ]
        for i, p in enumerate(polls):
            p.move_to([nx if i % 2 == 0 else lx, LANE, 0])
        self.play(
            say("It polls every few seconds: results out, new orders in!"),
            sequence(
                0.35, *(FadeIn(p, shift=span if i % 2 == 0 else -span) for i, p in enumerate(polls))
            ),
            FadeIn(heh, scale=0.7),
        )
        self.play(FadeOut(VGroup(*polls)), run_time=0.3)
        self.wait(0.8)

        # --------------------------------------------------- 4: detection and defenses
        self.next_section("Detection and defenses")
        self.cue("detect")
        grain = self.stage_texture.get_family() if self.stage_texture else []
        keep = {sky, frame, title, land, caption[0], *grain}
        self.play(
            FadeOut(*(m for m in self.mobjects if m not in keep)),
            say("But the resolver keeps a log ..."),
        )
        log = [
            ("09:14:02", "A", "www.example.com", False),
            ("09:14:02", "A", "mnxxg5dpnvsxe4zo.0001.t.example", True),
            ("09:14:03", "AAAA", "mail.example.org", False),
            ("09:14:03", "A", "mnzxmcqkmfwgsy3f.0002.t.example", True),
            ("09:14:03", "A", "ebwgs3tfmnswy3ds.0003.t.example", True),
            ("09:14:05", "TXT", "poll.0043.t.example", True),
            ("09:14:06", "A", "cdn.example.net", False),
        ]
        rows = VGroup()
        for when, kind, name, bad_row in log:
            r = VGroup(
                words(when, 15, role="mono", color=muted, bold=True),
                words(kind, 15, role="mono", color=muted, bold=True),
                words(name, 15, role="mono", color=bad if bad_row else t.ink, bold=True),
            )
            r[1].next_to(r[0], RIGHT, buff=0.35)
            r[2].next_to(r[0], RIGHT, buff=1.4)
            rows.add(r)
        rows.arrange(DOWN, buff=0.17, aligned_edge=LEFT).move_to([0, 0.55, 0])
        strip = card(rows.width + 1.2, rows.height + 0.6, seed=3).move_to(rows)
        self.play(
            FadeIn(strip, shift=DOWN * 0.3),
            sequence(0.12, *(FadeIn(r, shift=DOWN * 0.08) for r in rows)),
        )
        rings = [
            rough(
                Ellipse(width=rows[i][2].width + 0.35, height=0.42)
                .move_to(rows[i][2])
                .rotate(0.03),
                0.01,
                i,
            ).set_stroke(bad, 3.5)
            for i in (1, 3, 4, 5)
        ]
        flags = VGroup(
            *(
                VGroup(
                    card(3.6, 0.42, t.accent, seed=i),
                    words(s, 17, role="label", color=t.ink, bold=True),
                )
                for i, s in enumerate(
                    (
                        "LONG, RANDOM-LOOKING LABELS",
                        "MANY UNIQUE NAMES, ONE DOMAIN",
                        "UNUSUAL RECORD TYPES (TXT)",
                    )
                )
            )
        ).arrange(RIGHT, buff=0.3)
        for f in flags:
            f[1].move_to(f[0])
        flags.next_to(strip, DOWN, buff=0.3)
        self.play(
            all_of(*(Create(r) for r in rings)),
            sequence(0.3, *(FadeIn(f, shift=UP * 0.1) for f in flags)),
            say("Tunnels stand out: odd names, one busy domain, TXT!"),
        )
        self.wait(1)

        self.cue("defenses")
        self.play(FadeOut(VGroup(strip, rows, flags, *rings)), say("How to seal the tunnel!"))
        cards = [
            ("ONE RESOLVER FOR EVERYONE", "Block direct port 53 and\nunapproved DNS over HTTPS."),
            ("LOG AND ANALYSE LOOKUPS", "Label length, randomness,\nvolume per domain, TXT use."),
            ("FILTER DOMAINS", "Block known-bad and newly\nregistered domains (RPZ)."),
            ("STOP THE MALWARE", "Endpoint protection; sensitive\ndata kept off laptops."),
        ]
        tiles = VGroup()
        for i, (head, body) in enumerate(cards):
            box = card(5.7, 1.9, seed=i + 10)
            head_t = words(head, 26, role="label", color=bad, bold=True)
            body_t = words(body, 18, color=t.ink, bold=True, line_spacing=0.9)
            VGroup(head_t, body_t).arrange(DOWN, buff=0.18).move_to(box[0])
            tiles.add(VGroup(box, head_t, body_t))
        tiles.arrange_in_grid(rows=2, cols=2, buff=(0.45, 0.38)).move_to([0, 0.15, 0])
        self.play(sequence(0.3, *(FadeIn(m, shift=UP * 0.2) for m in tiles)))
        self.wait(0.5)
        for tile in tiles:
            self.play(Indicate(tile[1], color=t.accent, scale_factor=1.06), run_time=0.6)

        end = VGroup(headline("THE END", 96, depth=0.07), script("... or is it?", 60, t.primary))
        end.arrange(DOWN, buff=0.1).move_to([0, 0.3, 0])
        end[1].shift(RIGHT * 1.8)
        self.play(
            FadeOut(tiles),
            FadeIn(end, scale=0.6),
            say("Leave no other way out, and watch the one that's left!"),
        )
        self.wait(1.5)
