# Tutorial: DNS tunneling as a retro space poster

- **Status:** Available (example)
- **Since:** PR #44 (2026-11-29)
- **Spec:** F03, F06, F07, F09, F12 · **Source:** [`examples/dns_tunneling_retro/`](../../../examples/dns_tunneling_retro/) · **Test:** `tests/test_dns_tunneling_retro_example.py`

![Four moments: the cover poster with a rocket launch; the energy pylon zaps the malware's direct connection; rockets carry the queries past the pylon to the saucer; the resolver's log with the tunnel's names circled](../img/dns-tunneling-retro.png)

`examples/dns_tunneling_retro/` retells the [DNS tunneling explainer](dns-tunneling.md) as a set of mid-century space-age posters. The story, the eight cues and the four chapters are the same, and so are the reassembly meter (`Signal`) and the captions. It runs about 60 seconds, including a cover poster and a closing "THE END ... or is it?" card.

Its look comes from the built-in [`retro-poster` style](../manim-stage/styles.md). The scene file only draws the cast and the story. Use it as a model for building an explainer on top of a style.

## The look, and where each piece comes from

| Device | How it's drawn | From |
|---|---|---|
| Worn screen-print palette: charcoal, cream, dusty red, faded teal, ochre | Theme colours, plus the style's own `paper`, `ink` and `sky` | `retro-poster` style |
| Print grain over everything | 4,500 light and 4,500 dark specks, each tone **one** mobject, kept in the foreground | style `texture`, added by `StageScene` |
| Slab-serif headlines on offset shadows | Three copies of the text: ink, then red, then cream on top | `kit.layered_text` (`heading` role) |
| Brush-script accents | Italic script with a hard dark shadow | `kit.shadow_text` (`script` role) |
| Captions, labels, typewriter tags | Condensed capitals and a bold typewriter font | `kit.text` (`label`, `mono` roles) |
| No outlines; flat two-tone shapes | A flat fill, plus an `Intersection` overlay in `ink` on one side | `kit.flat`, `kit.shade` |
| Hand-cut edges | Extra curve points, nudged by a sinusoid of each point's position, so every render is identical | `kit.rough` |
| Labels and crosshair stars | A rounded cream card; a four-point star with a ring and a crosshair | `kit.card`, `kit.sparkle` |
| Planets, nebula swirls, cracked ground, rockets, a saucer, a radio mast | Scene-specific drawings made from the helpers above | `dns_tunneling_retro.py` |

## Fonts that render anywhere

Each font role in the style lists its fonts in order:

| Role | Fonts |
|---|---|
| `heading` | Rockwell → Georgia → DejaVu Serif |
| `script` | Brush Script MT (italic) → Segoe Script → … |
| `label` | Agency FB → Bahnschrift → DejaVu Sans Condensed |
| `mono` | Courier New → DejaVu Sans Mono |

`theme.font_for(role)` picks the first one that's installed. If none is, it uses Pango's default, and never warns. On Windows you get the fonts at the head of each list; elsewhere the shapes and colours stay the same, but the lettering looks plainer.

```python no-run
from manim_stage.styles import kit

title = kit.layered_text("THE SECRET TUNNEL", 70, depth=0.06)      # ink, error, paper layers
sub = kit.shadow_text("a DNS tunneling adventure", 52)             # script role, italic
tag = kit.text("DNS ONLY", 15, role="label", color="ink", bold=True)
```

## Restyle it

The scene reads every colour and font from the theme, so:
- **Studio:** in the **Project** tab, pick another style and press **Use**, then **Apply**. The preview re-renders in that look.
- **One render:** `MANIM_STAGE_STYLE=pulp-comic manim -ql dns_tunneling_retro.py DnsTunnelingRetro`.
- **Tweak it:** change one colour, such as `accent`. With a style, only the colours you change are stored in `project.json`.

The drawings use the style's extra colours (`paper`, `ink`). The built-in styles all define them. In a style without them, the kit uses the `text` and `background` colours instead.

## The story

The [DNS tunneling tutorial](dns-tunneling.md) explains the content chapter by chapter. The cue names, chapter titles and the `received` `Signal` match it, so the same narration script fits. The timing doesn't: the cover poster and slower pacing put each cue 6 to 10 seconds later (`blocked` at 9.0 s instead of 3.1 s, `defenses` at 51.3 s instead of 41.7 s). Drag the cues in the Studio to fit your voice-over.

## Build it

```bash
cd examples/dns_tunneling_retro
manim-stage studio dns_tunneling_retro.py DnsTunnelingRetro                 # preview and scrub
manim-stage web dns_tunneling_retro.py DnsTunnelingRetro -q medium_quality   # web page with 4 chapters
manim -qh dns_tunneling_retro.py DnsTunnelingRetro                          # plain Manim render, 1080p60
```

## Limitations

- The story is simplified in the same ways as the [plain version](dns-tunneling.md#limitations).
- The style pays homage to mid-century posters. It is built from Manim shapes only; it uses no existing artwork, and the "No. 53 · 10¢" issue line is invented.
- The print grain is fixed to the frame (this scene doesn't move the camera).
- No narration audio is included.

## Related

- [Style templates](../manim-stage/styles.md): styles, font roles, textures and the kit.
- [DNS tunneling explained](dns-tunneling.md): the same story in the default flat look.
- [DNS spoofing](dns-spoofing.md) and [rogue DHCP](rogue-dhcp.md): other network-security explainers.
