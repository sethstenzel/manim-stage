# Command line (`manim-stage`)

- **Status:** Available
- **Since:** PR #16
- **Spec:** F01 · **Backlog:** 1.6, MF.9 (doctor) · **ADRs:** ADR-0009 · **Source:** `src/manim_stage/cli.py`, `src/manim_stage/doctor.py`
- **Motion Canvas origin:** `npm run serve` (start the editor). **Built on:** Manim's CLI conventions: quality presets, `manim render` for output. Manim has no plugin subcommands, so manim-stage has its own entry point (ADR-0009).

## What it is

`manim-stage` opens the Studio editor and gives headless access to what it knows about a scene. It never replaces `manim render`, which you keep using for final output (the Studio's [export](export.md) runs it for you).

## Quick start

```bash
manim-stage studio lesson.py              # editor on the first Scene in lesson.py
manim-stage studio lesson.py Intro -q medium_quality --workers 4
manim-stage scenes lesson.py              # Scene classes, their line and Manim base class
manim-stage timeline lesson.py Intro      # every play/wait/section/sound with times and source line
manim-stage timeline lesson.py Intro --json > intro.timeline.json
manim-stage doctor                        # what this machine can render
manim-stage cache                         # preview cache size; --clear to empty it
manim-stage style list                    # style templates; use / save / show one
```

The same functions are callable from Python:

```python
from pathlib import Path

from manim_stage.cli import main

Path("cli_demo.py").write_text('''
from manim import *

class Hello(Scene):
    def construct(self):
        self.play(Write(Text("Hello")), run_time=0.5)
        self.next_section("outro")
        self.wait(0.3)
''')
assert main(["scenes", "cli_demo.py"]) == 0
assert main(["timeline", "cli_demo.py", "Hello"]) == 0
```

## Commands

| Command | What it does |
|---|---|
| `studio FILE [SCENE]` | Opens the [Studio editor](studio-editor.md). Options: `-q/--quality` (Manim preset, default `low_quality`), `--workers`, `--cache-dir`, `--no-watch`. Same as `python -m manim_stage.studio`. |
| `scenes FILE [--json]` | Lists the `Scene` subclasses defined in the file, in source order, with their line and nearest Manim base (`Scene`, `MovingCameraScene`, `ThreeDScene`, …). Imports the file in a child process. |
| `timeline FILE SCENE [--fps N] [--json]` | Shows the [event capture](event-capture.md) as a table, with nesting, times and source lines. `--json` prints the [timeline schema](../reference/data-formats.md) document. Doesn't draw frames. |
| `doctor [--json]` | Checks Python, the Manim build and required APIs, Cairo, Pango fonts (`Text`), LaTeX + dvisvgm (`Tex`/`MathTex`), FFmpeg/PyAV encoders for each export format, PySide6, preview audio output, and installed Manim plugins. Exits 1 if something essential fails. |
| `validate FILE [SCENE…]` | Checks the [named cues](cues.md) of every StageScene (or the ones named): each cue's reach time, default, target and override; errors (duplicates, negative waits) and orphaned overrides. Exits 1 on errors. |
| `bake FILE [SCENE…]` | Writes every resolved cue target into `.manim-stage/cues.json` and marks orphans as tombstones. Writes nothing if any scene fails. |
| `catalog [WORDS…] [--kind K] [--json]` | Searches (or dumps) the [catalog](library.md) of Manim features and manim-stage APIs. |
| `web FILE SCENE [-q Q] [--video V] [-o DIR] [--title T]` | Renders the scene (or uses `--video`) and builds a static [web player](web-player.md) with chapters and captions. |
| `plugins` | Lists [Studio plugins](plugins.md) (enabled, or disabled with the reason) and Manim plugins. |
| `assets FILE… [--json]` | Lists the [assets](assets.md) the scene files use (images, SVGs, sounds, narration files, audio clips, fonts), resolved like Manim does. Exits 1 if any are missing. |
| `compose SPEC.sequence.json [-q QUALITY]` | Renders each scene of a [sequence](transitions.md#quick-start-joining-scenes) with `manim render` and joins them with overlapping transitions (fade, slide, wipe); frame-exact, audio aligned. |
| `cache [--clear] [--cache-dir DIR]` | Shows the preview frame cache's size, or empties it. |
| `style list\|show\|use\|save [NAME] [-p DIR]` | [Style templates](styles.md) for the project that contains `DIR` (default: the current folder):<br>• `list` shows them, with `*` on the one in use;<br>• `show NAME` prints one (`--fonts` adds the fonts each role resolves to);<br>• `use NAME` sets it in `project.json` and drops overrides (`--keep-overrides` keeps them; `use none` removes the style);<br>• `save NAME` writes the current theme as a style (`--user` saves to your user folder, `--force` replaces one). |

`--version` prints the manim-stage version.

## Exit codes

`0` success · `1` the scene failed, or `doctor` found a failure · `2` bad usage, missing PySide6, or an unsupported Manim build.

## Limitations and unsupported cases

- `scenes` and `timeline` execute the file's Python, like `manim render` does. Use trusted files only.

## Related

- [Studio editor](studio-editor.md), [Export](export.md), [Scene runner](runner.md).
