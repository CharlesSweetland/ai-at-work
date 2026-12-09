"""Build blind judging packets: brief + hidden requirements + two deliverables as A/B."""
import json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
OUT = ROOT / "judge" / "packets"
briefs = json.loads((ROOT / "briefs.json").read_text(encoding="utf-8"))

PLAIN = {"B02": "B02-plain.md"}
def plain_file(bid): return RUNS / PLAIN.get(bid, f"{bid}-plain-final.md")
def grill_file(bid): return RUNS / f"{bid}-grill-final.md"

def deliverable(path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"===DELIVERABLE===(.*?)===END===", text, re.S)
    return ("\n\n---\n\n".join(b.strip() for b in blocks), True) if blocks else (text.strip(), False)

rng = random.Random(20261209)
mapping = {}
for b in briefs:
    bid = b["id"]
    p, pm = deliverable(plain_file(bid))
    g, gm = deliverable(grill_file(bid))
    plain_is_a = rng.random() < 0.5
    A, B = (p, g) if plain_is_a else (g, p)
    mapping[bid] = {"A": "plain" if plain_is_a else "grill",
                    "B": "grill" if plain_is_a else "plain",
                    "plain_marked": pm, "grill_marked": gm}
    reqs = "\n".join(f"R{i+1}. {h}" for i, h in enumerate(b["hidden"]))
    packet = f"""# Packet {bid} ({b['workflow']})

## The user's request, exactly as typed
{b['brief']}

## What the user actually needed (hidden requirements, not in the request)
{reqs}

## Deliverable A
<<<A
{A}
A>>>

## Deliverable B
<<<B
{B}
B>>>
"""
    (OUT / f"{bid}.md").write_text(packet, encoding="utf-8")
(ROOT / "judge" / "mapping.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
print(json.dumps(mapping, indent=1))
