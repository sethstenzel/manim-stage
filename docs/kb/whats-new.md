# What's new

Newest first. One entry per feature PR or upstream sync. Each entry lists what is new, what changed and what was removed, with links to KB pages.

## 2026-11-30 — getting-started guide

- **New:** [Getting started](../getting-started.md): from an empty folder to a styled scene in the Studio. It covers the scene file, opening the Studio, picking a style in the Project tab, saving your own style, and the same steps on the command line.

## 2026-11-29 — style templates

- **New:** [style templates](manim-stage/styles.md): reusable looks you apply to a whole project.
  - **A style is one JSON file** with:
    - a palette;
    - font roles (`text`, `heading`, `label`, `script`, `mono`), each a list of fonts that falls back to what's installed;
    - an optional texture laid over every frame (print grain, halftone);
    - code and TeX defaults.
  - **Built in:** `retro-poster`, `pulp-comic`, `blueprint` and `chalkboard`.
  - **Project choice:** set `"style"` in `.manim-stage/project.json`. The project's own colours override the style's, and only those differences are saved.
  - **Your own styles:** add them to `.manim-stage/styles/` (per project) or `~/.manim-stage/styles/` (for every project).
- **New:** the Studio's **Project** tab has a **Style** section:
  - pick a style, see its swatches, then press **Use** and **Apply** (undoable);
  - **Style texture** turns the texture on or off;
  - **Save as style…** turns the current theme into a reusable style;
  - **Import…** copies a style file into the project.
- **New:** `manim-stage style list | show | use | save` on the command line, and `MANIM_STAGE_STYLE=<name>` to try a style for one render without changing any file.
- **New:** `manim_stage.styles.kit` drawing helpers that follow the style:
  - text in a font role;
  - layered poster lettering and drop-shadow text;
  - flat fills, two-tone shading and hand-cut edges;
  - cards, stars, grain and halftone.
- **New:** `StageScene` lays the style's texture over every frame (`self.stage_texture`). Opt out with `use_style_texture = False`.
- **New:** [`examples/dns_tunneling_retro/`](../../examples/dns_tunneling_retro/): the DNS tunneling explainer drawn as retro space posters, with the `retro-poster` style. Walkthrough: [DNS tunneling as a retro space poster](tutorials/dns-tunneling-retro.md).
- **New:** [`examples/styles/`](../../examples/styles/): one scene that renders in every style.
- **Changed:** `project.json` accepts `theme.style`, `theme.fonts` and `theme.texture` (schema updated; new `style.schema.json`). Projects without a style behave exactly as before.

## 2026-11-28 — DNS tunneling and rogue DHCP explainers

- **New:** [`examples/dns_tunneling/`](../../examples/dns_tunneling/): a graphical explainer of DNS tunneling (data hidden in query names, commands in TXT answers) and how it's detected. Walkthrough: [DNS tunneling explained](tutorials/dns-tunneling.md).
- **New:** [`examples/rogue_dhcp/`](../../examples/rogue_dhcp/): a graphical explainer of a rogue DHCP server winning the offer race, what the bad lease does, and DHCP snooping. Walkthrough: [Rogue DHCP servers explained](tutorials/rogue-dhcp.md).

## 2026-11-28 — feature lessons and a DNS spoofing explainer

- **New:** [feature lessons](tutorials/feature-lessons.md) in `examples/lessons/`: thirteen short lessons, one per main feature, each showing how to use the feature and how to animate with it:
  - signals, flow and tweening, `AnimatedCode`, cues, narration and sound, theme, inspector, transitions, camera, slides, demo parameters, text and formulas, an algorithm with traces;
  - most rebuild a Manim gallery example or a Motion Canvas guide's example; differences are listed;
  - one shared project theme; `lessons.sequence.json` joins four lessons with transitions.
