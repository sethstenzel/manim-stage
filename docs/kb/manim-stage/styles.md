# Style templates

- **Status:** Available
- **Renderer:** Both (the texture layer is a normal mobject)
- **Since:** PR #44
- **Spec:** F07 · **ADRs:** ADR-0015 · **Source:** `src/manim_stage/styles/` (`__init__.py`, `kit.py`, `builtin/*.json`), `project.py`, `studio/ui/project_panel.py` · **Schema:** `docs/schemas/style.schema.json`
- **Motion Canvas origin:** none. Motion Canvas has project settings but no style templates; this is a manim-stage addition. **Built on:** the [project theme](project.md), Manim `Text` (font, slant, weight), and `Scene.add_foreground_mobjects` for the texture.

![The same StyleGallery scene in no style, retro-poster, pulp-comic, blueprint and chalkboard](../img/styles.png)

## What it is

A **style** is a reusable look in one JSON file. A project picks it by name, and every scene that draws with theme colours and font roles takes on that look. Changing the style changes how the scenes look without touching their code.

A style holds:
- **a palette:** the theme's colour names (`background`, `text`, `primary`, `accent`, `error`…) plus extra names its drawings use, such as `paper` and `ink`;
- **font roles:** `text`, `heading`, `label`, `script` and `mono`. Each role is a list of fonts to try in order, with an optional slant and weight, so the style renders on any machine;
- **a texture** (optional) laid over every frame, such as print grain;
- **defaults** (optional) for `code_style` (AnimatedCode), `code_font` and `tex_template`.

Built-in styles:

| Name | Look |
|---|---|
| `retro-poster` | Mid-century space-age screen print: charcoal, cream, dusty red, teal, ochre; slab-serif and brush-script lettering; print grain. Used by [DNS tunneling as a retro space poster](../tutorials/dns-tunneling-retro.md). |
| `pulp-comic` | 1950s newsprint comic: cream paper, deep-space blue, teal, marigold and red spot colours; display lettering and typewriter captions. |
| `blueprint` | Engineering drawing: Prussian-blue paper, white and pale-cyan linework, condensed labels. |
| `chalkboard` | Classroom slate: green-black board, chalk white, pastel chalk colours, handwritten lettering, dust. |

## Quick start

Pick a style, in any of these places:
- **Studio:** in the **Project** tab, choose it under **Style**, press **Use**, then **Apply**;
- **command line:** run `manim-stage style use retro-poster` in the project folder;
- **by hand:** add `"style"` to the theme in `.manim-stage/project.json`;
- **for one render:** set `MANIM_STAGE_STYLE=chalkboard`. This overrides the project's choice without changing any file.

Then draw with the theme and the kit:

```python
import json
from pathlib import Path

from manim import *
from manim_stage import StageScene, project
from manim_stage.styles import kit

Path(".manim-stage").mkdir(exist_ok=True)
Path(".manim-stage/project.json").write_text(json.dumps({
    "schema": "manim_stage.project", "version": 1,
    "theme": {"style": "retro-poster", "colors": {"accent": "#E0B060"}},  # one override
}))

class Poster(StageScene):
    def construct(self):
        theme = project.theme()
        title = kit.layered_text("THE SECRET TUNNEL", 60)        # heading font, 3 layers
        sub = kit.shadow_text("an adventure", 36)                 # script font, drop shadow
        ship = kit.rough(kit.flat(Circle(), "accent"))            # flat fill, hand-cut edge
        self.add(VGroup(title, sub, VGroup(ship, kit.shade(ship))).arrange(DOWN))
        print(theme.style, theme.accent, theme.font_for("heading") or "(default font)")

with tempconfig({"dry_run": True, "disable_caching": True}):
    scene = Poster()
    scene.render()
assert scene.stage_texture is not None   # the style's grain, over every frame
```

![Studio Project tab: the Style section with the retro-poster style chosen, its swatches, the texture switch, Import and Save as style, then the theme colours it supplies and the fonts each role resolves to](../img/styles-panel.png)

## How it works

**Where styles come from:** first match wins.
1. The project: `.manim-stage/styles/<name>.json`, kept in version control with the scenes.
2. The user: `MANIM_STAGE_STYLES`, or `~/.manim-stage/styles/`. Styles here are shared by all your projects.
3. Built in: `manim_stage/styles/builtin/`.

A project style with a built-in style's name replaces the built-in one for that project.

