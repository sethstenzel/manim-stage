# Getting started: a new project in the Studio

From an empty folder to a styled scene in the Studio editor. For installing, see [Installing and releasing](release.md); for opening scenes you already have, see the [migration guide](migration-guide.md).

There's no "new project" command or button. A **project** is a folder holding your scene `.py` files. Its settings folder, `.manim-stage/`, is created the first time you press **Apply** in the Studio's Project tab, or run `manim-stage style use`.

## 1. Make the project

- Create a folder anywhere, e.g. `C:\work\my-lesson\`.
- Add a scene file, `my_lesson.py`. Use theme colour names and font roles rather than fixed colours and fonts, so the [style](kb/manim-stage/styles.md) controls the look:

```python
from manim import *
from manim_stage import StageScene
from manim_stage.styles import kit

class MyLesson(StageScene):
    def construct(self):
        title = kit.layered_text("HELLO", 64)                  # heading font, layered
        sub = kit.shadow_text("a first scene", 36)             # script font
        dot = kit.rough(kit.flat(Circle(), "accent"))          # flat fill, hand-cut edge
        self.play(Write(VGroup(title, sub, dot).arrange(DOWN)))
        self.wait()
```

## 2. Open it in the Studio

- From the manim-stage checkout's environment, pointing at your file:

```bash
uv run --project C:\path\to\manim-stage manim-stage studio C:\work\my-lesson\my_lesson.py
```

- Replace `C:\path\to\manim-stage` with wherever you cloned manim-stage. If you installed it with pip, just run `manim-stage studio my_lesson.py`.
- Add the scene class name at the end if the file has more than one scene.
- To check fonts, FFmpeg and Qt first, run `manim-stage doctor` the same way.

## 3. Pick a style

- Open the **Project** dock. While the project has no settings yet, its note says `project.json (not created yet)`.
- Under **Style**, choose e.g. `retro-poster`. Check the swatches, press **Use**, then **Apply**.
    - Apply creates `C:\work\my-lesson\.manim-stage\project.json`, and the preview re-renders in the new look.
    - Undo works on it.
- The **texture** checkbox turns the grain on or off for this project.

## 4. Tweak and work

- Change any colour in the Project tab and press **Apply**. Only your changes are saved; the rest still comes from the style.
- Edit `my_lesson.py` in your code editor. The Studio re-renders each time you save.
- Use the [timeline](kb/manim-stage/timeline.md) to scrub and drag [cues](kb/manim-stage/cues.md); **Export…** renders the final video ([export](kb/manim-stage/export.md)).

## 5. Save your own look (optional)

- **Save as style…** saves the current theme as `.manim-stage\styles\<name>.json`, for this project only.
- To share a style across projects, run `manim-stage style save "House look" --user`, which writes it to `~\.manim-stage\styles\`.
- **Import…** copies in a style file from somewhere else.

## The same steps from the command line

Run these inside the project folder:

- `manim-stage style list`: every style available; `*` marks the one in use.
- `manim-stage style use blueprint`: switch styles. This also creates `.manim-stage\` if needed.
- `manim-stage style use none`: go back to no style.
- To try a style for one render without changing any file (PowerShell):

```powershell
$env:MANIM_STAGE_STYLE="chalkboard"; manim -ql my_lesson.py MyLesson
```

Run `Remove-Item Env:MANIM_STAGE_STYLE` afterwards, or later renders in that window keep using it. In bash: `MANIM_STAGE_STYLE=chalkboard manim -ql my_lesson.py MyLesson`.

## Working examples to copy

- [`examples/styles/`](../examples/styles/): one gallery scene that renders in every style.
- [`examples/dns_tunneling_retro/`](../examples/dns_tunneling_retro/): a full explainer built on the `retro-poster` style ([walkthrough](kb/tutorials/dns-tunneling-retro.md)).

## Related

- [Style templates](kb/manim-stage/styles.md): what a style holds, where styles are looked up, the drawing kit.
- [Studio editor](kb/manim-stage/studio-editor.md): every panel of the editor.
- [Project theme and variables](kb/manim-stage/project.md): the `project.json` file.
- [CLI](kb/manim-stage/cli.md): every `manim-stage` command.
