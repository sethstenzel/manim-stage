# DNS tunneling, as a retro space poster

The [DNS tunneling explainer](../dns_tunneling/) retold as mid-century space-age posters. The story, cues and chapters are the same as the plain version:

- a cover poster ("THE SECRET TUNNEL") with a rocket launch, a saucer and a ringed planet, and a closing "THE END ... or is it?" card;
- a worn screen-print palette, flat two-tone shapes with hand-cut edges, and print grain over every frame;
- slab-serif headlines on offset shadow layers, brush-script accents and condensed captions on the ground strip;
- an energy pylon as the firewall, a flying saucer as the attacker's name server, and rockets carrying the fast query stream.

The look is the built-in **`retro-poster` style**: `.manim-stage/project.json` just says `"style": "retro-poster"`. Generic helpers such as layered lettering, shading, wobble, cards and stars come from `manim_stage.styles.kit`. Pick another style in the Studio's Project tab, or run `MANIM_STAGE_STYLE=pulp-comic manim ...`, and the same code renders in another look.

It's a concept diagram only, with no tunnel code. Names use the reserved `.example` TLD (RFC 2606), and addresses come from the RFC 5737 documentation ranges.

```bash
manim-stage studio dns_tunneling_retro.py DnsTunnelingRetro                 # preview, drag the cues
manim-stage web dns_tunneling_retro.py DnsTunnelingRetro -q medium_quality   # player with chapters
manim -qh dns_tunneling_retro.py DnsTunnelingRetro                          # plain Manim render
```

Walkthrough: [`docs/kb/tutorials/dns-tunneling-retro.md`](../../docs/kb/tutorials/dns-tunneling-retro.md). Styles: [`docs/kb/manim-stage/styles.md`](../../docs/kb/manim-stage/styles.md).
