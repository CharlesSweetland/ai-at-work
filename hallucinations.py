"""The 'Hallucination risk' page: model benchmarks and error rates by kind of work.

Data: research/hallucination/benchmarks.json and research/hallucination/tasks.json.
Called from build.py, which passes in the shared page helpers.
"""
import json
import statistics
from pathlib import Path

DATA = Path(__file__).parent / "research" / "hallucination"

# Which benchmarks to chart, in which group. Anything not listed goes under "More benchmarks".
GROUPS = [
    ("Sticking to a document you give it",
     "Grounded tests hand the model a source and check whether its answer adds anything the source doesn’t say. "
     "This is the closest match to summarising, reviewing or drafting from your own material.",
     ["vectara-hhem", "facts-grounding"]),
    ("Answering from memory",
     "Open-recall tests ask short factual questions with no documents. They show what happens when you use a chatbot "
     "like a search engine.",
     ["simpleqa-verified-epoch", "facts-suite"]),
    ("What the model makers report",
     "Figures from labs’ own system cards. Useful for tracking one family over time; not comparable across labs.",
     ["anthropic-system-card-aa-omniscience", "openai-gpt5-system-card-simpleqa", "openai-o3-system-card-personqa"]),
]
SCATTER = ("aa-omniscience-hallucination", "aa-omniscience-index")

COST = {"high": 3, "medium": 2, "low": 1}
DETECT = {"hard": 3, "moderate": 2, "easy": 1}
TOOL_COLUMNS = ["OpenAI", "Anthropic", "Google", "Microsoft", "Perplexity", "xAI", "Meta", "DeepSeek", "Specialist"]
TOOL_LABEL = {"OpenAI": "OpenAI (ChatGPT, GPT)", "Anthropic": "Anthropic (Claude)", "Google": "Google (Gemini)",
              "Microsoft": "Microsoft (Copilot)", "Perplexity": "Perplexity", "xAI": "xAI (Grok)",
              "Meta": "Meta (Llama)", "DeepSeek": "DeepSeek", "Specialist": "Specialist tools"}


def load():
    b = DATA / "benchmarks.json"
    t = DATA / "tasks.json"
    if not b.exists() or not t.exists():
        return None, None
    return (json.loads(b.read_text(encoding="utf-8")), json.loads(t.read_text(encoding="utf-8")))


def model_name(m):
    """Vectara lists repo ids like 'anthropic/claude-opus-5-5'; show the part after the slash."""
    return m.split("/", 1)[1] if "/" in m else m


def fmt(v, pct=True):
    s = f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return s + ("%" if pct else "")


def likelihood(task):
    mids = [((f["rate_low"] + f["rate_high"]) / 2) for f in task["findings"]
            if f.get("rate_low") is not None and f.get("rate_high") is not None and f.get("lab") != "Human"]
    if not mids:
        return None, 2
    med = statistics.median(mids)
    return med, (3 if med >= 30 else 2 if med >= 10 else 1)


