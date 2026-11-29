"""``manim-stage`` command line (ADR-0009, backlog 1.6).

Manim's CLI has no plugin subcommands, so manim-stage has its own entry point. It
never replaces ``manim render``: exports are plain Manim renders (see ``export``).

    manim-stage studio lesson.py [Scene]   open the Studio editor
    manim-stage scenes lesson.py           list Scene classes
    manim-stage timeline lesson.py Scene   print the scene's events (text or --json)
    manim-stage doctor                     check Manim, Qt, FFmpeg/PyAV, LaTeX, fonts
    manim-stage validate lesson.py [Scene] check named cues (exit 1 on errors)
    manim-stage bake lesson.py [Scene]     write resolved cue times to .manim-stage/cues.json
    manim-stage assets lesson.py ...       check images, SVGs, sounds, fonts (exit 1 if missing)
    manim-stage compose lesson.sequence.json  render scenes, join them with transitions
    manim-stage cache [--clear]            frame-cache size / clear it
    manim-stage style list|show|use|save   style templates (palette, fonts, texture)
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import __version__


def _add_studio(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("studio", help="open the Studio editor on a scene file")
    p.add_argument("file", type=Path, help="Python file with Manim Scene classes")
    p.add_argument("scene", nargs="?", help="Scene class to open (default: the first)")
    p.add_argument(
        "-q",
        "--quality",
        default="low_quality",
        help="Manim quality preset for the preview (default: low_quality)",
    )
    p.add_argument("--workers", type=int, default=None, help="parallel drawing processes")
    p.add_argument("--cache-dir", type=Path, default=None, help="frame cache folder")
    p.add_argument("--no-watch", action="store_true", help="don't re-render on save")
    p.set_defaults(func=cmd_studio)


def cmd_studio(args: argparse.Namespace) -> int:
    from .studio.app import run

    return run(args)


def cmd_scenes(args: argparse.Namespace) -> int:
    import subprocess

    from .runner import child_env, runner_command

    proc = subprocess.run(
        runner_command(args.file, None, list_scenes=True),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=child_env(),
        cwd=args.file.resolve().parent,
    )
    for raw in proc.stdout.splitlines():
        try:
            m = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if m.get("type") == "error":
            print(f"error: {m['message']} ({m.get('file')}:{m.get('line')})", file=sys.stderr)
            return 1
        if m.get("type") == "scenes":
            if args.json:
                print(json.dumps(m["scenes"], indent=2))
            else:
                for s in m["scenes"]:
                    print(f"{s['name']:30s} line {s['line']:<5} {', '.join(s['bases'][:1])}")
            return 0
    print(proc.stderr, file=sys.stderr)
    return 1


def cmd_timeline(args: argparse.Namespace) -> int:
    from .runner import RunnerError, run_capture

    try:
        r = run_capture(args.file, args.scene, fps=args.fps, width=160, height=90)
    except RunnerError as e:
        print(f"error: {e} ({e.file}:{e.line})", file=sys.stderr)
        return 1
    tl = r.timeline
    if args.json:
        print(json.dumps(tl.to_dict(), indent=2))
        return 0
    fps = tl.frame_rate
    print(
        f"{tl.scene}: {tl.duration_frames} frames at {fps:g} fps ({tl.duration_frames / fps:.2f} s)"
    )
    for e in tl.events:
        depth = e.track.count("/") and int(e.track.split("/")[1]) or 0
        span = f"{e.start_frame / fps:7.2f}-{e.end_frame / fps:<7.2f}s"
        where = f"{e.source.path}:{e.source.line}" if e.source else ""
        print(f"{span} {'  ' * depth}{e.kind:9s} {e.label[:60]:60s} {where}")
    for w in tl.warnings:
        print(f"warning: {w}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    from .doctor import run_checks

    results = run_checks()
    if args.json:
        print(json.dumps([r.__dict__ for r in results], indent=2))
    else:
        for r in results:
            mark = {"ok": "ok  ", "warn": "WARN", "fail": "FAIL"}[r.status]
            print(f"{mark} {r.name:22s} {r.detail}")
    return 1 if any(r.status == "fail" for r in results) else 0


def cmd_cache(args: argparse.Namespace) -> int:
    from .studio.app import default_cache_dir

    root = args.cache_dir or default_cache_dir()
    if args.clear:
        if root.exists():
            shutil.rmtree(root)
        print(f"cleared {root}")
        return 0
    size = sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) if root.exists() else 0
    revs = (
        [d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")]
        if (root.exists())
        else []
    )
    print(f"{root}\n{len(revs)} revisions, {size / 1024**2:.1f} MB")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    from .cuetools import collect, format_report

    reports = collect(args.file, args.scene or None)
    print(format_report(reports))
    return 1 if any(r.error for r in reports) else 0


def cmd_bake(args: argparse.Namespace) -> int:
    from .cues import CueError
    from .cuetools import bake, format_report

    try:
        path, reports = bake(args.file, args.scene or None)
    except CueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(format_report(reports))
    print(f"wrote {path}")
    return 0


def cmd_web(args: argparse.Namespace) -> int:
    from . import web
    from .export import ExportJob, ExportSettings, probe_media
    from .runner import RunnerError, run_capture

    video = args.video
    if video is None:
        print(f"rendering {args.scene} ({args.quality})…")
        r = ExportJob(args.file, args.scene, ExportSettings(quality=args.quality)).start().wait()
        if not r.ok:
            print(f"error: render failed: {r.error}", file=sys.stderr)
            return 1
        video = r.output
    fps = float(probe_media(video).get("fps") or 30)
    try:
        tl = run_capture(args.file, args.scene, fps=fps, width=160, height=90).timeline
    except RunnerError as e:
        print(f"error: {e} ({e.file}:{e.line})", file=sys.stderr)
        return 1
    out = args.out or video.with_name(video.stem + "_web")
    index = web.build(video, tl.to_dict(), out, title=args.title or args.scene)
    chs = web.chapters(tl.to_dict())
    print(f"wrote {index} ({len(chs)} chapter{'s' * (len(chs) != 1)})")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    from .catalog import KINDS, catalog, search

    cat = catalog()
    if args.json:
        print(json.dumps(cat, indent=1))
        return 0
    if args.query:
        entries = search(" ".join(args.query), cat)
    else:
        entries = [e for k in KINDS for e in cat["kinds"][k]]
    if args.kind:
        entries = [e for e in entries if e["kind"] == args.kind]
    for e in entries:
        print(f"{e['kind']:15s} {e['group']:16s} {e['name']:28s} {e.get('summary', '')[:70]}")
    print(f"{len(entries)} entries (Manim {cat['manim_version']})")
    return 0


def cmd_plugins(args: argparse.Namespace) -> int:
    from .plugins import API_VERSION, discover, manim_plugins

    print(f"Studio plugin API version {API_VERSION}")
    found = discover()
    for lp in found:
        state = "ok  " if lp.enabled else "OFF "
        detail = ", ".join(lp.hooks) if lp.enabled else lp.reason
        print(f"{state} {lp.name:20s} {detail}  [{lp.source}]")
    if not found:
        print("no Studio plugins installed")
    for name in manim_plugins():
        print(f"manim {name}")
    return 0


def cmd_assets(args: argparse.Namespace) -> int:
    from .assets import format_report, inventory

    for f in args.files:
        if not f.is_file():
            print(f"error: {f} is not a file", file=sys.stderr)
            return 2
    inv = inventory(args.files)
    print(json.dumps(inv.to_dict(), indent=2) if args.json else format_report(inv))
    return 1 if inv.missing or inv.fonts_missing else 0


def cmd_compose(args: argparse.Namespace) -> int:
    from .compose import compose, load_spec, render_parts

    parts, opts = load_spec(args.spec)
    quality = args.quality or opts.get("quality", "high_quality")
    media = args.spec.resolve().parent / opts.get("media_dir", "media")

    def say(frac: float, msg: str) -> None:
        print(f"[{frac:5.0%}] {msg}")

    render_parts(parts, quality=quality, media_dir=media, progress=say)
    r = compose(parts, opts["output"], progress=None)
    print(
        f"wrote {r.output}: {r.frames} frames at {r.fps:g} fps ({r.frames / r.fps:.2f} s); "
        f"scene starts at frames {r.offsets}"
    )
    return 0


def cmd_style(args: argparse.Namespace) -> int:
    from . import project as pj
    from . import styles as st

    path = pj.project_file(Path(args.project).resolve() / "__scene__.py")
    root = path.parent.parent
    if args.action != "list" and not args.name:
        print(f"error: style {args.action} needs a style name", file=sys.stderr)
        return 2
    try:
        if args.action == "list":
            current = pj.load(path).theme.style
            for name, style in st.available(root).items():
                mark = "*" if name == current else " "
                print(f"{mark} {name:<18} {style.origin:<8} {style.title}")
            return 0
        if args.action == "show":
            style = st.get(args.name, root)
            print(json.dumps(style.to_dict(), indent=2, ensure_ascii=False))
            if args.fonts:
                for role, f in style.fonts.items():
                    print(f"# {role}: {f.name or '(default font)'}", file=sys.stderr)
            return 0
        proj = pj.load(path)
        d = proj.to_dict()
        theme = d.setdefault("theme", {})
        if args.action == "use":
            name = None if args.name == "none" else args.name
            base = pj.style_base(name, root)  # fails early on an unknown style
            colors = theme.get("colors", {})
            own = {k: v for k, v in colors.items() if k not in base["colors"]}
            if args.keep_overrides:
                own = dict(colors)
            else:
                for k in ("font", "fonts", "code_font", "code_style", "tex_template", "texture"):
                    theme.pop(k, None)
            theme["colors"] = own if name else {**base["colors"], **own}
            theme.pop("style", None)
            if name:
                theme["style"] = name
            pj.write_dict(path, d)
            print(f"{path}: theme now uses style {name!r}" if name else f"{path}: no style")
            return 0
        if args.action == "save":
            name = st.slug(args.name)
            folder = st.user_dir() if args.user else st.project_dir(root)
            target = folder / f"{name}.json"
            if target.exists() and not args.force:
                print(f"error: {target} exists (use --force to replace it)", file=sys.stderr)
                return 1
            style = st.from_theme(proj.theme, name, title=args.title or args.name)
            st.write_file(target, style)
            print(f"wrote {target}")
            return 0
    except (pj.ProjectError, st.StyleError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="manim-stage", description="Motion Canvas-class authoring for Manim"
    )
    parser.add_argument("--version", action="version", version=f"manim-stage {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    _add_studio(sub)
    p = sub.add_parser("scenes", help="list the Scene classes in a file")
    p.add_argument("file", type=Path)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_scenes)
    p = sub.add_parser("timeline", help="print a scene's play/wait/section/sound events")
    p.add_argument("file", type=Path)
    p.add_argument("scene")
    p.add_argument("--fps", type=float, default=15.0)
    p.add_argument("--json", action="store_true", help="timeline JSON (docs/schemas)")
    p.set_defaults(func=cmd_timeline)
    p = sub.add_parser("doctor", help="check the environment (Manim, Qt, FFmpeg, LaTeX, fonts)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_doctor)
    p = sub.add_parser("validate", help="check the named cues of StageScenes (exit 1 on errors)")
    p.add_argument("file", type=Path)
    p.add_argument("scene", nargs="*", help="scenes to check (default: every StageScene)")
    p.set_defaults(func=cmd_validate)
    p = sub.add_parser("bake", help="write resolved cue times into .manim-stage/cues.json")
    p.add_argument("file", type=Path)
    p.add_argument("scene", nargs="*", help="scenes to bake (default: every StageScene)")
    p.set_defaults(func=cmd_bake)
    p = sub.add_parser("web", help="build a static web player with chapters for a scene")
    p.add_argument("file", type=Path)
    p.add_argument("scene")
    p.add_argument(
        "-q",
        "--quality",
        default="high_quality",
        help="Manim quality when rendering (default high_quality)",
    )
    p.add_argument("--video", type=Path, help="use this rendered video instead of rendering")
    p.add_argument("-o", "--out", type=Path, help="output folder (default <video>_web)")
    p.add_argument("--title", help="page title (default: the scene name)")
    p.set_defaults(func=cmd_web)
    p = sub.add_parser("catalog", help="search or dump the catalog of Manim features")
    p.add_argument("query", nargs="*", help="words to search for (name or summary)")
    p.add_argument(
        "--kind",
        choices=[
            "mobjects",
            "animations",
            "scenes",
            "cameras",
            "rate_functions",
            "colors",
            "manim_stage",
            "utilities",
            "constants",
            "modules",
        ],
    )
    p.add_argument("--json", action="store_true", help="the whole catalog as JSON")
    p.set_defaults(func=cmd_catalog)
    p = sub.add_parser("plugins", help="list Studio plugins (and why any are disabled)")
    p.set_defaults(func=cmd_plugins)
    p = sub.add_parser("assets", help="list and check the assets scenes use (exit 1 if missing)")
    p.add_argument("files", type=Path, nargs="+", help="scene files")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_assets, file=None)
    p = sub.add_parser("compose", help="render scenes and join them with transitions")
    p.add_argument("spec", type=Path, help="a .sequence.json file (see docs)")
    p.add_argument("-q", "--quality", default=None, help="Manim quality preset (default: spec's)")
    p.set_defaults(func=cmd_compose, file=None)
    p = sub.add_parser("style", help="list, show, use or save style templates")
    p.add_argument("action", choices=["list", "show", "use", "save"])
    p.add_argument(
        "name",
        nargs="?",
        default="",
        help="style name (show, use, save; use none to drop the style)",
    )
    p.add_argument(
        "-p", "--project", default=".", help="a folder in the project (default: current)"
    )
    p.add_argument("--title", help="save: the style's display title")
    p.add_argument("--user", action="store_true", help="save to the user style folder")
    p.add_argument("--force", action="store_true", help="save: replace an existing style")
    p.add_argument(
        "--keep-overrides", action="store_true", help="use: keep the project's own colours"
    )
    p.add_argument("--fonts", action="store_true", help="show: print the fonts each role uses")
    p.set_defaults(func=cmd_style, file=None)
    p = sub.add_parser("cache", help="show or clear the preview frame cache")
    p.add_argument("--clear", action="store_true")
    p.add_argument("--cache-dir", type=Path, default=None)
    p.set_defaults(func=cmd_cache)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # never crash on a legacy console encoding
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "file", None) is not None:
        if not args.file.is_file():
            parser.error(f"{args.file} is not a file")
        args.file = args.file.resolve()
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
