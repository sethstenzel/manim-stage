"""One scene, any look: switch the style, not the code.

Everything here is drawn from the project theme (``project.theme()``) and the style kit
(``manim_stage.styles.kit``): colours by role name, text by font role, flat two-tone
shapes, and the style's texture, which ``StageScene`` lays over every frame. Change
``"style"`` in ``.manim-stage/project.json`` (or the Studio's Project panel, or
``manim-stage style use blueprint``) and the same code renders in another style.

    manim-stage studio style_gallery.py StyleGallery
    manim-stage style list
    MANIM_STAGE_STYLE=chalkboard manim -ql style_gallery.py StyleGallery
"""

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    FadeIn,
    GrowFromEdge,
    Rectangle,
    RoundedRectangle,
    Triangle,
    VGroup,
    Write,
)

from manim_stage import StageScene, project
from manim_stage.styles import kit


class StyleGallery(StageScene):
    def construct(self):
        theme = project.theme()
        name = theme.style or "no style (Manim defaults)"
        title = kit.layered_text("STYLE GALLERY", 64, colors=("ink", "error", "paper"))
        sub = kit.shadow_text(f"drawn with {name}", 40)
        VGroup(title, sub).arrange(DOWN, buff=0.2).to_edge(UP, buff=0.45)

        shapes = VGroup(
            kit.rough(kit.flat(Circle(radius=0.75), "primary"), seed=1),
            kit.rough(
                kit.flat(RoundedRectangle(corner_radius=0.15, width=1.5, height=1.5), "secondary"),
                seed=2,
            ),  # fmt: skip
            kit.rough(kit.flat(Triangle().scale(0.95), "accent"), seed=3),
        ).arrange(RIGHT, buff=0.7)
        shaded = VGroup(*(VGroup(s, kit.shade(s)) for s in shapes))
        labels = VGroup(
            *(
                kit.text(word, 24, role="label", bold=True).next_to(s, DOWN, buff=0.2)
                for word, s in zip(("PRIMARY", "SECONDARY", "ACCENT"), shapes, strict=True)
            )
        )
        VGroup(shaded, labels).move_to(LEFT * 3 + DOWN * 0.7)

        values = (("success", 1.6), ("warning", 1.1), ("error", 2.1), ("muted", 0.7))
        bars = VGroup(
            *(kit.flat(Rectangle(width=0.55, height=h), role) for role, h in values)
        ).arrange(RIGHT, buff=0.22, aligned_edge=DOWN)
        note_text = kit.text("theme.success · error", 18, role="mono", color="ink")
        note = kit.card(note_text.width + 0.5, 0.62)
        note_text.move_to(note[0])
        chart = VGroup(bars, VGroup(note, note_text)).arrange(DOWN, buff=0.3)
        chart.move_to(RIGHT * 3.7 + DOWN * 0.7)
        stars = VGroup(
            kit.sparkle((5.9, 2.9, 0), 0.16, ring=True),
            kit.sparkle((-6.1, -3.2, 0), 0.12),
        )

        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), FadeIn(stars))
        self.play(*(FadeIn(s, scale=0.8) for s in shaded), FadeIn(labels))
        self.play(*(GrowFromEdge(b, DOWN) for b in bars), FadeIn(note), FadeIn(note_text))
        self.wait(1)