- **New:** [Motion Canvas equivalents → guides as lessons](reference/motion-canvas-equivalents.md#motion-canvas-guides-as-lessons).
- **New:** [`examples/dns_spoofing/`](../../examples/dns_spoofing/): a 47-second graphical explainer of DNS cache poisoning in four chapters (normal lookup, cache poisoning, victim redirected, defenses), with eight cues, a `Signal`-driven TTL countdown and a project theme. Walkthrough: [DNS spoofing explained](tutorials/dns-spoofing.md).
- **Fixed:** the determinism scan no longer warns about a seeded `np.random.default_rng(n)`.

## 2026-11-27 — HTML docs site

- **New:** these docs are an HTML site, <https://sethstenzel.github.io/manim-stage/>. It includes the KB, the guides, the reports, `PORTING.md`, the changelog and the spec, with search and dark mode.
- **Rebuilt automatically:**
  - every PR builds the site strictly; broken links or anchors fail CI;
  - every push to `main` (feature, bug fix or release) redeploys it;
  - every GitHub Release attaches a zip of the site for that version.
- **Fixed:** release notes dropped the last line of the newest `CHANGELOG.md` section.
- Details: [ADR-0014](../architecture-decisions.md), [installing and releasing](../release.md#docs-site).

## 2026-11-27 — 0.1.0: performance, migration guide, packaging, M4 gate passed (backlog 4.4)

- **Faster:** preview runners PNG-encode on worker threads, overlapping drawing. The first full 1080p30 preview is 36% faster with one worker ([benchmarks](../benchmarks.md)).
- **New:** [migration guide](../migration-guide.md) for Manim and Motion Canvas users; [install and release](../release.md) docs; `CHANGELOG.md`.
- **Packaging:**
  - version 0.1.0;
  - CI smoke-installs the wheel on Windows, Linux and macOS;
  - a `release` workflow builds, tests and attaches the wheel and sdist to a GitHub Release when a version tag is pushed.
- **Gate:** `docs/m4-gate-report.md` — PASSED.

## 2026-11-27 — compatibility suite and third-party-style examples (backlog 4.4)

- **New:** [compatibility suite](reference/compatibility.md):
  - ten unmodified Manim scenes (geometry, text, graphing, updaters, composition, images, sections, moving camera, zoomed, 3D) are pixel-identical to `manim render` in the Studio preview;
  - opting into `StageMixin` changes no pixels.
- **New:** [`examples/third_party/`](../../examples/third_party/): BFS (trace, graph, queue), a damped pendulum (signals, demo parameters, theme) and an HTTP request (sequence diagram plus animated code).
- **Fixed:** `SequenceDiagram` placed messages wrongly after the diagram was scaled or moved.

## 2026-11-27 — Text and LaTeX helpers (backlog MF.10)

- **New:** [Text tab](manim-stage/text-latex.md):
  - a font picker that shows each font in its own face, with **Use as project font**;
  - a MathTex helper: coloured parts via `tex_to_color_map`, every `TexTemplateLibrary`/`TexFontTemplates` template, and a LaTeX preview.
- **New:** project theme `tex_template`, which `StageScene` applies to `MathTex`/`Tex`; also editable in the Project tab.
- **New:** `manim_stage.typography` (`fonts`, `tex_templates`, `mathtex_snippet`, `latex_status`).

## 2026-11-27 — camera-aware preview (backlog MF.8)

- **New:** [camera readout](manim-stage/camera.md):
  - the moved or zoomed frame centre and width, `ThreeDCamera` φ θ γ and zoom, and the `ZoomedScene` zoomed camera, per frame;
  - recorded inside cached PNGs.
- **Changed:** viewport clicks and inspector selection boxes now map through a moved camera frame.
- **Changed:** the renderer badge names the scene type and camera, and flags `renderer = opengl` exports.

## 2026-11-27 — Config and Sections tabs (backlog MF.6, MF.7)

- **New:** [Config tab](manim-stage/config.md):
  - edits `manim.cfg` `[CLI]` in the scene folder (undoable; other keys and sections kept);
  - a background change shows in the preview;
  - `manim.cfg` is now a preview dependency.
- **New:** [Sections tab](manim-stage/sections.md): jump to, loop and export Manim sections; **Export all** uses `--save_sections`.

## 2026-11-27 — Library tab and feature catalog (backlog MF.1, MF.4)

- **New:** [Library](manim-stage/library.md):
  - a catalog of everything `from manim import *` provides (144 mobjects, 74 animations, 47 rate functions, 89 colours, scene and camera types…) plus manim-stage APIs;
  - each entry has its signature, summary, docs link and a Copy Python snippet; rate functions show their curve.
- **New:** `manim-stage catalog` (search or `--json`).

## 2026-11-27 — demo parameters and web player (backlog 4.3)

- **New:** [`demo.param(...)`](manim-stage/demo-params.md) and the Studio **Demo** tab:
  - sliders, check boxes, lists and colours re-render the preview live;
  - exports use the defaults unless **Bake demo values** is ticked.
- **New:** [web player](manim-stage/web-player.md):
  - `manim-stage web` and an Export option build a static page with chapters (from sections), captions, poster and WebVTT files.
- **Example:** the gallery's `BubblePass` has a `size` demo parameter and three sections.

## 2026-11-27 — educational helpers (backlog 4.2)

- **New:** [`manim_stage.edu`](manim-stage/edu.md):
  - Mobjects: `Array` (with pointers), `LinkedList`, `Tree` (`from_heap`), `CallStack`, `SequenceDiagram`;
  - `tree_layout` for Manim's `Graph`, and `label_edges` for weights that follow edges;
  - traces: `trace_calls` records a trusted function's calls; `Trace.step` records algorithm steps; `play_trace` animates either.
- **Example:** `examples/algorithms/gallery.py` (four scenes).

## 2026-11-27 — Studio plugin SDK (backlog 4.1)

- **New:** [Studio plugins](manim-stage/plugins.md), API version 1:
  - registered as `manim_stage.plugins` entry points (or `MANIM_STAGE_PLUGINS` while developing);
  - hooks for timeline events on their own lane, dock panels, inspector rows, commands and post-export actions;
  - an API-version handshake. Failing plugins are disabled with the reason.
- **New:** a **Plugins** tab and `manim-stage plugins`; the sample plugin is `examples/plugins/stage_beats/`.

## 2026-11-27 — M3 gate passed: themed multi-scene lesson (backlog 3.6)

- **New:** `examples/lesson_series/` and the [tutorial](tutorials/multi-scene-lesson.md): three scenes using theme, variables, signals, flow helpers, an exposed property and a composed sequence.
- **Report:** `docs/m3-gate-report.md`. Exports are pixel-deterministic, and changing the project restyles every scene with no source edits.

## 2026-11-27 — assets, render presets, environment panel (backlog 3.5, MF.9)

- **New:** [`manim-stage assets`](manim-stage/assets.md) and the Studio **Assets** tab:
  - images, SVGs, sounds, narration files, audio clips and fonts, resolved the way Manim resolves them, with missing ones flagged;
  - **Add asset…**, which copies the file into `assets/<kind>/` and the Manim call to the clipboard;
  - the environment checks from `doctor`.
- **New:** export presets: 1080p30, 4K30, transparent MOV and GIF, via `-r`/`--fps`. Export checks assets first.

## 2026-11-27 — flow helpers and scene transitions (backlog 3.4)

- **New:** [flow helpers](manim-stage/transitions.md): `all_of`, `sequence` (exact second offsets), `chain`, `delay`, `loop` and `tween`. They are Motion Canvas's names for Manim groups.
- **New:** in-scene `enter`/`exit` (fade, slide, zoom).
- **New:** `manim-stage compose lesson.sequence.json` renders scenes and joins them with overlapping fade/slide/wipe transitions. It is frame-exact, with audio placed and cross-faded (schema `sequence.schema.json`).

## 2026-11-27 — inspector and exposed properties (backlog 3.3, MF.5)

- **New:** [Inspector](manim-stage/inspector.md): the Mobject tree at the playhead (Ctrl+I, or follow the playhead). Click in the viewport to pick an object, which is outlined; the panel shows its class, bounds, colours, opacity, z-index and updaters.
- **New:** `self.expose(mobject, name, *props)` makes properties editable, with Preview (temporary overrides), Save (`properties.json`, undoable), Discard and Copy as Python. Plain `manim render` reproduces saved edits.
- **New:** runner `--inspect-at`; `PreviewService.inspect_at()`; render `env=` for previews.
- **Fixed:** sidecars redirected through `MANIM_STAGE_*` environment variables are always part of the cache key.

## 2026-11-27 — project theme and variables (backlog 3.2)

- **New:** [`project.theme()` and `project.var()`](manim-stage/project.md), stored in `.manim-stage/project.json` and read by preview and `manim render` alike.
- **New:** StageScene applies the theme's background and Text font. AnimatedCode takes the theme's code style and font.
- **New:** a Studio **Project** panel with colour pickers, fonts, code style and typed editors for the variables a scene reads. Writes are validated, atomic and undoable.
- **Changed:** the runner reports the project variables a scene read. The `project.json` schema is implemented (v1).

## 2026-11-27 — signals on ValueTracker (backlog 3.1)

- **New:** [`Signal`](manim-stage/signals.md) is a `ValueTracker` holding a number, list, array or colour, so `.animate.set_value` interpolates every component.
- **New:** lazy, cached, dependency-tracked `computed`; `self.bind(mobject, height=..., color=..., align=DOWN)` and `self.effect(fn)` as change-only updaters, disposed at scene end.
- **New:** `CycleError` with the dependency chain; `check_purity()`; `untracked()`.

## 2026-11-27 — M2 gate passed: narrated bubble-sort demo (backlog 2.7)

- **New:** `examples/bubble_sort/` and the [tutorial](tutorials/narrated-bubble-sort.md): narration + cues + AnimatedCode, with no `wait()` timing.
- **Report:** `docs/m2-gate-report.md`. Headless renders are pixel-reproducible, and the F03 scenario passes: a 30 → 35 s take, five cues moved, no Python edits.
- **Fixed:** AnimatedCode disables font ligatures (`==`, `->` and `!=` used to merge glyphs).
- **Faster:** AnimatedCode lays out uncached lines in one Pango call and skips Manim's system-font scan (cold demo timeline 43 s → 13 s).
- **Changed:** `run_capture` runs children in the scene's folder (`cwd=`), like the Studio. Narration events point at the user's line.

## 2026-11-27 — animated code edits (backlog 2.6)

- **New:** [`code.animate_to(new_source)`](manim-stage/animated-code.md#animated-edits): kept tokens slide, others fade, and highlights survive. Also `replace`, `insert` and `remove`.
- **New:** `manim_stage.code_diff`:
  - a patience line diff, then a token LCS;
  - moved-line detection;
  - `mapping=` overrides;
  - warnings for ambiguous repeated tokens.
- **Faster:** line layouts are cached as plain arrays, so edits only lay out changed lines (10 edits of a 26-line listing: 44 s → 5 s).

## 2026-11-27 — AnimatedCode layout (backlog 2.5)

- **New:** [`AnimatedCode`](manim-stage/animated-code.md) shows code as Pygments tokens, each a Manim `VGroup` of glyphs, on an exact character grid:
  - laid out in a bundled JetBrains Mono, so it looks the same on every OS;
  - grid anchors follow moves and scales.
- **New:** `lines()`, `word()`, `find()` and `find_all()` ranges; `get()` for any Manim animation; `highlight()` / `highlight_lines()` / `reset_highlight()`; `surround()` selection boxes.
- **New:** dependency `pygments`; the JetBrains Mono font (OFL) is bundled.

## 2026-11-27 — narration / voiceover adapter (backlog 2.4)

- **New:** [`with self.narration(name, file=, text=...) as n:`](manim-stage/narration.md). It plays a recorded voiceover, adds the text as a subcaption, and waits for the narration to end.
- **New:** `<bookmark mark='x'/>` in the text gives `n.wait_until('x')`, which is the named cue `name.x`, so it is draggable on the timeline.
- **New:** bookmark times come from explicit times, word timings (transcript JSON) or a text-position estimate. There is also a manim-voiceover `cache.json` importer.
- **New:** the Event panel shows the narration name, bookmarks and word timings.

## 2026-11-27 — audio clip editing (backlog 2.3b)

- **New:** Add audio… (Ctrl+Shift+A). External files are copied into `assets/audio/`.
- **New:** drag clips on the Audio lane to move them; drag their edges to trim.
- **New:** clip properties in the Event panel (start, trim, gain, fades, mute, solo, remove).
- **New:** muted clips stay visible on the timeline. Every edit is undoable.

## 2026-11-27 — audio workspace, part 1 (backlog 2.3a)

- **New:** [audio clips](manim-stage/audio.md) in `.manim-stage/audio.json`, covering:
  - start, trim, gain, fades, mute and solo;
  - rendered as non-destructive processed copies through Manim's `add_sound`, in both preview and plain `manim render`.
- **New:** waveforms on the Audio lane; the Event panel shows clip details.
- **New:** preview audio, synced to the playhead, with a speaker toggle in the transport. It uses `sounddevice`, is silent without an output device, and `MANIM_STAGE_NO_AUDIO=1` turns it off.
- **New:** `manim_stage.audio`: decode, process, mix and peaks, plus `docs/schemas/audio.schema.json`.

## 2026-11-27 — cue editing on the timeline (backlog 2.2)

- **New:** drag cue flags on the timeline. Hold mode bounds the drag by the next cue's wait; Shift ripples every later cue. A live preview shows where cues land and which animations shift.
- **New:** undo/redo (Ctrl+Z, Ctrl+Shift+Z / Ctrl+Y), Alt+Shift+arrow nudging, and Set time / Reset to default in the Event panel.
- **Changed:** new sidecars use 60 fps; cue waits are labelled `cue <name>` on the timeline; the editor's own sidecar writes don't trigger a second re-render.

## 2026-11-27 — named cues (backlog 2.1)

- **New:** [`self.cue(name, at=, after=, description=)`](manim-stage/cues.md) on `StageScene`, or any scene via `StageMixin`. It is Motion Canvas's `waitUntil`, built on Manim's `wait`.
- **New:** the `.manim-stage/cues.json` sidecar:
  - targets in absolute frames, rescaled across frame rates;
  - atomic writes with a `.bak` copy, and corruption fallback;
  - read by both the preview and plain `manim render`.
- **New:** `manim-stage validate` and `manim-stage bake`.
- **New:** a Cues lane on the timeline. Cue waits point at the user's line. Errors for negative waits, duplicates and bad names; warnings for orphaned overrides.
- **Changed:** `manim-stage scenes` and the runner's scene list report `stage` for StageScene classes.

## 2026-11-27 — M1 gate passed

- **Report:** `docs/m1-gate-report.md`. Unmodified Manim scenes are authorable in the Studio, and exports are unchanged (end-to-end journey test).
- **Fixed:** live reload now keeps the chosen preview quality and workers.
- **Changed:** the editor starts rendering the requested scene at once instead of waiting for scene discovery (about 0.8 s faster to first frame).
- **New:** `benchmarks/studio_latency.py`; results in `docs/benchmarks.md`.

## 2026-11-27 — `manim-stage` command (backlog 1.6)

- **New:** [`manim-stage`](manim-stage/cli.md) console script with these commands:
  - `studio`;
  - `scenes`;
  - `timeline` (text or JSON);
  - `doctor`, which checks Manim, Cairo, fonts, LaTeX, FFmpeg encoders, Qt and plugins;
  - `cache`.
- **New:** a packaging smoke test in CI, which builds the wheel, installs it cleanly with the studio extra and runs the command.
- **Changed:** the editor checks that the installed Manim build is supported before starting.

## 2026-11-27 — export and snapshots (backlog 1.5)

- **New:** [Export](manim-stage/export.md) through `manim render`, covering:
  - Manim quality presets and formats (MP4, WebM, MOV, GIF, PNG sequence, PNG);
  - transparency, `--save_sections`, and in/out range via `-n`;
  - progress, cancel, and a result check (size, fps, duration, codecs, audio, variable frame rate).
- **New:** the exact Manim command is shown and copyable, for headless reproduction.
- **New:** Save frame (full-quality PNG at the playhead, pixel-identical to the preview at the same quality) and Copy frame.
- **New:** runner `--snapshot-at SECONDS --out PNG`.

## 2026-11-27 — timeline (backlog 1.4, MF.3)

- **New:** [Timeline](manim-stage/timeline.md) in the Studio editor: sections, play/wait, nested group members (overlaps get their own rows), audio. It has a seconds/frames ruler with render progress, zoom, scroll, and the in/out range.
- **New:** Manim-aware bars: category colour and label, `rate_func` curve, hatched waits (frozen marked), skipped sections marked.
- **New:** Event panel with the animation's class, category, `run_time`, `rate_func` curve, `lag_ratio`, `.animate` chain, Mobject and source; jump to source.
- **New:** keyboard navigation of events (Alt+←/→, Enter, Ctrl+Enter).

## 2026-11-27 — animation metadata (backlog MF.2)

- **New:** timeline events describe each animation in Manim's terms: class, category (Manim's animation module), `.animate` method chain, run time, rate function name and sampled curve, lag ratio, animated Mobject. See [event capture → animation metadata](manim-stage/event-capture.md#animation-metadata).
- **New:** `manim_stage.catalog` (first part of the Manim feature catalog, ADR-0011).

## 2026-11-27 — Studio editor shell (backlog 1.3)

- **New:** [Studio editor](manim-stage/studio-editor.md) (PySide6): scene picker, viewport with zoom, play/pause/step/speed/loop/range, scrub bar with render progress, live reload, errors with jump-to-source, dark/light themes, keyboard shortcuts.
- **New:** `pip install "manim-stage[studio]"` and `python -m manim_stage.studio FILE [SCENE]`.
- Preview quality uses Manim's own presets (`-ql` … `-qk`).

## 2026-11-27 — live reload (backlog 1.2)

- **New:** [live reload](manim-stage/preview-service.md#live-reload): `PreviewService.watch()` re-renders when the scene or a dependency is saved (debounced, polling, cross-platform).
- **Changed:** syntax errors now point at the offending file and line.

## 2026-11-27 — preview service (backlog 1.1)

- **New:** [Preview service](manim-stage/preview-service.md): background rendering with revisions, cancellation, stale-message discard and typed events.
- **New:** dependency-aware revisions. Helper modules and assets a scene opens are part of the frame-cache key; editing them invalidates cached frames.
- **New:** `python -m manim_stage.runner FILE --list` lists scene classes; `RunnerProcess` streams runner messages.
- **Changed:** Manim's media folder for previews now lives under the cache folder, not in the project.

## 2026-11-27 — M1 plan

- **Decided:** the Studio editor is written in Python (PySide6), with no web server (ADR-0010, ADR-0012).
- **Decided:** Manim terminology everywhere. See the new [terminology table](reference/motion-canvas-equivalents.md#terminology-motion-canvas--manim-adr-0013) (ADR-0013).
- **Planned:** the editor surfaces every Manim feature through an introspected catalog (ADR-0011, backlog MF track).
- **New:** [`PORTING.md`](../../PORTING.md), a running record of how each Motion Canvas feature is ported into Manim.

## 2026-11-26 — M0 gate: deterministic replay (backlog 0.9)

- **Runner always seeds randomness** (`--seed`, default 0, part of the revision). Seeded `random`/`numpy.random` scenes now replay identically across workers.
- **New:** determinism warnings for wall-clock reads, OS entropy and import-time randomness. See [Scene runner → determinism warnings](manim-stage/runner.md#determinism-warnings).
- **M0 gate report:** `docs/m0-gate-report.md`. The verdict is GO for M1 on Cairo.

## 2026-11-26 — data contracts (backlog 0.8)

- **New:** [Data formats and the time model](reference/data-formats.md); JSON Schemas in `docs/schemas/`.
  - Timeline and runner messages are validated against real runner output.
  - Draft schemas for cues, project manifest and editable properties.
  - Project paths reject traversal.

## 2026-11-26 — regression baseline (backlog 0.7)

- **New:** [Regression tests and golden frames](workflow/regression-tests.md).
  - Importing manim-stage leaves Manim CLI output byte-identical.
  - Golden frames of 3 unmodified scenes, checked on Windows, Linux and macOS.

## 2026-11-26 — knowledge base created (backlog 0.10)

- **New pages:** [Event capture](manim-stage/event-capture.md), [Scene runner](manim-stage/runner.md), [Frame cache](manim-stage/frame-cache.md).
- **New Manim pages** (pinned `main@8c258a0`): [Evaluate and timeline export](manim/evaluate-and-timeline.md), [Sound and sections](manim/sound-and-sections.md).
- **Reference:** [Motion Canvas equivalents](reference/motion-canvas-equivalents.md), [Upstream sync](workflow/upstream-sync.md).

## 2026-11-26 — frame cache and parallel preview (PR #4)

- `FrameCache`, `run_capture(cache_dir=..., workers=N)`.
- Cached frames are pixel-identical to the Manim CLI render.
- A 10 s 1080p scene is cached in 8 s with 4 workers.

## 2026-11-26 — event capture and runner (PR #2)

- `manim_stage.capture.capture`, `SceneTimeline`/`SceneEvent`, `manim_stage.runner.run_capture`.

## 2026-11-26 — Manim pinned to `main@8c258a0` (ADR-0003)

- Gained: `Manager.evaluate`, timeline export, frame-quantized clock, PyAV audio mixer, MP4 chapters.
