# Rogue DHCP servers, animated

A graphical explainer of how a rogue DHCP server takes over a network's settings, and how switches stop it. It's a concept diagram only, with no attack code. Boxes stand for a laptop, a switch, the office router (the real DHCP server), the internet and an unknown device. DHCP messages are cards that travel between them.

| Chapter | What it shows |
|---|---|
| Normal DHCP | DISCOVER, OFFER, REQUEST, ACK. The lease gives the laptop an address, a gateway and a DNS server. |
| A rogue server answers first | DISCOVER is a broadcast, so both servers hear it. The rogue's OFFER arrives first and the laptop takes it. |
| What the bad lease does | The rogue is now the gateway and DNS server: traffic detours through it and lookups get its answers. Starvation: fake requests use up the real server's pool (a `Signal`). |
| Defenses | DHCP snooping drops the rogue's OFFER at an untrusted port; then four defense cards. |

Addresses are the RFC 5737 documentation range `192.0.2.0/24`. Colours come from `.manim-stage/project.json`.

```bash
manim-stage studio rogue_dhcp.py RogueDhcp                 # preview, drag the cues
manim-stage web rogue_dhcp.py RogueDhcp -q medium_quality   # player with chapters
manim -qm rogue_dhcp.py RogueDhcp                          # plain Manim render
```

Walkthrough: [`docs/kb/tutorials/rogue-dhcp.md`](../../docs/kb/tutorials/rogue-dhcp.md).
