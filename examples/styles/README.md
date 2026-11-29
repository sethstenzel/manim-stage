# Style gallery: one scene, any look

`style_gallery.py` draws only with theme colour names, font roles and `manim_stage.styles.kit` helpers. Change the project's style, and the same code renders in another look.

```bash
manim-stage style list                       # built-in, user and project styles (* = in use)
manim-stage style use blueprint              # writes "style" into .manim-stage/project.json
manim-stage studio style_gallery.py          # or pick a style in the Project tab and press Use
MANIM_STAGE_STYLE=chalkboard manim -ql style_gallery.py StyleGallery   # one render, no file change
manim-stage style save "House look"          # the current theme as .manim-stage/styles/house-look.json
```

Built-in styles: `retro-poster`, `pulp-comic`, `blueprint`, `chalkboard`.

Docs: [`docs/kb/manim-stage/styles.md`](../../docs/kb/manim-stage/styles.md).
