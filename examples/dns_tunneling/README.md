# DNS tunneling, animated

A graphical explainer of how malware smuggles data through DNS, and how defenders spot it. It's a concept diagram only, with no tunnel code. Boxes stand for a laptop and the office resolver behind a firewall, and the attacker's name server on the internet. DNS messages are cards that travel between them.

| Chapter | What it shows |
|---|---|
| Only DNS gets out | The firewall blocks the malware's direct connection, but the resolver may send DNS lookups out. |
| Data out in questions | A file is split into chunks, each encoded as a label under the attacker's domain (`….t.example`). Every lookup is forwarded to the attacker's name server, which reassembles the file. |
| Commands back in answers | TXT answers carry encoded commands. The laptop polls, so DNS becomes a two-way channel. |
| Detection and defenses | A resolver log with long random-looking names, many unique names under one domain, and TXT lookups; then four defense cards. |

Names use the reserved `.example` TLD (RFC 2606) and addresses the RFC 5737 documentation ranges. The encoded labels are illustrative. Colours come from `.manim-stage/project.json`.

```bash
manim-stage studio dns_tunneling.py DnsTunneling                 # preview, drag the cues
manim-stage web dns_tunneling.py DnsTunneling -q medium_quality   # player with chapters
manim -qm dns_tunneling.py DnsTunneling                          # plain Manim render
```

Walkthrough: [`docs/kb/tutorials/dns-tunneling.md`](../../docs/kb/tutorials/dns-tunneling.md).
