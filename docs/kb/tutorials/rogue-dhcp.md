# Tutorial: rogue DHCP servers explained with graphics

- **Status:** Available (example)
- **Since:** PR #43 (2026-11-28)
- **Spec:** F03, F06, F07, F09, F12 · **Source:** [`examples/rogue_dhcp/`](../../../examples/rogue_dhcp/) · **Test:** `tests/test_rogue_dhcp_example.py`

![Four moments: the laptop's lease from the real server; the rogue's offer beats the real one; the real server's pool used up; DHCP snooping drops the rogue's offer at an untrusted port](../img/rogue-dhcp.png)

`examples/rogue_dhcp/` is a 56-second explainer of **rogue DHCP servers**: how a device that answers DHCP requests it shouldn't can hand clients a bad gateway and DNS server, and how switches stop it. It's a concept diagram built from Manim shapes, with no attack code. Addresses are the RFC 5737 documentation range `192.0.2.0/24`.

## The story, chapter by chapter

| Chapter (section) | Cues | What happens on screen |
|---|---|---|
| Normal DHCP | `discover`, `lease` | The laptop broadcasts DISCOVER. The router OFFERs `192.0.2.50`, the laptop REQUESTs it, the router ACKs. The lease card shows the address, gateway `192.0.2.1` and DNS `192.0.2.53`, and traffic goes out through the router. |
| A rogue server answers first | `rogue_joins`, `race`, `rogue_ack` | An unknown device joins the switch (an attacker's laptop, or a home router plugged in by mistake). A new DISCOVER reaches both servers. The rogue's OFFER arrives first; the real one is ignored. The new lease names `192.0.2.66` as gateway and DNS. |
| What the bad lease does | `detour`, `starvation` | Traffic detours through the rogue on its way out, and its DNS answers can point anywhere. Fake requests then use up the real server's pool (`200 / 200 in use`), so only the rogue can answer. A misconfigured home router causes an outage the same way. |
| Defenses | `snooping`, `defenses` | The switch marks the router's port trusted and the rogue's untrusted; the rogue's OFFER is dropped there and the laptop gets the real settings. Then four cards: DHCP snooping, port security / 802.1X, ARP inspection with IP source guard, watching for DHCP servers. |

## The pieces

| Feature | In the example | Page |
|---|---|---|
| Named cues | `self.cue("race")` and eight more, one per narration moment; drag them to fit a recording | [Named cues](../manim-stage/cues.md) |
| Sections → chapters | `self.next_section("What the bad lease does")`, etc. | [Sections](../manim-stage/sections.md), [Web player](../manim-stage/web-player.md) |
| Signals | `used = Signal(37)`; the router's pool bar and `n / 200 in use` text are redrawn from `used()`, and the bar turns red when the pool is full | [Signals](../manim-stage/signals.md) |
| Flow helpers | `all_of(...)` runs the two OFFERs at different speeds; `sequence(0.12, ...)` sends the starvation flood | [Flow helpers](../manim-stage/transitions.md#quick-start-flow-helpers) |
| Project theme | `project.theme()` gives the colours: `success` (real server), `error` (rogue), `accent` (client messages), and the `#14161F` background, from `examples/rogue_dhcp/.manim-stage/project.json` | [Project theme](../manim-stage/project.md) |

The scene is otherwise plain Manim: `RoundedRectangle`, `Line`, `MoveAlongPath`, `Cross`, `FadeTransform`, `always_redraw`. No LaTeX is needed.

## Build it

```bash
cd examples/rogue_dhcp
manim-stage studio rogue_dhcp.py RogueDhcp                 # preview and scrub
manim-stage web rogue_dhcp.py RogueDhcp -q medium_quality   # web page with 4 chapters
manim -qm rogue_dhcp.py RogueDhcp                          # plain Manim render
```

## Things to try in the Studio

1. **Re-time it for a voice-over.** Drag the `race` or `snooping` cue; hold Shift to ripple later cues.
2. **Restyle it.** In the **Project** tab, change *error* (the rogue) or *success* (the real server), then **Apply**.
3. **Inspect a message.** **Inspect frame** (Ctrl+I) during the race, then click an OFFER card.

## How a message crosses the switch

Every message goes from a box edge, through the switch's centre, to another box edge. `inset()` keeps the card clear of both boxes:

```python no-run
def via_switch(pkt, frm, to):
    return path(inset(pkt, frm, sw), sw, inset(pkt, to, sw))

p = send("OFFER 192.0.2.50", ok, R, L)   # router edge → switch → laptop edge
```

## Limitations

- It's a simplified model:
  - the REQUEST is really a broadcast too (it names the chosen server, so the other one withdraws its offer);
  - "the rogue answers first" is the common case, not a rule: the client takes whichever OFFER arrives first;
  - there are no relay agents (option 82) or VLANs.
- No narration audio is included. Record one, then add it with [narration](../manim-stage/narration.md) or the [audio workspace](../manim-stage/audio.md), and drag the cues to match.

## Related

- [DNS spoofing explained](dns-spoofing.md) and [DNS tunneling explained](dns-tunneling.md): the other network-security explainers.
- [Educational helpers](../manim-stage/edu.md): `SequenceDiagram` for message-sequence charts.