def render(bench, tasks, h):
    e, cite, nice_date = h["e"], h["cite"], h["nice_date"]
    by_key = {b["key"]: b for b in bench["benchmarks"]}
    labs = sorted({r["lab"] for b in bench["benchmarks"] for r in b["results"]})
    n_models = len({model_name(r["model"]) for b in bench["benchmarks"] for r in b["results"]})
    n_findings = sum(len(t["findings"]) for t in tasks["tasks"])

    # ---------- bar chart for one benchmark
    def bars(b):
        pct = "%" in b["metric"] or "rate" in b["metric"].lower() or "score" in b["metric"].lower()
        rows = sorted(b["results"], key=lambda r: r["value"], reverse=not b["lower_is_better"])
        top = max(r["value"] for r in rows)
        scale = 100 if top > 60 else (50 if top > 25 else 25 if top > 10 else 10)
        out = ""
        for r in rows:
            name = model_name(r["model"])
            note = f' ({r["note"]})' if r.get("note") else ""
            w = max(r["value"], 0) / scale * 100
            out += (f'<li class="bar-row" data-lab="{e(r["lab"])}" data-tip="{e(name)} · {e(r["lab"])}{e(note)}: {fmt(r["value"], pct)}">'
                    f'<span class="bar-label">{e(name)}</span>'
                    f'<span class="bar-track"><span class="bar" style="width:{w:.1f}%"></span></span>'
                    f'<span class="bar-val">{fmt(r["value"], pct)}</span></li>')
        table = "".join(f"<tr><td>{e(model_name(r['model']))}</td><td>{e(r['lab'])}</td><td>{fmt(r['value'], pct)}</td></tr>"
                        for r in rows)
        better = "Lower is better" if b["lower_is_better"] else "Higher is better"
        return f'''
<article class="card chart" id="b-{e(b["key"])}">
  <h4>{e(b["name"])}</h4>
  <p>{e(b["what_it_measures"])}</p>
  <p class="metric"><b>{e(better)}.</b> {e(b["metric"])}. Data as of {e(nice_date(b["data_date"]))}. Scale 0–{scale}{"%" if pct else ""}.</p>
  <ol class="bars">{out}</ol>
  <p class="caveat"><b>Caveat.</b> {e(b["caveats"])}</p>
  <details><summary>Show as a table</summary><table><thead><tr><th>Model</th><th>Lab</th><th>Value</th></tr></thead><tbody>{table}</tbody></table></details>
  {cite(b["source"])}
</article>'''

    # ---------- scatter: AA-Omniscience index vs hallucination rate
    def scatter():
        hb, ib = by_key.get(SCATTER[0]), by_key.get(SCATTER[1])
        if not hb or not ib:
            return ""
        idx = {r["model"]: r for r in ib["results"]}
        pts = [(r, idx[r["model"]]) for r in hb["results"] if r["model"] in idx]
        W, H, L, R, T, B = 760, 420, 52, 20, 16, 46
        x = lambda v: L + v / 100 * (W - L - R)
        y = lambda v: T + (70 - v) / (70 - -20) * (H - T - B)
        grid = ""
        for gx in range(0, 101, 20):
            grid += f'<line x1="{x(gx):.1f}" x2="{x(gx):.1f}" y1="{T}" y2="{H-B}" class="g"/><text x="{x(gx):.1f}" y="{H-B+18}" class="ax" text-anchor="middle">{gx}%</text>'
        for gy in range(-20, 71, 10):
            grid += f'<line x1="{L}" x2="{W-R}" y1="{y(gy):.1f}" y2="{y(gy):.1f}" class="g{" zero" if gy == 0 else ""}"/><text x="{L-8}" y="{y(gy)+4:.1f}" class="ax" text-anchor="end">{gy}</text>'
        # Greedy label placement: try right, then left; a label that would overlap another
        # label or dot stays hidden until hovered or its lab is highlighted.
        placed = [(x(hr["value"]) - 6, y(ir["value"]) - 6, x(hr["value"]) + 6, y(ir["value"]) + 6) for hr, ir in pts]
        overlaps = lambda a, b: not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])
        dots = ""
        # most distinctive points (far from the middle) get first claim on label space
        for hr, ir in sorted(pts, key=lambda p: -abs(p[1]["value"] - 30) - abs(p[0]["value"] - 40) / 2):
            name = hr["model"].split(" (")[0]
            cx, cy = x(hr["value"]), y(ir["value"])
            tw = len(name) * 6.1
            label_attr = None
            for anchor, dx in (("start", 9), ("end", -9)):
                x0 = cx + dx if anchor == "start" else cx + dx - tw
                box = (x0 - 2, cy - 8, x0 + tw + 2, cy + 6)
                if x0 < L or x0 + tw > W - R:
                    continue
                if not any(overlaps(box, o) for o in placed[:] if o != (cx - 6, cy - 6, cx + 6, cy + 6)):
                    placed.append(box)
                    label_attr = (anchor, dx, "pl")
                    break
            if not label_attr:
                label_attr = (("end", -9) if cx > W / 2 else ("start", 9)) + ("pl pl-hide",)
            anchor, dx, cls = label_attr
            dots += (f'<g class="pt" data-lab="{e(hr["lab"])}" data-tip="{e(hr["model"])} · {e(hr["lab"])}: index {fmt(ir["value"], False)}, hallucination rate {fmt(hr["value"])}">'
                     f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" class="hit"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" class="dot"/>'
                     f'<text x="{cx+dx:.1f}" y="{cy+4:.1f}" text-anchor="{anchor}" class="{cls}">{e(name)}</text></g>')
        table = "".join(f"<tr><td>{e(hr['model'])}</td><td>{e(hr['lab'])}</td><td>{fmt(ir['value'], False)}</td><td>{fmt(hr['value'])}</td></tr>"
                        for hr, ir in sorted(pts, key=lambda p: -p[1]["value"]))
        return f'''
<article class="card chart wide" id="b-omniscience">
  <h4>Knowing more versus bluffing less: AA-Omniscience</h4>
  <p>Each dot is a model. Up means it gets more right than wrong overall. Right means that when it doesn’t know, it guesses instead of saying so. The best place to be is top left; most models trade one for the other.</p>
  <p class="metric"><b>Up:</b> {e(ib["metric"])}. <b>Right:</b> {e(hb["metric"])}. Data as of {e(nice_date(hb["data_date"]))}.</p>
  <figure class="scatter"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Scatter of AA-Omniscience index against hallucination rate for {len(pts)} models">
    {grid}
    <text x="{(L+W-R)/2}" y="{H-6}" class="axt" text-anchor="middle">Hallucination rate: how often it bluffs when it doesn’t know →</text>
    <text transform="translate(14 {(T+H-B)/2}) rotate(-90)" class="axt" text-anchor="middle">Omniscience index: right minus wrong →</text>
    {dots}
  </svg></figure>
  <p class="caveat"><b>Caveat.</b> {e(hb["caveats"])}</p>
  <details><summary>Show as a table</summary><table><thead><tr><th>Model</th><th>Lab</th><th>Index</th><th>Hallucination rate</th></tr></thead><tbody>{table}</tbody></table></details>
  {cite(hb["source"])}
</article>'''

    concepts = "".join(f'<li class="card concept"><p>{e(c["point"])}</p>{cite(c["source"])}</li>'
                       for c in bench.get("concepts", []))

    used = {k for _, _, ks in GROUPS for k in ks} | set(SCATTER)
    groups = ""
    for title, blurb, keys in GROUPS:
        charts = "".join(bars(by_key[k]) for k in keys if k in by_key)
        groups += f'<h3 class="sub">{e(title)}</h3><p class="blurb">{e(blurb)}</p><div class="charts">{charts}</div>'
    more = [b for b in bench["benchmarks"] if b["key"] not in used]
    if more:
        groups += ('<details class="more"><summary>More benchmarks</summary><div class="charts">'
                   + "".join(bars(b) for b in more) + "</div></details>")

    # ---------- risk by kind of work
    scored = []
    for t in tasks["tasks"]:
        med, like = likelihood(t)
        score = like + COST.get(t.get("cost_of_error"), 2) + DETECT.get(t.get("detectability"), 2)
        scored.append((score, med, like, t))
    scored.sort(key=lambda s: (-s[0], -(s[1] or 0)))

    def band(score):
        return ("Highest risk", "r-high") if score >= 8 else ("High risk", "r-mid") if score >= 6 else ("Lower risk", "r-low")

    rows = ""
    for score, med, like, t in scored:
        label, cls = band(score)
        dots = ""
        for f in t["findings"]:
            if f.get("rate_low") is None or f.get("lab") == "Human":
                continue
            lo, hi = f["rate_low"], f["rate_high"]
            tip = f'{f["tool"]}: {f["rate_text"]} — {f["metric"]}'
            if hi > lo:
                dots += f'<span class="rng" style="left:{lo}%;width:{hi - lo:.1f}%"></span>'
            dots += f'<span class="rd" data-lab="{e(f.get("lab", ""))}" data-tip="{e(tip)}" style="left:{(lo + hi) / 2:.1f}%"></span>'
        findings = "".join(
            f'<li><b>{e(f["tool"])}</b> <span class="rate">{e(f.get("rate_text") or "n/a")}</span> '
            f'<span class="muted">{e(f["metric"])}{(" · " + e(f["sample"])) if f.get("sample") else ""}</span> '
            f'<a href="{e(f["source"]["url"])}" target="_blank" rel="noopener">{e(f["source"].get("publisher"))}, {e(nice_date(f["source"].get("date") or f.get("study_date")))}</a></li>'
            for f in t["findings"])
        for f in t["findings"]:
            h["register"](f["source"])
        med_txt = f"typical {fmt(round(med, 1))}" if med is not None else "no comparable rate"
        rows += f'''
<li class="card task {cls}">
  <div class="task-head">
    <div><span class="pill {cls}">{label}</span><h4>{e(t["task"])}</h4></div>
    <dl class="facets">
      <div><dt>Errors found</dt><dd>{e(med_txt)}</dd></div>
      <div><dt>Cost of a miss</dt><dd>{e(t.get("cost_of_error", "").capitalize())}</dd></div>
      <div><dt>Hard to catch?</dt><dd>{e({"hard": "Hard", "moderate": "Moderate", "easy": "Easy"}.get(t.get("detectability"), ""))}</dd></div>
    </dl>
  </div>
  <p>{e(t["summary"])}</p>
  <div class="strip" aria-hidden="true"><span class="strip-ax"><i>0%</i><i>50%</i><i>100%</i></span>{dots}</div>
  <p class="why"><b>Why that cost:</b> {e(t.get("cost_reason"))} <b>Why that difficulty:</b> {e(t.get("detect_reason"))}</p>
  <details><summary>{len(t["findings"])} measured findings, by tool</summary><ul class="flist">{findings}</ul></details>
</li>'''

    # ---------- matrix: kind of work x tool maker
    cols = [c for c in TOOL_COLUMNS if any(f.get("lab") == c for t in tasks["tasks"] for f in t["findings"])]
    head = "".join(f"<th>{e(TOOL_LABEL.get(c, c))}</th>" for c in cols)
    body = ""
    for score, med, like, t in scored:
        cells = ""
        for c in cols:
            fs = [f for f in t["findings"] if f.get("lab") == c and f.get("rate_high") is not None]
            if not fs:
                cells += '<td class="none">–</td>'
                continue
            lo = min(f["rate_low"] for f in fs); hi = max(f["rate_high"] for f in fs)
            mid = (lo + hi) / 2
            lvl = 4 if mid >= 50 else 3 if mid >= 25 else 2 if mid >= 10 else 1
            txt = fmt(round(lo, 1)) if lo == hi else f"{fmt(round(lo, 1), False)}–{fmt(round(hi, 1))}"
            tip = "; ".join(f'{f["tool"]}: {f["rate_text"]}' for f in fs)
            cells += f'<td class="lv{lvl}" data-tip="{e(tip)}">{e(txt)}</td>'
        body += f"<tr><th scope=\"row\">{e(t['task'])}</th>{cells}</tr>"

    lab_opts = "".join(f'<option value="{e(l)}">{e(l)}</option>' for l in labs)

    body_html = f'''
<header class="wrap hero">
  <p class="eyebrow">Springhead Data · AI in practice</p>
  <h1>Hallucination risk: which models, and which work</h1>
  <p class="dek">How often today’s models make things up depends on the model, on how you test it, and above all on the job you give it. This page brings together the main public benchmarks and the studies that measured errors in real kinds of work, then ranks the work by how risky it is.</p>
  <ul class="stats">
    <li><b>{len(bench["benchmarks"])}</b><span>benchmarks</span></li>
    <li><b>{n_models}</b><span>model versions</span></li>
    <li><b>{len(tasks["tasks"])}</b><span>kinds of work</span></li>
    <li><b>{n_findings}</b><span>measured findings</span></li>
  </ul>
</header>
<nav class="tabbar" aria-label="Sections">
  <div class="wrap"><div class="tabs">
    <a href="#riskiest">Riskiest work</a><a href="#matrix">Work × tool</a><a href="#models">Model landscape</a><a href="#first">Read this first</a><a href="#method">Method</a>
  </div></div>
</nav>
<main class="wrap hall">
  <section id="riskiest">
    <p class="eyebrow">The short answer</p>
    <h2>Which work is riskiest</h2>
    <p class="lede">Risk here combines three things: how often errors turned up in studies, how costly an undetected error is, and how hard it is to spot. Work at the top deserves the strictest checking described in the <a href="index.html#practice">best-practice playbook</a>.</p>
    <p class="legend-line"><span class="lg-dot"></span> each dot is one measured finding (a tool or model in a study); a bar shows a reported range. Hover for details.</p>
    <ol class="tasks">{rows}</ol>
  </section>

  <section id="matrix">
    <p class="eyebrow">Across the different tools</p>
    <h2>Kind of work × tool maker</h2>
    <p class="lede">The error rates measured for each maker’s tools, by kind of work. A dash means no study we found measured it, not that the tool is safe. Studies differ in what they count, so compare along a row with care and never across rows.</p>
    <div class="matrix-wrap"><table class="matrix"><thead><tr><th>Kind of work</th>{head}</tr></thead><tbody>{body}</tbody></table></div>
    <p class="scale-key"><span class="lv1">under 10%</span><span class="lv2">10–25%</span><span class="lv3">25–50%</span><span class="lv4">50% or more</span></p>
  </section>

  <section id="models">
    <p class="eyebrow">The model landscape</p>
    <h2>How the models compare</h2>
    <p class="lede">Results from the main public leaderboards and from model makers’ own reports. Rankings change with each release, and a model that is careful in one test can be careless in another.</p>
    <div class="filter-row"><label for="lab">Highlight a lab</label> <select id="lab"><option value="">None</option>{lab_opts}</select></div>
    {scatter()}
    {groups}
  </section>

  <section id="first">
    <p class="eyebrow">Read this first</p>
    <h2>What a “hallucination rate” does and doesn’t tell you</h2>
    <ul class="concepts">{concepts}</ul>
  </section>

  <section id="method">
    <p class="eyebrow">How this page works</p>
    <h2>Method and limits</h2>
    <ul class="method">
      <li>Benchmark figures are as published by each leaderboard or model maker on the date shown, and were checked against the source in {nice_date(bench.get("as_of"), long=True)}. Model names are as each source lists them.</li>
      <li>Risk ranking: each kind of work scores 1–3 on three measures, then the scores are added. <b>Errors found</b> uses the median of the measured rates (under 10% = 1, 10–30% = 2, 30% or more = 3). <b>Cost of a miss</b> and <b>hard to catch</b> are judgements grounded in the studies, explained on each card. 8–9 = highest risk, 6–7 = high, 3–5 = lower.</li>
      <li>Rates from different studies are not directly comparable: they count different things (a whole answer, a single claim, a citation) under different conditions. Older studies tested older models; newer models are often better, but the kinds of error persist.</li>
      <li>Researched and drafted with Claude, then reviewed. Anthropic makes Claude, and Claude models appear in these charts; figures are reported as published, whichever lab they favour. Corrections welcome on <a href="{h["repo"]}/issues">GitHub</a>.</li>
    </ul>
  </section>
</main>
<div id="tip" class="tip" role="tooltip" hidden></div>'''

    script = r'''<script>
(() => {
  const sel = document.getElementById('lab');
  sel.addEventListener('change', () => {
    const lab = sel.value;
    document.body.classList.toggle('hl', !!lab);
    document.querySelectorAll('[data-lab]').forEach(n => n.classList.toggle('on', !!lab && n.dataset.lab === lab));
  });
  const tip = document.getElementById('tip');
  document.addEventListener('mouseover', ev => {
    const t = ev.target.closest('[data-tip]');
    if (!t) { tip.hidden = true; return; }
    tip.textContent = t.dataset.tip; tip.hidden = false;
  });
  document.addEventListener('mousemove', ev => {
    if (tip.hidden) return;
    const x = Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
    tip.style.left = x + 'px'; tip.style.top = (ev.clientY + 16) + 'px';
  });
})();
</script>'''
    return body_html, script


