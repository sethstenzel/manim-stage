"""How DNS tunneling works: an animated explainer.

A conceptual diagram, not a tool. A laptop sits on an office network whose firewall
blocks direct connections out, but lets DNS through to the internal resolver, which
forwards lookups to the internet. Malware on the laptop abuses that:

1. **Only DNS gets out:** a direct connection is blocked; a DNS query isn't.
2. **Data out in questions:** a file is split into chunks, each encoded as a label of a
   name under a domain the attacker runs (``....t.example``). No resolver has those
   names cached, so every query is forwarded to the attacker's name server, which
   reassembles the file.
3. **Commands back in answers:** the attacker's server answers with TXT records that
   carry encoded commands; the laptop polls, and DNS becomes a two-way channel.
4. **Detection and defenses:** long random-looking names, many unique names under one
   domain, heavy TXT use; force all DNS through a filtering, logging resolver.

Names use the reserved ``.example`` TLD (RFC 2606); addresses are documentation ranges
(RFC 5737). The encoded labels are illustrative, not a working encoding of the file.

manim-stage features used: ``self.cue`` at each narration moment, sections (chapters
in the web player), a ``Signal`` for the bytes the attacker has received,
``sequence``/``all_of`` for the query stream, and colours from ``.manim-stage/project.json``.

    manim-stage studio dns_tunneling.py DnsTunneling
    manim-stage web dns_tunneling.py DnsTunneling -q medium_quality
"""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circumscribe,
    Create,
    Cross,
    DashedLine,
    DashedVMobject,
    FadeIn,
    FadeOut,
    FadeTransform,
    Indicate,
    ManimColor,
    MoveAlongPath,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    interpolate_color,
)

from manim_stage import Signal, StageScene, all_of, chain, project, sequence

NS_IP = "203.0.113.53"
LANE = 2.35  # y of the lane DNS messages travel in
FILE_BYTES = 2400
CHUNKS = [
    "mnxxg5dpnvsxe4zo.0001.t.example",
    "mnzxmcqkmfwgsy3f.0002.t.example",
    "ebwgs3tfmnswy3ds.0003.t.example",
]


def node(name: str, detail: str, color: str, *, width: float = 3.0) -> VGroup:
    """A labelled box standing for one machine."""
    box = RoundedRectangle(
        corner_radius=0.12, width=width, height=1.15, color=color, fill_opacity=0.12
    )
    title = Text(name, font_size=20, weight="BOLD")
    sub = Text(detail, font_size=16, color=color)
    labels = VGroup(title, sub).arrange(DOWN, buff=0.12).move_to(box)
    return VGroup(box, labels)


def packet(label: str, color: str, font_size: int = 15) -> VGroup:
    """A DNS message drawn as a small opaque card (``label`` may have two lines)."""
    text = Text(label, font_size=font_size, line_spacing=0.8)
    card = RoundedRectangle(
        corner_radius=0.06,
        width=text.width + 0.24,
        height=text.height + 0.2,
        color=color,
        fill_color=interpolate_color(
            ManimColor(project.theme().background), ManimColor(color), 0.3
        ),
        fill_opacity=1,
        stroke_width=2,
    )
    return VGroup(card, text.move_to(card))


def pill(color: str) -> RoundedRectangle:
    """One more query or answer in a fast stream, too small to label."""
    return RoundedRectangle(
        corner_radius=0.06, width=0.5, height=0.22, color=color, fill_opacity=0.9
    )


def path(*points) -> VMobject:
    """A polyline through ``points``, for ``MoveAlongPath``."""
    return VMobject().set_points_as_corners([np.array(p, dtype=float) for p in points])


