"""How a rogue DHCP server takes over a network: an animated explainer.

A conceptual diagram, not a tool. A laptop, a switch, the office router (which is
also the real DHCP server) and the internet; later an unknown device joins the switch.

1. **Normal DHCP:** the laptop has no address yet, so it broadcasts DISCOVER; the
   server OFFERs an address, the laptop REQUESTs it, the server ACKs. The lease also
   tells the laptop which gateway and DNS server to use.
2. **A rogue server answers first:** DISCOVER is a broadcast, so every DHCP server on
   the network hears it. The laptop takes the first offer, here the rogue's.
3. **What the bad lease does:** the rogue named itself as gateway and DNS server, so
   the laptop's traffic and lookups go through it (a man in the middle). Some attackers
   first use up the real server's address pool. A home router plugged in by mistake
   does the same thing by accident and causes an outage.
4. **Defenses:** DHCP snooping on switches (server replies only from trusted ports),
   port security / 802.1X, ARP inspection and IP source guard, monitoring.

Addresses are the RFC 5737 documentation range 192.0.2.0/24.

manim-stage features used: ``self.cue`` at each narration moment, sections (chapters
in the web player), a ``Signal`` for the real server's address pool,
``sequence``/``all_of`` for the offer race, and colours from ``.manim-stage/project.json``.

    manim-stage studio rogue_dhcp.py RogueDhcp
    manim-stage web rogue_dhcp.py RogueDhcp -q medium_quality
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
    FadeIn,
    FadeOut,
    FadeTransform,
    Indicate,
    Line,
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

POOL = 200


def node(name: str, detail: str, color: str, *, width: float = 3.0) -> VGroup:
    """A labelled box standing for one machine."""
    box = RoundedRectangle(
        corner_radius=0.12, width=width, height=1.15, color=color, fill_opacity=0.12
    )
    title = Text(name, font_size=20, weight="BOLD")
    sub = Text(detail, font_size=16, color=color)
    labels = VGroup(title, sub).arrange(DOWN, buff=0.12).move_to(box)
    return VGroup(box, labels)


def packet(label: str, color: str) -> VGroup:
    """A DHCP message drawn as a small opaque card."""
    text = Text(label, font_size=15, line_spacing=0.8)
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
    """One message in a fast flood, too small to label."""
    return RoundedRectangle(
        corner_radius=0.06, width=0.45, height=0.2, color=color, fill_opacity=0.9
    )


def inset(pkt: VGroup, frm, to, gap: float = 0.08):
    """The point near ``frm`` (on a box edge) where ``pkt`` can sit, heading to ``to``,
    without covering the box."""
    frm, to = np.array(frm, dtype=float), np.array(to, dtype=float)
    d = (to - frm) / np.linalg.norm(to - frm)
    return frm + d * (abs(d[0]) * pkt.width / 2 + abs(d[1]) * pkt.height / 2 + gap)


def path(*points) -> VMobject:
    """A polyline through ``points``, for ``MoveAlongPath``."""
    return VMobject().set_points_as_corners([np.array(p, dtype=float) for p in points])


class RogueDhcp(StageScene):
    def construct(self):
        theme = project.theme()
        ok, bad, info, muted = theme.success, theme.error, theme.accent, theme.muted

        title = Text("Rogue DHCP servers: who hands out your network settings?", font_size=30)
        title.to_edge(UP, buff=0.3)

        laptop = node("Laptop", "no address yet", theme.primary, width=2.2).move_to([-5.6, 0.3, 0])
        switch = node("Switch", "office LAN", muted, width=1.8).move_to([-1.3, 0.3, 0])
        router = node("Router + DHCP", "192.0.2.1", ok, width=3.0).move_to([2.9, 1.9, 0])
        inet = node("Internet", "web sites", theme.primary, width=1.5).move_to([6.15, 1.9, 0])
        rogue = node("Unknown device", "192.0.2.66", bad, width=3.0).move_to([2.9, -1.4, 0])

        links = VGroup(
            Line(laptop.get_right(), switch.get_left()),
            Line(switch.get_right(), router.get_left()),
            Line(router.get_right(), inet.get_left()),
        ).set_stroke(muted, 2)
        rogue_link = Line(switch.get_right(), rogue.get_left()).set_stroke(muted, 2)

        sw = switch.get_center()
        L, R, G = laptop.get_right(), router.get_left(), rogue.get_left()

        caption = [Text(" ", font_size=22).to_edge(DOWN, buff=0.35)]

        def say(text: str):
            """Swap the caption at the bottom of the frame."""
            old, new = caption[0], Text(text, font_size=22).to_edge(DOWN, buff=0.35)
            caption[0] = new
            return chain(FadeOut(old, run_time=0.25), FadeIn(new, run_time=0.35))

        def via_switch(pkt, frm, to):
            """A path from box edge ``frm``, through the switch, to box edge ``to``."""
            return path(inset(pkt, frm, sw), sw, inset(pkt, to, sw))

        def send(label: str, color: str, frm, to, run_time: float = 1.2):
            """Play a packet travelling from one box edge to another through the switch."""
            pkt = packet(label, color)
            route = via_switch(pkt, frm, to)
            pkt.move_to(route.get_start())
            self.play(FadeIn(pkt, scale=0.6), run_time=0.2)
            self.play(MoveAlongPath(pkt, route), run_time=run_time)
            return pkt

        def address(text: str, color: str):
            """Change the address shown under "Laptop"."""
            old = laptop[1][1]
            new = Text(text, font_size=16, color=color).move_to(old)
            laptop[1].submobjects[1] = new
            return FadeTransform(old, new)

        # The laptop's current settings, under it.
        lease_box = RoundedRectangle(
            corner_radius=0.1, width=3.0, height=1.75, color=muted, stroke_width=2
        ).move_to([-5.5, -1.75, 0])
        lease_head = Text("laptop's lease", font_size=16, color=muted)
        lease_head.next_to(lease_box, UP, buff=0.06).align_to(lease_box, LEFT).shift(RIGHT * 0.1)

        def lease(ip: str, gw: str, dns: str, color: str) -> VGroup:
            rows = VGroup(
                *(
                    VGroup(
                        Text(k, font_size=17, color=muted),
                        Text(v, font_size=17, color=c),
                    )
                    for k, v, c in (
                        ("address", ip, theme.text),
                        ("gateway", gw, color),
                        ("DNS", dns, color),
                        ("lease", "8 hours", theme.text),
                    )
                )
            )
            for r in rows:
                r[1].next_to(r[0].get_left(), RIGHT, buff=1.05)
            rows.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            return rows.move_to(lease_box).align_to(lease_box, LEFT).shift(RIGHT * 0.2)

        # The real server's address pool, driven by a Signal.
        used = Signal(37)
        pool_head = Text("address pool", font_size=16, color=muted)
        pool_head.next_to(router, DOWN, buff=0.2).align_to(router, LEFT)
        pool_bg = RoundedRectangle(
            corner_radius=0.05, width=3.0, height=0.2, color=muted, stroke_width=1.5
        ).next_to(pool_head, DOWN, buff=0.08, aligned_edge=LEFT)
        pool_bar = always_redraw(
            lambda: Rectangle(
                width=max(0.001, 3.0 * used() / POOL),
                height=0.2,
                color=ok if used() < POOL else bad,
                fill_opacity=0.8,
                stroke_width=0,
            ).move_to(pool_bg, aligned_edge=LEFT)
        )
        pool_count = always_redraw(
            lambda: Text(f"{int(used())} / {POOL} in use", font_size=16, color=theme.text).next_to(
                pool_head, RIGHT, buff=0.25
            )
        )
        pool = VGroup(pool_head, pool_bg)

        # ------------------------------------------------------------ 1: normal DHCP
        self.next_section("Normal DHCP")
        self.play(Write(title), run_time=1)
        self.play(
            sequence(0.15, *(FadeIn(m, shift=UP * 0.2) for m in (laptop, switch, router, inet))),
            Create(links),
            FadeIn(pool),
            FadeIn(pool_bar),
            FadeIn(pool_count),
        )
        self.play(say("A laptop joins the network. It has no address and doesn't know the router"))

        self.cue("discover")
        self.play(say("It broadcasts DISCOVER: is there a DHCP server out there?"))
        p = send("DISCOVER (broadcast)", info, L, R)
        self.play(FadeOut(p), Indicate(router[0], color=ok, scale_factor=1.05), run_time=0.5)
        self.play(say("The server OFFERs a free address, the laptop REQUESTs it, the server ACKs"))
        p = send("OFFER 192.0.2.50", ok, R, L)
        self.play(FadeOut(p), run_time=0.2)
        p = send("REQUEST 192.0.2.50", info, L, R, run_time=1.0)
        self.play(FadeOut(p), used.animate.set_value(38), run_time=0.3)
        p = send("ACK", ok, R, L, run_time=1.0)

        self.cue("lease")
        good = lease("192.0.2.50", "192.0.2.1", "192.0.2.53", ok)
        self.play(
            FadeOut(p),
            address("192.0.2.50", theme.primary),
            FadeIn(lease_box),
            FadeIn(lease_head),
            sequence(0.12, *(FadeIn(r, shift=RIGHT * 0.2) for r in good)),
            say("The lease also says which gateway and DNS server to trust"),
        )
        self.play(Circumscribe(VGroup(good[1], good[2]), color=ok), run_time=0.9)
        web = packet("to example.com", ok)
        route = path(
            inset(web, L, sw),
            sw,
            router.get_center(),
            inset(web, inet.get_left(), router.get_center()),
        )
        web.move_to(route.get_start())
        self.play(FadeIn(web, scale=0.6), run_time=0.2)
        self.play(
            MoveAlongPath(web, route),
            say("Its traffic goes out through the real router"),
            run_time=1.6,
        )
        self.play(FadeOut(web), run_time=0.3)

        # ------------------------------------------------------------ 2: the rogue answers first
        self.next_section("A rogue server answers first")
        self.cue("rogue_joins")
        self.play(
            FadeIn(rogue, shift=LEFT * 0.3),
            Create(rogue_link),
            say("Someone plugs in a device that also runs a DHCP server"),
        )
        why = Text(
            "an attacker's laptop, or a home\nrouter plugged in by mistake", font_size=16, color=bad
        )
        why.next_to(rogue, DOWN, buff=0.15)
        self.play(FadeIn(why))
        self.play(
            FadeOut(good),
            address("no address yet", theme.primary),
            say("Later, a laptop joins or reconnects, and broadcasts DISCOVER again"),
        )

        self.cue("race")
        disc = packet("DISCOVER (broadcast)", info)
        first = path(inset(disc, L, sw), sw)
        disc.move_to(first.get_start())
        self.play(FadeIn(disc, scale=0.6), run_time=0.2)
        self.play(MoveAlongPath(disc, first), run_time=0.7)
        to_r, to_g = disc.copy(), disc.copy()
        self.remove(disc)
        self.play(
            MoveAlongPath(to_r, path(sw, inset(to_r, R, sw))),
            MoveAlongPath(to_g, path(sw, inset(to_g, G, sw))),
            say("A broadcast reaches every port, so both servers hear it"),
            run_time=0.9,
        )
        self.play(FadeOut(to_r), FadeOut(to_g), run_time=0.2)

        fake_offer = packet("OFFER 192.0.2.150", bad)
        real_offer = packet("OFFER 192.0.2.51", ok)
        fake_route = via_switch(fake_offer, G, L)
        real_route = via_switch(real_offer, R, L)
        fake_offer.move_to(fake_route.get_start())
        real_offer.move_to(real_route.get_start())
        # Both reply; the rogue answers at once, the real server a moment later.
        real_stop = real_route.get_start() + (sw - real_route.get_start()) * 0.6
        self.play(
            say("Both reply. The laptop takes the first OFFER it gets: the rogue's"),
            FadeIn(fake_offer, scale=0.6),
            FadeIn(real_offer, scale=0.6),
            run_time=0.3,
        )
        self.play(
            all_of(
                MoveAlongPath(fake_offer, fake_route),
                real_offer.animate.move_to(real_stop),
            ),
            run_time=1.4,
        )
        late = Text("too late: ignored", font_size=16, color=muted).next_to(
            real_offer, UP, buff=0.1
        )
        self.play(real_offer.animate.set_opacity(0.3), FadeIn(late), run_time=0.5)
        self.play(FadeOut(real_offer), FadeOut(late), FadeOut(fake_offer), run_time=0.4)

        self.cue("rogue_ack")
        p = send("REQUEST 192.0.2.150", info, L, G, run_time=1.0)
        self.play(FadeOut(p), run_time=0.2)
        p = send("ACK", bad, G, L, run_time=1.0)
        evil = lease("192.0.2.150", "192.0.2.66", "192.0.2.66", bad)
        self.play(
            FadeOut(p),
            address("192.0.2.150", bad),
            sequence(0.12, *(FadeIn(r, shift=RIGHT * 0.2) for r in evil)),
            say("The rogue's lease names the rogue as gateway and DNS server"),
        )
        self.play(Circumscribe(VGroup(evil[1], evil[2]), color=bad), run_time=0.9)

        # ------------------------------------------------------------ 3: what the bad lease does
        self.next_section("What the bad lease does")
        self.cue("detour")
        self.play(FadeOut(why), say("Now everything the laptop sends goes to the rogue first"))
        web = packet("to example.com", info)
        route = path(
            inset(web, L, sw),
            sw,
            inset(web, G, sw),
            sw,
            router.get_center(),
            inset(web, inet.get_left(), router.get_center()),
        )
        web.move_to(route.get_start())
        eye = Text("reads, records, can change", font_size=16, color=bad).move_to(why)
        self.play(FadeIn(web, scale=0.6), run_time=0.2)
        self.play(MoveAlongPath(web, route), FadeIn(eye), run_time=3.0)
        self.play(FadeOut(web), run_time=0.3)

        q = send("DNS: example.com?", info, L, G, run_time=1.0)
        self.play(FadeOut(q), run_time=0.2)
        a = send("example.com = 192.0.2.66", bad, G, L, run_time=1.0)
        self.play(say("and its DNS answers can send the laptop anywhere"))
        self.play(FadeOut(a), run_time=0.4)

        self.cue("starvation")
        self.play(say("Some attackers first use up the real server's addresses with fake requests"))
        flood = [pill(bad).move_to(inset(pill(bad), R, sw)) for _ in range(12)]
        span = flood[0].get_center() - inset(pill(bad), G, sw)
        self.play(
            sequence(0.12, *(FadeIn(f, shift=span, run_time=0.6) for f in flood)),
            used.animate(run_time=2.4).set_value(POOL),
        )
        self.play(FadeOut(VGroup(*flood)), Indicate(pool_count, color=bad), run_time=0.6)
        self.play(
            say("Then only the rogue can answer. A home router plugged in by mistake: an outage")
        )
        self.wait(1.2)

        # ------------------------------------------------------------ 4: defenses
        self.next_section("Defenses")
        self.cue("snooping")
        self.play(
            FadeOut(evil),
            address("no address yet", theme.primary),
            FadeOut(eye),
            used.animate.set_value(38),
            say("DHCP snooping: the switch lets server replies in only from trusted ports"),
        )
        trusted_at = sw + (R - sw) * 0.42
        untrusted_at = sw + (G - sw) * 0.42
        trusted = Text("trusted port", font_size=16, color=ok).next_to(
            trusted_at, UP + LEFT, buff=0.1
        )
        untrusted = Text("untrusted port", font_size=16, color=bad).next_to(
            untrusted_at, UP + RIGHT, buff=0.1
        )
        marks = VGroup(
            RoundedRectangle(
                corner_radius=0.04, width=0.22, height=0.22, color=ok, fill_opacity=1
            ).move_to(trusted_at),
            RoundedRectangle(
                corner_radius=0.04, width=0.22, height=0.22, color=bad, fill_opacity=1
            ).move_to(untrusted_at),
        )
        self.play(FadeIn(marks, scale=0.5), FadeIn(trusted), FadeIn(untrusted))

        fake_offer = packet("OFFER 192.0.2.150", bad)
        fake_offer.move_to(inset(fake_offer, G, sw))
        blocked = inset(fake_offer, untrusted_at, G)
        self.play(FadeIn(fake_offer, scale=0.6), run_time=0.2)
        self.play(fake_offer.animate.move_to(blocked), run_time=0.8)
        x = Cross(fake_offer, stroke_color=bad, stroke_width=5)
        self.play(Create(x), run_time=0.4)
        self.play(FadeOut(fake_offer), FadeOut(x), run_time=0.4)
        p = send("OFFER 192.0.2.51", ok, R, L, run_time=1.1)
        self.play(FadeOut(p), run_time=0.2)
        safe = lease("192.0.2.51", "192.0.2.1", "192.0.2.53", ok)
        self.play(
            address("192.0.2.51", theme.primary),
            sequence(0.12, *(FadeIn(r, shift=RIGHT * 0.2) for r in safe)),
            say("The rogue's offers never arrive; the laptop gets the real settings"),
        )
        self.wait(0.8)

        self.cue("defenses")
        diagram = VGroup(
            laptop,
            switch,
            router,
            inet,
            rogue,
            links,
            rogue_link,
            pool,
            lease_box,
            lease_head,
            safe,
            marks,
            trusted,
            untrusted,
        )
        self.play(
            FadeOut(diagram),
            FadeOut(pool_bar),
            FadeOut(pool_count),
            say("Defenses work in layers"),
        )
        cards = [
            ("DHCP snooping", "switches drop server replies\nfrom untrusted ports"),
            ("Port security / 802.1X", "unknown devices don't get\na working port"),
            ("ARP inspection", "with IP source guard, uses the\nsnooping table to stop spoofing"),
            ("Watch for DHCP servers", "alert on any server\nthat shouldn't exist"),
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
        self.play(say("Only trusted ports hand out addresses. HTTPS still protects what you send"))
        self.wait(1.5)