CSS = r"""
.hall section { padding:8px 0 44px; border-bottom:1px solid var(--line); margin-bottom:36px; scroll-margin-top:60px; }
.hall section:last-of-type { border-bottom:0; }
.blurb { color:var(--ink2); max-width:75ch; margin:-6px 0 14px; font-size:.95rem; }
.charts { display:grid; grid-template-columns:repeat(auto-fill,minmax(460px,1fr)); gap:14px; }
@media (max-width:560px) { .charts { grid-template-columns:1fr; } }
.chart .metric, .chart .caveat { font-size:.82rem; color:var(--ink2); }
.chart.wide { margin:6px 0 10px; }
.bars { display:flex; flex-direction:column; gap:3px; margin:6px 0; }
.bar-row { display:grid; grid-template-columns:minmax(120px,38%) 1fr 48px; align-items:center; gap:8px; font-size:.8rem; padding:1px 0; cursor:default; }
.bar-label { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; color:var(--ink); }
.bar-track { height:12px; background:transparent; border-left:1px solid var(--line); }
.bar { display:block; height:12px; background:var(--ink2); border-radius:0 4px 4px 0; min-width:2px; }
.bar-val { text-align:right; font-variant-numeric:tabular-nums; color:var(--ink); }
.bar-row:hover .bar { background:var(--ink); }
.hl .bar-row .bar { background:var(--line); } .hl .bar-row.on .bar { background:var(--accent); }
.hl .bar-row.on .bar-label { font-weight:700; }
.scatter { margin:6px 0; } .scatter svg { width:100%; height:auto; display:block; }
.scatter .g { stroke:var(--line); stroke-width:1; } .scatter .g.zero { stroke:var(--muted); }
.scatter .ax { fill:var(--ink2); font-size:11px; } .scatter .axt { fill:var(--ink2); font-size:12px; font-weight:600; }
.scatter .dot { fill:var(--ink2); stroke:var(--surface); stroke-width:2; } .scatter .hit { fill:transparent; }
.scatter .pl { fill:var(--ink); font-size:11px; }
.scatter .pt:hover .dot { fill:var(--ink); }
.hl .scatter .pt .dot { fill:var(--line); } .hl .scatter .pt .pl { fill:var(--muted); }
.hl .scatter .pt.on .dot { fill:var(--accent); } .hl .scatter .pt.on .pl { fill:var(--ink); font-weight:700; }
.filter-row { display:flex; gap:10px; align-items:center; margin:8px 0 16px; font-size:.9rem; }
.filter-row select { font:inherit; font-size:.88rem; padding:6px 10px; border-radius:8px; border:1px solid var(--line); background:var(--surface); color:var(--ink); }
details summary { cursor:pointer; color:var(--accent); font-size:.85rem; font-weight:600; }
details table { width:100%; border-collapse:collapse; font-size:.82rem; margin-top:8px; }
details th, details td { text-align:left; padding:4px 6px; border-bottom:1px solid var(--line); }
details.more { margin-top:18px; }
.tasks { display:flex; flex-direction:column; gap:12px; }
.task { border-left:5px solid var(--teal); }
.task.r-high { border-left-color:var(--dont); } .task.r-mid { border-left-color:#C98B5A; }
.task-head { display:flex; justify-content:space-between; gap:18px; align-items:flex-start; flex-wrap:wrap; }
.task-head h4 { font-size:1.12rem; margin-top:6px; }
.pill { display:inline-block; font-size:.68rem; font-weight:700; text-transform:uppercase; letter-spacing:.1em; padding:2px 8px; border-radius:999px; background:var(--do-bg); color:var(--do); }
.pill.r-high { background:var(--dont-bg); color:var(--dont); } .pill.r-mid { background:#F3E6D8; color:#7A4A1E; }
@media (prefers-color-scheme: dark) { .pill.r-mid { background:#3A2C1D; color:#E5B88A; } }
.facets { display:flex; gap:18px; margin:0; }
.facets div { min-width:84px; } .facets dt { font-size:.66rem; text-transform:uppercase; letter-spacing:.1em; color:var(--ink2); font-weight:700; }
.facets dd { margin:2px 0 0; font-weight:700; font-size:.95rem; }
.strip { position:relative; height:30px; margin:4px 0 2px; border-bottom:1px solid var(--line); }
.strip-ax { position:absolute; inset:auto 0 -16px 0; display:flex; justify-content:space-between; font-size:.66rem; color:var(--ink2); }
.strip-ax i { font-style:normal; }
.rd { position:absolute; top:9px; width:12px; height:12px; margin-left:-6px; border-radius:50%; background:var(--ink2); border:2px solid var(--surface); cursor:default; z-index:1; }
.rd:hover { background:var(--ink); z-index:2; }
.rng { position:absolute; top:14px; height:3px; border-radius:2px; background:var(--muted); opacity:.55; }
.scatter .pl-hide { display:none; }
.scatter .pt:hover .pl-hide, .hl .scatter .pt.on .pl-hide { display:inline; }
.scatter .pt:hover .pl { paint-order:stroke; stroke:var(--surface); stroke-width:4px; }
.hl .rd { background:var(--line); } .hl .rd.on { background:var(--accent); z-index:2; }
.why { font-size:.84rem; color:var(--ink2); margin-top:14px !important; }
.flist li { font-size:.84rem; margin:6px 0; } .flist .rate { font-weight:700; font-variant-numeric:tabular-nums; margin-right:4px; }
.legend-line { font-size:.84rem; color:var(--ink2); display:flex; align-items:center; gap:8px; margin:14px 0; }
.lg-dot { flex:none; width:12px; height:12px; border-radius:50%; background:var(--ink2); display:inline-block; }
.matrix-wrap { overflow-x:auto; margin-top:14px; }
.matrix { border-collapse:separate; border-spacing:2px; font-size:.82rem; min-width:720px; width:100%; }
.matrix th { font-size:.72rem; font-weight:700; color:var(--ink2); text-align:left; padding:6px; vertical-align:bottom; }
.matrix tbody th { color:var(--ink); font-size:.84rem; min-width:170px; }
.matrix td { text-align:center; padding:9px 4px; border-radius:4px; font-variant-numeric:tabular-nums; font-weight:600; }
.matrix td.none { color:var(--muted); font-weight:400; background:transparent; }
.lv1 { background:#F6E9E3; color:var(--ink); } .lv2 { background:#EBC7B8; color:var(--ink); }
.lv3 { background:#D48E74; color:#1D1D1B; } .lv4 { background:#A9432B; color:#FFFFFF; }
@media (prefers-color-scheme: dark) { .lv1 { background:#3A2620; color:var(--ink); } .lv2 { background:#5E3427; color:var(--ink); } .lv3 { background:#9A5440; color:#FFF; } .lv4 { background:#E8957F; color:#1D1D1B; } }
.scale-key { display:flex; gap:6px; flex-wrap:wrap; font-size:.76rem; margin-top:10px; }
.scale-key span { padding:3px 10px; border-radius:4px; }
.concepts { display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:12px; margin-top:14px; }
.tip { position:fixed; z-index:20; max-width:340px; background:var(--ink); color:var(--page); font-size:.8rem; line-height:1.4; padding:7px 10px; border-radius:6px; pointer-events:none; box-shadow:0 4px 14px rgba(0,0,0,.18); }
"""