class DnsTunneling(StageScene):
    def construct(self):
        theme = project.theme()
        ok, bad, info, muted = theme.success, theme.error, theme.accent, theme.muted

        title = Text("DNS tunneling: smuggling data through DNS", font_size=30)
        title.to_edge(UP, buff=0.3)

        # Office network (left), firewall (middle), internet (right).
        office = DashedVMobject(
            RoundedRectangle(corner_radius=0.2, width=7.0, height=4.6, color=muted),
            num_dashes=60,
        ).move_to([-3.45, 0.35, 0])
        office_tag = Text("office network", font_size=16, color=muted)
        office_tag.next_to(office, UP, buff=0.06).align_to(office, LEFT).shift(RIGHT * 0.15)
        net_tag = Text("internet", font_size=16, color=muted).move_to([4.6, 2.85, 0])

        laptop = node("Laptop", "runs hidden malware", theme.primary, width=2.6)
        laptop.move_to([-5.3, 1.45, 0])
        resolver = node("Office resolver", "internal DNS", theme.primary, width=2.6)
        resolver.move_to([-1.75, 1.45, 0])
        wall = Rectangle(width=0.32, height=4.6, color=theme.warning, fill_opacity=0.35)
        wall.move_to([0.55, 0.35, 0])
        wall_tag = Text("firewall", font_size=16, color=theme.warning)
        wall_tag.next_to(wall, UP, buff=0.06)
        gap = Rectangle(width=0.34, height=0.5, color=ok, fill_opacity=0.9, stroke_width=0)
        gap.move_to([0.55, LANE, 0])
        gap_tag = Text("DNS\nallowed", font_size=13, color=ok, line_spacing=0.8)
        gap_tag.next_to(gap, RIGHT, buff=0.1).shift(DOWN * 0.45)
        ns = node("ns1.t.example", f"attacker's name server {NS_IP}", bad, width=3.9)
        ns.move_to([4.6, 1.45, 0])
        c2 = node("Attacker's server", "203.0.113.66", bad, width=3.9).move_to([4.6, -0.8, 0])

        caption = [Text(" ", font_size=22).to_edge(DOWN, buff=0.35)]

        def say(text: str):
            """Swap the caption at the bottom of the frame."""
            old, new = caption[0], Text(text, font_size=22).to_edge(DOWN, buff=0.35)
            caption[0] = new
            return chain(FadeOut(old, run_time=0.25), FadeIn(new, run_time=0.35))

        # Messages ride in a lane just above the boxes: laptop → resolver → through the
        # firewall's DNS opening → name server.
        hop_lr = path([laptop.get_x(), LANE, 0], [resolver.get_x(), LANE, 0])
        hop_rn = path([resolver.get_x(), LANE, 0], [ns.get_x(), LANE, 0])
        links = DashedLine(
            [laptop.get_x(), LANE, 0], [ns.get_x(), LANE, 0], color=muted, stroke_width=1.5
        )

        def hop(label: str, color: str, route: VMobject, run_time: float = 0.9, size=15):
            """Play a packet along ``route``, then fade it out at the end."""
            pkt = packet(label, color, size).move_to(route.get_start())
            self.play(FadeIn(pkt, scale=0.6), run_time=0.2)
            self.play(MoveAlongPath(pkt, route), run_time=run_time)
            return pkt

        # --------------------------------------------------- 1: only DNS gets out
        self.next_section("Only DNS gets out")
        self.play(Write(title), run_time=1)
        self.play(
            sequence(
                0.15,
                *(
                    FadeIn(m, shift=UP * 0.2)
                    for m in (VGroup(office, office_tag), laptop, resolver, VGroup(wall, wall_tag))
                ),
            ),
            FadeIn(net_tag),
            FadeIn(ns),
            FadeIn(c2),
        )
        self.play(say("This office's firewall blocks direct connections to the internet"))

        self.cue("blocked")
        direct = path(laptop.get_bottom(), [-5.3, -0.8, 0], [wall.get_left()[0] - 0.05, -0.8, 0])
        conn = packet("connect 203.0.113.66:443", info).move_to(direct.get_start())
        direct_line = direct.copy().set_stroke(muted, 2)
        self.play(Create(direct_line), FadeIn(conn, scale=0.6))
        self.play(MoveAlongPath(conn, direct), run_time=1.2)
        x = Cross(conn, stroke_color=bad, stroke_width=5)
        self.play(Create(x), say("The malware can't reach its server directly: blocked"))
        self.play(FadeOut(conn), FadeOut(x), FadeOut(direct_line), run_time=0.5)

        self.cue("dns_allowed")
        self.play(
            FadeIn(gap),
            FadeIn(gap_tag),
            Create(links),
            say("But DNS must work, so the resolver may send lookups out"),
        )
        q = hop("A? www.example.com", info, hop_lr)
        self.play(FadeOut(q), Indicate(resolver[0], color=info, scale_factor=1.05), run_time=0.5)
        q = hop("A? www.example.com", info, hop_rn, run_time=1.1)
        self.play(FadeOut(q), run_time=0.3)
        self.play(say("Whoever runs a domain's name server sees every lookup for its names"))
        self.play(Circumscribe(ns, color=bad), run_time=0.9)

        # --------------------------------------------------- 2: data out in questions
        self.next_section("Data out in questions")
        self.cue("encode")
        doc = node("customers.csv", f"{FILE_BYTES:,} bytes", theme.secondary, width=2.6)
        doc.move_to([-5.3, -0.55, 0])
        self.play(FadeIn(doc, shift=UP * 0.2), say("The malware reads a file it wants to steal"))
        labels = VGroup(
            *(Text(c, font_size=15, color=info) for c in CHUNKS),
            Text("… 150 names in all", font_size=15, color=muted),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        labels.next_to(doc, RIGHT, buff=0.3).align_to(doc, UP)
        self.play(
            say("It encodes each chunk as letters and digits, and makes it part of a name"),
            sequence(0.25, *(FadeIn(t, shift=RIGHT * 0.3) for t in labels)),
        )

        received = Signal(0)
        meter_head = Text("reassembled", font_size=16, color=muted)
        meter_head.next_to(ns, DOWN, buff=0.25).align_to(ns, LEFT)
        bar_bg = RoundedRectangle(
            corner_radius=0.05, width=3.9, height=0.22, color=muted, stroke_width=1.5
        ).next_to(meter_head, DOWN, buff=0.1, aligned_edge=LEFT)
        bar = always_redraw(
            lambda: Rectangle(
                width=max(0.001, 3.9 * received() / FILE_BYTES),
                height=0.22,
                color=bad,
                fill_opacity=0.8,
                stroke_width=0,
            ).move_to(bar_bg, aligned_edge=LEFT)
        )
        count = always_redraw(
            lambda: Text(
                f"{int(received()):,} / {FILE_BYTES:,} bytes", font_size=16, color=theme.text
            ).next_to(meter_head, RIGHT, buff=0.25)
        )
        self.play(FadeOut(c2), FadeIn(meter_head), FadeIn(bar_bg), FadeIn(bar), FadeIn(count))

        self.cue("exfiltrate")
        self.play(say("Each name is looked up. No cache has it, so it's forwarded out"))
        first = CHUNKS[0]
        q = hop(f"A? {first}", info, hop_lr, size=13)
        self.play(FadeOut(q), run_time=0.25)
        q = hop(f"A? {first}", info, hop_rn, run_time=1.1, size=13)
        self.play(FadeOut(q), received.animate.set_value(16), run_time=0.4)
        self.play(say("The attacker's server decodes the label and keeps the chunk"))

        # The rest of the queries as small pills, each fading in on its way out.
        span = np.array([ns.get_x() - laptop.get_x(), 0, 0])
        stream = [pill(info).move_to([ns.get_x(), LANE, 0]) for _ in range(10)]
        self.play(
            say("Queries stream out, a few bytes each, until the file is across"),
            sequence(0.25, *(FadeIn(p, shift=span, run_time=0.9) for p in stream)),
            received.animate(run_time=3.2).set_value(FILE_BYTES),
        )
        self.play(FadeOut(VGroup(*stream)), Indicate(count, color=bad), run_time=0.6)
        self.wait(0.4)

        # --------------------------------------------------- 3: commands back in answers
        self.next_section("Commands back in answers")
        self.cue("commands")
        self.play(
            FadeOut(VGroup(labels, doc)),
            say("Answers can carry data too: TXT records hold arbitrary text"),
        )
        poll_lr, poll_rn = hop_lr, hop_rn
        q = hop("TXT? poll.0042.t.example", info, poll_lr, size=14)
        self.play(FadeOut(q), run_time=0.25)
        q = hop("TXT? poll.0042.t.example", info, poll_rn, run_time=1.0, size=14)
        self.play(FadeOut(q), run_time=0.25)
        ans = hop('TXT "bglzdcbmawxlcw=="', bad, poll_rn.copy().reverse_points(), run_time=1.0)
        self.play(FadeOut(ans), run_time=0.25)
        ans = hop('TXT "bglzdcbmawxlcw=="', bad, poll_lr.copy().reverse_points(), run_time=0.9)
        cmd = packet("decoded: list files", bad).next_to(laptop, DOWN, buff=0.3)
        self.play(FadeTransform(ans, cmd), say("The malware decodes the answer: a command to run"))

        self.cue("polling")
        two_way = Text("a two-way channel, made only of DNS lookups", font_size=19, color=bad)
        two_way.move_to([-3.45, -1.45, 0])
        # Questions go out (accent), answers come back (red), in turn.
        polls = [
            pill(c).move_to([ns.get_x() if c == info else laptop.get_x(), LANE, 0])
            for c in (info, bad) * 3
        ]
        self.play(
            say("It polls every few seconds, sending results out and fetching new commands"),
            sequence(
                0.35,
                *(FadeIn(p, shift=span if i % 2 == 0 else -span) for i, p in enumerate(polls)),
            ),
            FadeIn(two_way, shift=UP * 0.2),
        )
        self.play(FadeOut(VGroup(*polls)), run_time=0.3)
        self.wait(0.8)

        # --------------------------------------------------- 4: detection and defenses
        self.next_section("Detection and defenses")
        self.cue("detect")
        diagram = VGroup(
            office,
            office_tag,
            net_tag,
            laptop,
            resolver,
            wall,
            wall_tag,
            gap,
            gap_tag,
            ns,
            links,
            meter_head,
            bar_bg,
            cmd,
            two_way,
        )
        self.play(
            FadeOut(diagram), FadeOut(bar), FadeOut(count), say("What the resolver's log shows")
        )
        log = [
            ("09:14:02", "A", "www.example.com", theme.text),
            ("09:14:02", "A", "mnxxg5dpnvsxe4zo.0001.t.example", bad),
            ("09:14:03", "AAAA", "mail.example.org", theme.text),
            ("09:14:03", "A", "mnzxmcqkmfwgsy3f.0002.t.example", bad),
            ("09:14:03", "A", "ebwgs3tfmnswy3ds.0003.t.example", bad),
            ("09:14:05", "TXT", "poll.0043.t.example", bad),
            ("09:14:06", "A", "cdn.example.net", theme.text),
        ]
        rows = VGroup()
        for t, kind, name, color in log:
            rows.add(
                VGroup(
                    Text(t, font_size=17, color=muted),
                    Text(kind, font_size=17, color=muted),
                    Text(name, font_size=17, color=color),
                )
            )
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.4)
            r[2].next_to(r[0], RIGHT, buff=1.4)
        rows.arrange(DOWN, buff=0.16, aligned_edge=LEFT).move_to([0, 0.6, 0])
        panel = RoundedRectangle(
            corner_radius=0.12, width=rows.width + 0.8, height=rows.height + 0.6, color=muted
        ).move_to(rows)
        self.play(FadeIn(panel), sequence(0.12, *(FadeIn(r, shift=UP * 0.1) for r in rows)))
        flags = (
            VGroup(
                Text("long, random-looking labels", font_size=17, color=info),
                Text("many unique names under one domain", font_size=17, color=info),
                Text("unusual record types (TXT)", font_size=17, color=info),
            )
            .arrange(RIGHT, buff=0.6)
            .next_to(panel, DOWN, buff=0.3)
        )
        self.play(
            all_of(*(Indicate(rows[i][2], color=info, scale_factor=1.04) for i in (1, 3, 4, 5))),
            sequence(0.3, *(FadeIn(f, shift=UP * 0.1) for f in flags)),
            say("Tunnels stand out: odd names, high volume to one domain, TXT"),
        )
        self.wait(1)

        self.cue("defenses")
        self.play(FadeOut(VGroup(panel, rows, flags)), say("Defenses work in layers"))
        cards = [
            ("One resolver for everyone", "block direct port 53 and\nunapproved DNS over HTTPS"),
            ("Log and analyse lookups", "label length, randomness,\nvolume per domain, TXT use"),
            ("Filter domains", "block known-bad and newly\nregistered domains (RPZ)"),
            ("Stop the malware", "endpoint protection;\nsensitive data kept off laptops"),
        ]
        tiles = VGroup()
        for head, body in cards:
            box = RoundedRectangle(
                corner_radius=0.12, width=5.6, height=1.9, color=ok, fill_opacity=0.08
            )
            text = VGroup(
                Text(head, font_size=24, weight="BOLD", color=ok),
                Text(body, font_size=19, line_spacing=0.9),
            ).arrange(DOWN, buff=0.18)
            tiles.add(VGroup(box, text.move_to(box)))
        tiles.arrange_in_grid(rows=2, cols=2, buff=(0.4, 0.35)).shift(DOWN * 0.15)
        self.play(sequence(0.3, *(FadeIn(t, shift=UP * 0.2) for t in tiles)))
        self.wait(0.5)
        for tile in tiles:
            self.play(Indicate(tile[0], color=info, scale_factor=1.03), run_time=0.6)
        self.play(say("Leave no other way out, and watch the one that's left"))
        self.wait(1.5)
