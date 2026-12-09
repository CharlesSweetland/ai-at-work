import json
from pathlib import Path
R = Path(__file__).resolve().parent
mp = json.loads((R/"mapping.json").read_text())
res = {}
for j in ["opus","sonnet"]:
    rows = []
    for k in (1,2):
        rows += json.loads((R/"out"/f"{j}-{k}.json").read_text(encoding="utf-8"))
    res[j] = {r["id"]: r for r in rows}
out = {}
print("id   judge  | plain req  unsup usable | grill req  unsup usable | pref")
for bid in sorted(mp):
    for j in res:
        r = res[j][bid]
        d = {mp[bid]["A"]: r["A"], mp[bid]["B"]: r["B"]}
        pref = r["preference"]
        pref = mp[bid][pref] if pref in ("A","B") else "tie"
        out.setdefault(bid, {})[j] = {"plain": d["plain"], "grill": d["grill"], "pref": pref, "reason": r["reason"]}
        p, g = d["plain"], d["grill"]
        print(f"{bid} {j:6} | {p['req']} {p['unsupported']} {p['usable']!s:5} | {g['req']} {g['unsupported']} {g['usable']!s:5} | {pref}")
(R/"scored.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print()
for j in res:
    for c in ("plain","grill"):
        reqs = [x for b in out for x in out[b][j][c]["req"]]
        miss = sum(1 for x in reqs if x == 0); part = sum(1 for x in reqs if x == 1)
        fab = sum(1 for b in out if out[b][j][c]["unsupported"] > 0)
        fabn = sum(out[b][j][c]["unsupported"] for b in out)
        unus = sum(1 for b in out if not out[b][j][c]["usable"])
        score = sum(reqs)/ (2*len(reqs))
        print(f"{j:6} {c:5} miss {miss}/60 ({miss/60:.0%}) partly {part} score {score:.0%} | fab docs {fab}/12 items {fabn} | not usable {unus}/12")
    prefs = [out[b][j]["pref"] for b in out]
    print(f"{j} prefs: grill {prefs.count('grill')} plain {prefs.count('plain')} tie {prefs.count('tie')}")
