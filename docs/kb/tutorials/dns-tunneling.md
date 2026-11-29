# Tutorial: DNS tunneling explained with graphics

- **Status:** Available (example)
- **Since:** PR #43 (2026-11-28)
- **Spec:** F03, F06, F07, F09, F12 · **Source:** [`examples/dns_tunneling/`](../../../examples/dns_tunneling/) · **Test:** `tests/test_dns_tunneling_example.py`

![Four moments: a DNS query passes the firewall; queries stream out while the attacker's server reassembles the file; poll queries and TXT answers form a two-way channel; the resolver log with the tunnel's names in red](../img/dns-tunneling.png)

`examples/dns_tunneling/` is a 49-second explainer of **DNS tunneling**: how malware on a locked-down network sends data out, and gets commands back, using nothing but DNS lookups. It's a concept diagram built from Manim shapes, with no tunnel code. Names use the reserved `.example` TLD (RFC 2606) and addresses the RFC 5737 documentation ranges. The encoded labels are illustrative.

## The story, chapter by chapter

| Chapter (section) | Cues | What happens on screen |
|---|---|---|
| Only DNS gets out | `blocked`, `dns_allowed` | The malware's direct connection to `203.0.113.66:443` is stopped at the firewall (red cross). A green opening appears for DNS, and a normal lookup travels laptop → office resolver → name server. Whoever runs a domain's name server sees every lookup for its names. |
| Data out in questions | `encode`, `exfiltrate` | `customers.csv` (2,400 bytes) becomes names like `mnxxg5dpnvsxe4zo.0001.t.example`. No cache has them, so every lookup is forwarded to `ns1.t.example`. A bar fills as the attacker's server reassembles the file. |
| Commands back in answers | `commands`, `polling` | The laptop asks `TXT? poll.0042.t.example`, and the answer carries an encoded command (`list files`). Queries and answers then alternate: a two-way channel made of DNS lookups. |
| Detection and defenses | `detect`, `defenses` | A resolver log where the tunnel's names stand out: long random-looking labels, many unique names under one domain, TXT lookups. Then four cards: one resolver for everyone, log and analyse lookups, filter domains, stop the malware. |

## The pieces

| Feature | In the example | Page |
|---|---|---|
| Named cues | `self.cue("exfiltrate")` and seven more, one per narration moment; drag them to fit a recording | [Named cues](../manim-stage/cues.md) |
| Sections → chapters | `self.next_section("Data out in questions")`, etc. | [Sections](../manim-stage/sections.md), [Web player](../manim-stage/web-player.md) |
| Signals | `received = Signal(0)`; the `reassembled` bar and `n / 2,400 bytes` text are redrawn from `received()` while `received.animate.set_value(2400)` plays alongside the query stream | [Signals](../manim-stage/signals.md) |
| Flow helpers | `sequence(0.25, ...)` sends a query every 0.25 s; `all_of(...)` flags four log rows at once | [Flow helpers](../manim-stage/transitions.md#quick-start-flow-helpers) |
| Project theme | `project.theme()` gives the colours: `error` (attacker), `accent` (queries), `warning` (firewall), `success` (defenses), and the `#111A24` background, from `examples/dns_tunneling/.manim-stage/project.json` | [Project theme](../manim-stage/project.md) |

The scene is otherwise plain Manim: `RoundedRectangle`, `DashedVMobject`, `MoveAlongPath`, `Cross`, `FadeTransform`, `always_redraw`. No LaTeX is needed.

## Build it

```bash
cd examples/dns_tunneling
manim-stage studio dns_tunneling.py DnsTunneling                 # preview and scrub
manim-stage web dns_tunneling.py DnsTunneling -q medium_quality   # web page with 4 chapters
manim -qm dns_tunneling.py DnsTunneling                          # plain Manim render
```

## Things to try in the Studio

1. **Re-time it for a voice-over.** Drag the `exfiltrate` or `polling` cue on the timeline; `cues.json` is saved. Hold Shift to ripple later cues.
2. **Restyle it.** In the **Project** tab, change *warning* (the firewall) or *error* (the attacker), then **Apply**.
3. **Present it.** In the **Sections** tab, loop "Data out in questions" while you talk.

## How the messages travel

Messages ride in a lane just above the boxes, so they never cover a label. One labelled query is shown hop by hop; the rest of the stream is small unlabelled pills:

```python no-run
hop_lr = path([laptop.get_x(), LANE, 0], [resolver.get_x(), LANE, 0])
q = hop(f"A? {CHUNKS[0]}", info, hop_lr)          # FadeIn, then MoveAlongPath
stream = [pill(info).move_to([ns.get_x(), LANE, 0]) for _ in range(10)]
self.play(
    sequence(0.25, *(FadeIn(p, shift=span) for p in stream)),  # travel while fading in
    received.animate(run_time=3.2).set_value(FILE_BYTES),
)
```

## Limitations

- It's a simplified model:
  - the root and `.example` servers are folded into the attacker's name server (a real resolver asks them first to find `ns1.t.example`);
  - a label holds at most 63 characters and a name 253, so a 2,400-byte file needs far more lookups than the ten pills shown;
  - only TXT answers are shown; tunnels also use CNAME, MX or NULL records.
- No narration audio is included. Record one, then add it with [narration](../manim-stage/narration.md) or the [audio workspace](../manim-stage/audio.md), and drag the cues to match.

## Related

- [DNS tunneling as a retro space poster](dns-tunneling-retro.md): the same story, drawn with the `retro-poster` style.
- [DNS spoofing explained](dns-spoofing.md) and [rogue DHCP servers explained](rogue-dhcp.md): the other network-security explainers.
- [Educational helpers](../manim-stage/edu.md): `SequenceDiagram` for message-sequence charts.