**How a style and the project combine:**
- **Colours:** `DEFAULT_COLORS`, then the style's palette, then the project's `colors`, key by key. With a style, the project file stores only the colours that differ from it, so a later change to the style file still reaches every project that uses it. Without a style, the file stores the full palette, as before.
- **Fonts:** `theme.font_for("heading")` returns the first *installed* font of that role, or `""` for Pango's default. `theme.text_kwargs(role)` gives `Text`'s `font`, `slant` and `weight`, plus `warn_missing_font=False`. A role the style lacks falls back to `text`. A project's `"fonts": {"mono": ["Fira Code"]}` overrides a single role. `StageScene` makes the `text` role the default font for `Text` and `MarkupText`, unless the theme sets `font`.
- **Texture:** a `StageScene` adds the style's texture as a foreground layer, `self.stage_texture`, so it stays above everything:
  - `"grain"` is light and dark specks (`density`, `light`, `dark`, `light_color`, `dark_color`, `size`, `seed`);
  - `"halftone"` is Ben-Day dots;
  - to turn it off, set `"texture": false` in the project theme, untick **Style texture** in the Studio, or set `use_style_texture = False` on the scene class;
  - each tone is **one** mobject, however many specks it has.
- **Code and TeX:** the style's `code_style`, `code_font` and `tex_template` apply unless the project sets its own.
- **Re-rendering:** project styles are read like any other file, so editing one re-renders the Studio preview and invalidates cached frames. `MANIM_STAGE_STYLE` is part of the frame-cache key.

**The kit** (`manim_stage.styles.kit`) is plain Manim mobjects that read the current style:

| Helper | Draws |
|---|---|
| `text(s, size, role=, color=, bold=)` | `Text` in a font role |
| `layered_text(s, size, colors=("ink", "error", "paper"), depth=)` | Poster lettering on offset shadow layers |
| `shadow_text(s, size, role="script", color=, shadow=)` | Text with a hard drop shadow |
| `flat(shape, color)`, `shade(shape, side=RIGHT)`, `rough(m, amp, seed)` | Flat fill without an outline; two-tone shading on one side; a deterministic hand-cut wobble |
| `card(w, h)`, `sparkle(at, size, ring=)` | A rounded label card; a four-point star with an optional crosshair |
| `grain(...)`, `halftone(...)`, `texture_layer(theme)` | Textures, one mobject per tone |
| `pick_color(name)` | A theme colour by name. `ink` and `paper` fall back to `background` and `text` when a style has neither. |

**Making your own style:**
- **Studio:** set up the colours and fonts in the **Project** tab, then press **Save as style…**. That writes the theme, with its full palette, font roles, texture and code style, to `.manim-stage/styles/<name>.json` and switches the project to it. **Import…** copies a style file into the project.
- **Command line:** `manim-stage style save "House look"` does the same; add `--user` to save to your user folder for every project.
- **By hand:** copy a built-in file and edit it. The format is `docs/schemas/style.schema.json`.

```json
{
  "schema": "manim_stage.style", "version": 1, "name": "house-look",
  "title": "House look", "description": "Our lesson brand.",
  "colors": {"background": "#101820", "text": "#F2F2F2", "accent": "#FEE715", "ink": "#05090C", "paper": "#F2F2F2"},
  "fonts": {"heading": {"fonts": ["Montserrat", "Arial"], "weight": "BOLD"}, "mono": ["Fira Code", "Consolas"]},
  "texture": {"grain": {"density": 0.5}}
}
```

## Limitations and unsupported cases

- **Only scenes that use the theme change.** Hard-coded colours (`BLUE`) and fonts stay as written. Use theme names and font roles for anything that should follow the style.
- **Fonts are looked up, not shipped.** Each machine uses the first font in a role's list that it has installed. For one exact look everywhere, bundle an OFL font with Manim's `register_font`, and put its name first in the list.
- **The texture is fixed to the frame.** It doesn't follow a moving camera (`MovingCameraScene`), and `ThreeDScene` cameras don't keep it fixed in frame. Scenes that remove everything (`FadeOut(*self.mobjects)`) also remove it; exclude `self.stage_texture.get_family()`.
- **Style files aren't undoable.** **Save as style…** and **Import…** write files directly. Choosing and applying a style in the Project tab can be undone.
- **No style inheritance:** a style can't extend another one. Save a copy instead.

## Related

- [Project theme and variables](project.md): the theme a style feeds.
- [Studio editor](studio-editor.md): the Project tab.
- [Command line](cli.md#commands): `manim-stage style`.
- [DNS tunneling as a retro space poster](../tutorials/dns-tunneling-retro.md): a full explainer drawn with `retro-poster`.
- Example: [`examples/styles/`](../../../examples/styles/), a single scene that works in every style.
