"""Build docs/index.html from research/*.json.

    python build.py

Every research/*.json file except overview.json is one workflow tab, ordered by its
"order" field. The build checks every file first and stops if anything is missing.
See CONTRIBUTING.md for the file format.
"""
import html
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
RESEARCH = ROOT / "research"
OUT = ROOT / "docs" / "index.html"
REPO_URL = "https://github.com/CharlesSweetland/ai-at-work"
SITE_URL = "https://charlessweetland.github.io/ai-at-work/"
AUTHOR, AUTHOR_CITE, PUBLISHER, YEAR = "Charles Sweetland", "Sweetland, C.", "Springhead Data Analytics", "2026"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LONG_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
SOURCE_TYPES = {"paper", "news", "report", "policy", "case-study", "blog"}

e = lambda s: html.escape(str(s or ""), quote=True)


def nice_date(d, long=False):
    parts = str(d or "").split("-")
    try:
        if len(parts) >= 2:
            return f"{(LONG_MONTHS if long else MONTHS)[int(parts[1]) - 1]} {parts[0]}"
    except (ValueError, IndexError):
        pass
    return str(d or "")


# ---------------------------------------------------------------- validation

def validate(name, d, errors, warnings):
    def need(obj, key, where):
        if not str(obj.get(key) or "").strip():
            errors.append(f"{name}: {where} is missing '{key}'")

    def check_source(src, where):
        if not isinstance(src, dict):
            errors.append(f"{name}: {where} has no source")
            return
        for k in ("title", "publisher", "url"):
            need(src, k, f"{where} source")
        if src.get("url") and not str(src["url"]).startswith("http"):
            errors.append(f"{name}: {where} source url is not a web address")
        if src.get("type") and src["type"] not in SOURCE_TYPES:
            warnings.append(f"{name}: {where} source type '{src['type']}' is not one of {sorted(SOURCE_TYPES)}")
        if not src.get("date"):
            warnings.append(f"{name}: {where} source has no date")

    if name == "overview":
        for i, x in enumerate(d.get("headline_findings", []), 1):
            need(x, "finding", f"finding {i}")
            check_source(x.get("source"), f"finding {i}")
        for sect in ("cross_cutting_dos", "cross_cutting_donts"):
            for i, x in enumerate(d.get(sect, []), 1):
                need(x, "rule", f"{sect} {i}"); need(x, "why", f"{sect} {i}")
                check_source(x.get("source"), f"{sect} {i}")
        return

    for k in ("domain", "title", "tab", "order", "updated", "summary"):
        if d.get(k) in (None, ""):
            errors.append(f"{name}: missing top-level '{k}'")
    if d.get("domain") and d["domain"] != name:
        errors.append(f"{name}: 'domain' is '{d['domain']}' but the file is {name}.json")
    for i, x in enumerate(d.get("claude_uses", []), 1):
        need(x, "workflow", f"claude_uses {i}"); need(x, "detail", f"claude_uses {i}")
        check_source(x.get("source"), f"claude_uses {i}")
    for i, x in enumerate(d.get("dos", []), 1):
        for k in ("rule", "why", "example"):
            need(x, k, f"dos {i}")
        check_source(x.get("source"), f"dos {i}")
    for i, x in enumerate(d.get("donts", []), 1):
        for k in ("rule", "why", "example"):
            need(x, k, f"donts {i}")
        if x.get("rule") and not x["rule"].startswith(("Don't", "Don’t")):
            warnings.append(f"{name}: donts {i} rule does not start with \"Don't\"")
        check_source(x.get("source"), f"donts {i}")
    for sect in ("claude_uses", "dos", "donts"):
        if not d.get(sect):
            warnings.append(f"{name}: '{sect}' is empty")


def norm(t):
    return str(t or "").replace("’", "'").strip().lower()


def resolve_playbook(pb, domains, overview, errors):
    """Attach the actual do/don't card to each playbook evidence reference."""
    by_key = {d["domain"]: d for d in domains}
    for i, pr in enumerate(pb.get("principles", []), 1):
        for ref in pr.get("evidence", []):
            if ref["domain"] == "overview":
                pools = [("do", overview.get("cross_cutting_dos", [])), ("dont", overview.get("cross_cutting_donts", []))]
            elif ref["domain"] in by_key:
                d = by_key[ref["domain"]]
                pools = [("do", d.get("dos", [])), ("dont", d.get("donts", []))]
            else:
                errors.append(f"playbook: principle {i} cites unknown workflow '{ref['domain']}'")
                continue
            hit = [(k, x) for k, pool in pools for x in pool if norm(x.get("rule")).startswith(norm(ref["match"]))]
            if not hit:
                errors.append(f"playbook: principle {i} cites \"{ref['match']}\" but no {ref['domain']} card has that rule")
            else:
                ref["kind"], ref["item"] = hit[0]


def load():
    errors, warnings, domains, overview, playbook = [], [], [], {}, {}
    for p in sorted(RESEARCH.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as ex:
            errors.append(f"{p.name}: not valid JSON ({ex})")
            continue
        if p.stem == "playbook":
            playbook = d
            continue
        validate(p.stem, d, errors, warnings)
        if p.stem == "overview":
            overview = d
        else:
            domains.append(d)
    domains.sort(key=lambda d: (d.get("order", 999), d.get("title", "")))
    resolve_playbook(playbook, domains, overview, errors)
    for w in warnings:
        print("warning:", w)
    if errors:
        for x in errors:
            print("ERROR:", x)
        sys.exit(f"\n{len(errors)} error(s): fix them and run again. Nothing was written.")
    return domains, overview, playbook


# ---------------------------------------------------------------- rendering

def is_claude(text):
    return "claude" in str(text or "").lower()


class Page:
    def __init__(self):
        self.sources = {}

    def cite(self, src):
        url = src["url"]
        self.sources.setdefault(url, src)
        meta = " · ".join(x for x in [e(src.get("publisher")), e(nice_date(src.get("date")))] if x)
        return (f'<a class="cite" href="{e(url)}" target="_blank" rel="noopener">'
                f'<span class="cite-kind">{e(src.get("type", "source"))}</span>'
                f'<span class="cite-title">{e(src.get("title"))}</span>'
                f'<span class="cite-meta">{meta}</span></a>')

    def rule(self, x, kind, label=None):
        mark = "✓" if kind == "do" else "✕"
        tool = x.get("tool") or ""
        badge = ""
        if kind == "dont" and tool and tool.lower() != "unknown":
            badge = f' <span class="tool{" tool-claude" if is_claude(tool) else ""}">{e(tool)}</span>'
        example = (f'<p class="example"><b>{label}</b> {e(x.get("example"))}{badge}</p>'
                   if x.get("example") else "")
        return (f'<li class="card rule {kind}"><h4><span class="mark" aria-hidden="true">{mark}</span>'
                f'{e(x.get("rule"))}</h4><p>{e(x.get("why"))}</p>{example}{self.cite(x["source"])}</li>')

    def domain_panel(self, d):
        k = e(d["domain"])
        uses = "".join(
            f'<li class="card use"><h4>{e(u["workflow"])}</h4><p>{e(u["detail"])}</p>{self.cite(u["source"])}</li>'
            for u in d.get("claude_uses", []))
        dos = "".join(self.rule(x, "do", "Example.") for x in d.get("dos", []))
        donts = "".join(self.rule(x, "dont", "What happened.") for x in d.get("donts", []))
        counts = (f'{len(d.get("claude_uses", []))} uses · {len(d.get("dos", []))} do’s · '
                  f'{len(d.get("donts", []))} don’ts · updated {nice_date(d.get("updated"), long=True)}')
        return f'''
<section class="panel" id="panel-{k}" data-tab="{k}" role="tabpanel" aria-labelledby="tab-{k}">
  <header class="panel-head">
    <p class="eyebrow">{e(counts)}</p>
    <h2>{e(d["title"])}</h2>
    <p class="lede">{e(d.get("summary"))}</p>
  </header>
  <h3 class="sub">How Claude is being used</h3>
  <ul class="uses">{uses}</ul>
  <div class="dd">
    <div><h3 class="sub sub-do">Do</h3><ul class="rules">{dos}</ul></div>
    <div><h3 class="sub sub-dont">Don’t</h3><ul class="rules">{donts}</ul></div>
  </div>
</section>'''

    def overview_panel(self, ov, domains):
        findings = "".join(f'<li class="card finding"><p>{e(f["finding"])}</p>{self.cite(f["source"])}</li>'
                           for f in ov.get("headline_findings", []))
        gdos = "".join(self.rule(x, "do") for x in ov.get("cross_cutting_dos", []))
        gdonts = "".join(self.rule(x, "dont") for x in ov.get("cross_cutting_donts", []))
        tiles = "".join(
            f'<li><a class="tile" href="#{e(d["domain"])}"><h4>{e(d["title"])}</h4>'
            f'<p>{e(d.get("summary", "").split(". ")[0].rstrip("."))}.</p>'
            f'<span class="tile-n">{len(d.get("claude_uses", []))} uses · {len(d.get("dos", []))} do’s · '
            f'{len(d.get("donts", []))} don’ts →</span></a></li>'
            for d in domains)
        return f'''
<section class="panel" id="panel-overview" data-tab="overview" role="tabpanel" aria-labelledby="tab-overview">
  <h3 class="sub">Start here</h3>
  <ul class="tiles starts">
    <li><a class="tile" href="#practice"><h4>Best practice: the playbook</h4><p>Five questions to ask before you start, how much checking each kind of task needs, and nine principles drawn from every case on this site.</p><span class="tile-n">Read the playbook →</span></a></li>
    <li><a class="tile" href="hallucinations.html"><h4>Hallucination risk</h4><p>How often today’s models make things up, which kinds of work are riskiest, and how the tools compare.</p><span class="tile-n">See the risk page →</span></a></li>
    <li><a class="tile" href="grilling.html"><h4>Grilling experiment</h4><p>Does an AI that interviews you first get closer to what you need? A simulated test of Claude Opus 5.5, with the costs as well as the gains.</p><span class="tile-n">See the experiment →</span></a></li>
  </ul>
  <h3 class="sub">Pick a workflow</h3>
  <ul class="tiles">{tiles}</ul>
  <header class="panel-head">
    <p class="eyebrow">Across all work</p>
    <h2>The big picture</h2>
    <p class="lede">What Anthropic’s own usage research says about how people use Claude at work.</p>
  </header>
  <ul class="findings">{findings}</ul>
  <div class="dd">
    <div><h3 class="sub sub-do">Do, whatever the job</h3><ul class="rules">{gdos}</ul></div>
    <div><h3 class="sub sub-dont">Don’t, whatever the job</h3><ul class="rules">{gdonts}</ul></div>
  </div>
</section>'''

    def playbook_panel(self, pb, domains):
        titles = {d["domain"]: d.get("tab", d["title"]) for d in domains}
        titles["overview"] = "Overview"
        pre = "".join(f'<li class="card pre"><span class="pre-n">{i}</span><h4>{e(x["q"])}</h4><p>{e(x["hint"])}</p></li>'
                      for i, x in enumerate(pb.get("preflight", []), 1))
        ladder = "".join(f'<li class="card rung rung-{i}"><h4>{e(x["level"])}</h4><p class="muted">{e(x["examples"])}</p>'
                         f'<p><b>Oversight.</b> {e(x["oversight"])}</p></li>'
                         for i, x in enumerate(pb.get("ladder", []), 1))
        principles = ""
        for i, pr in enumerate(pb.get("principles", []), 1):
            steps = "".join(f"<li>{e(t)}</li>" for t in pr.get("steps", []))
            ev = ""
            for ref in pr.get("evidence", []):
                x, kind = ref["item"], ref["kind"]
                src = x["source"]
                self.sources.setdefault(src["url"], src)
                ev += (f'<li class="ev ev-{kind}"><span class="mark" aria-hidden="true">{"✓" if kind == "do" else "✕"}</span>'
                       f'<span><a class="ev-rule" href="#{e(ref["domain"])}">{e(x["rule"])}</a> '
                       f'<span class="muted">· {e(titles.get(ref["domain"], ref["domain"]))} · </span>'
                       f'<a class="ev-src" href="{e(src["url"])}" target="_blank" rel="noopener">{e(src.get("publisher"))}</a></span></li>')
            principles += (f'<li class="card principle"><div class="pr-n">{i:02d}</div><div class="pr-body">'
                           f'<h4>{e(pr["title"])}</h4><p>{e(pr["summary"])}</p>'
                           f'<div class="pr-cols"><div><h5>In practice</h5><ul class="steps">{steps}</ul></div>'
                           f'<div><h5>The evidence</h5><ul class="evs">{ev}</ul></div></div></div></li>')
        return f'''
<section class="panel" id="panel-practice" data-tab="practice" role="tabpanel" aria-labelledby="tab-practice">
  <header class="panel-head">
    <p class="eyebrow">{len(pb.get("principles", []))} principles · updated {nice_date(pb.get("updated"), long=True)}</p>
    <h2>Best practice: the playbook</h2>
    <p class="lede">{e(pb.get("intro"))}</p>
  </header>
  <h3 class="sub">Before you start: five questions</h3>
  <ol class="preflight">{pre}</ol>
  <h3 class="sub">Match the checking to the stakes</h3>
  <ul class="ladder">{ladder}</ul>
  <h3 class="sub">The principles</h3>
  <ol class="principles">{principles}</ol>
</section>'''

    def method_panel(self):
        items = sorted(self.sources.values(),
                       key=lambda s: (str(s.get("publisher", "")).lower(), str(s.get("title", ""))))
        src = "".join(
            f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s.get("title"))}</a> '
            f'<span class="muted">— {", ".join(x for x in [e(s.get("publisher")), e(nice_date(s.get("date")))] if x)}</span></li>'
            for s in items)
        return f'''
<section class="panel" id="panel-sources" data-tab="sources" role="tabpanel" aria-labelledby="tab-sources">
  <header class="panel-head">
    <p class="eyebrow">Read this before relying on it</p>
    <h2>How this was put together</h2>
  </header>
  <ul class="method">
    <li>Sources were found by web search and each link was checked when it was added. Anthropic’s own reports and customer stories are a vendor talking about its product: useful for <i>how</i> Claude is used, not proof that it works.</li>
    <li>The cautionary cases involve many AI tools, not only Claude. Where a case names a tool, the card says which. A tool’s mistake usually says more about the workflow around it than about the tool.</li>
    <li>This is a guide, not legal, medical or financial advice. Check your own regulator, employer and publisher policies, which change often.</li>
    <li>The research and drafting were done with Claude and then reviewed. This is a living guide: workflows and cases are added over time. Corrections and suggestions are welcome as <a href="{REPO_URL}/issues">issues</a>, and the <a href="{REPO_URL}/blob/main/CONTRIBUTING.md">contributing guide</a> explains the standard each entry has to meet.</li>
  </ul>
  <h2 class="src-h">Sources ({len(self.sources)})</h2>
  <ul class="sources">{src}</ul>
</section>'''


def render(domains, ov, pb):
    pg = Page()
    panels = pg.overview_panel(ov, domains) + (pg.playbook_panel(pb, domains) if pb else "") + "".join(pg.domain_panel(d) for d in domains)
    panels += pg.method_panel()  # last, so it lists every source

    tabs = [("overview", "Overview")] + ([("practice", "Best practice")] if pb else []) + [(d["domain"], d["tab"]) for d in domains] + [("sources", "Sources")]
    tabbar = "".join(f'<a role="tab" id="tab-{e(k)}" href="#{e(k)}" aria-controls="panel-{e(k)}">{e(t)}</a>'
                     for k, t in tabs)
    updated = max([str(d.get("updated", "")) for d in domains] + [""])
    n = lambda key: sum(len(d.get(key, [])) for d in domains)

    body = (GUIDE_BODY
            .replace("{{tabs}}", tabbar).replace("{{panels}}", panels)
            .replace("{{updated}}", nice_date(updated, long=True))
            .replace("{{n_domains}}", str(len(domains))).replace("{{n_uses}}", str(n("claude_uses")))
            .replace("{{n_dos}}", str(n("dos"))).replace("{{n_donts}}", str(n("donts")))
            .replace("{{n_sources}}", str(len(pg.sources))).replace("{{repo}}", REPO_URL)
            .replace("{{year}}", str(date.today().year)))
    return shell("index.html", "AI at work: the do’s, the don’ts, and how Claude is really used",
                 "A Springhead Data field guide: evidence-backed do’s and don’ts for using AI across research, software, "
                 "law, healthcare, education, journalism, consulting and security, with real cases and how Claude is "
                 "used in each workflow.", body, GUIDE_SCRIPT)


CSS = r"""/* Springhead Data brand: ink #1D1D1B, teal #8FC9CB, blue #60B4D0, eggshell #EFF0E7;
   derived deep blue #2A758E, muted #5F605B. Teal and blue are decorative and never carry text on light. */
:root {
  --page:#EFF0E7; --surface:#FAFAF6; --ink:#1D1D1B; --ink2:#5F605B; --muted:#85867F; --line:#DCDDD2;
  --accent:#2A758E; --teal:#8FC9CB; --blue:#60B4D0;
  --do:#2A758E; --do-bg:#DDEDEE; --dont:#A9432B; --dont-bg:#F3E1DA;
  --sans:"Helvetica Neue",Helvetica,Arial,"Liberation Sans",sans-serif;
}
img.mk-dark { display:none !important; }
@media (prefers-color-scheme: dark) {
  :root { --page:#1A1A19; --surface:#232320; --ink:#EFF0E7; --ink2:#A6A89D; --muted:#85867F; --line:#36372F;
    --accent:#8FC9CB; --do:#8FC9CB; --do-bg:#1F3335; --dont:#E8957F; --dont-bg:#3A231D; }
  img.mk-light { display:none !important; } img.mk-dark { display:block !important; }
}
* { box-sizing:border-box; }
body { margin:0; background:var(--page); color:var(--ink); font:400 16px/1.55 var(--sans); -webkit-font-smoothing:antialiased; }
a { color:var(--accent); }
.wrap { max-width:1120px; margin:0 auto; padding:0 24px; }
.brandbar { display:flex; align-items:center; justify-content:space-between; gap:16px; padding-top:22px; padding-bottom:18px; border-bottom:1px solid var(--line); }
.brandbar img { height:44px; width:auto; display:block; }
.sitenav { display:flex; gap:4px; }
.sitenav a { text-decoration:none; color:var(--ink2); font-size:.88rem; font-weight:600; padding:7px 12px; border-radius:8px; }
.sitenav a:hover { color:var(--ink); background:var(--surface); }
.sitenav a[aria-current="page"] { color:var(--ink); background:var(--surface); box-shadow:inset 0 -3px 0 var(--blue); }
ol { list-style:none; margin:0; padding:0; }
.preflight { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:12px; }
.pre-n { font-size:1.6rem; font-weight:700; line-height:1; color:var(--teal); }
.ladder { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
@media (max-width:820px) { .ladder { grid-template-columns:1fr; } }
.rung { border-top:4px solid var(--teal); } .rung-2 { border-top-color:var(--blue); } .rung-3 { border-top-color:var(--accent); }
.principles { display:flex; flex-direction:column; gap:14px; }
.principle { flex-direction:row; gap:18px; padding:20px 22px; }
.pr-n { font-size:2rem; font-weight:700; line-height:1; color:var(--teal); flex:none; width:2.2ch; }
.pr-body { display:flex; flex-direction:column; gap:10px; flex:1; min-width:0; }
.pr-body > h4 { font-size:1.15rem; }
.pr-body > p { max-width:80ch; }
.pr-cols { display:grid; grid-template-columns:1fr 1.3fr; gap:24px; margin-top:4px; }
@media (max-width:820px) { .pr-cols { grid-template-columns:1fr; } .principle { flex-direction:column; gap:8px; } }
h5 { margin:0 0 8px; font-size:.7rem; text-transform:uppercase; letter-spacing:.13em; color:var(--ink2); }
.steps li { position:relative; padding-left:16px; margin:0 0 6px; font-size:.92rem; }
.steps li::before { content:""; position:absolute; left:0; top:.6em; width:7px; height:3px; background:var(--teal); }
.evs li { display:flex; gap:8px; align-items:baseline; margin:0 0 7px; font-size:.86rem; }
.evs .mark { width:18px; height:18px; font-size:.62rem; transform:translateY(3px); }
.ev-do .mark { background:var(--do-bg); color:var(--do); } .ev-dont .mark { background:var(--dont-bg); color:var(--dont); }
.ev-rule { color:var(--ink); font-weight:600; text-decoration:none; } .ev-rule:hover { text-decoration:underline; }
.ev-src { font-size:.8rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.13em; font-size:.72rem; font-weight:700; color:var(--accent); margin:0; }
.hero { padding-top:44px; padding-bottom:32px; }
h1 { font:700 clamp(2rem,4.6vw,3.2rem)/1.08 var(--sans); letter-spacing:-.02em; margin:.25em 0 .4em; max-width:20ch; }
.dek { font-size:1.15rem; color:var(--ink2); max-width:64ch; margin:0 0 26px; }
.stats { display:flex; flex-wrap:wrap; gap:30px; list-style:none; margin:0; padding:0; }
.stats li { border-left:3px solid var(--teal); padding-left:12px; }
.stats b { display:block; font-size:1.8rem; line-height:1; font-weight:700; }
.stats span { color:var(--ink2); font-size:.82rem; }
.tabbar { position:sticky; top:0; z-index:5; background:var(--page); border-bottom:1px solid var(--line); }
.tabbar .wrap { display:flex; align-items:center; gap:12px; }
.tabs { display:flex; gap:2px; overflow-x:auto; scrollbar-width:none; flex:1; }
.tabs a { white-space:nowrap; text-decoration:none; color:var(--ink2); font-size:.9rem; font-weight:500; padding:14px 9px 12px; border-bottom:3px solid transparent; }
.tabs a:hover { color:var(--ink); }
.tabs a[aria-selected="true"] { color:var(--ink); font-weight:700; border-bottom-color:var(--blue); }
.tabbar input { flex:none; width:170px; font:inherit; font-size:.88rem; padding:7px 12px; border-radius:8px; border:1px solid var(--line); background:var(--surface); color:var(--ink); }
@media (max-width:760px) { .sitenav a { padding:6px 8px; font-size:.82rem; } .tabbar .wrap { flex-wrap:wrap; gap:0; } .tabs { flex:1 0 100%; } .tabbar input { width:100%; margin:10px 0 0; order:-1; } .brandbar .eyebrow { display:none; } }
main { padding-top:36px; padding-bottom:56px; }
.panel { padding-bottom:24px; }
.js .panel { display:none; } .js .panel.on { display:block; }
.js.searching .panel { display:block; } .js.searching .panel.empty { display:none; }
.panel-head { margin:0 0 6px; }
.panel + .panel { border-top:1px solid var(--line); padding-top:32px; }
.js:not(.searching) .panel + .panel { border-top:0; padding-top:0; }
h2 { font:700 clamp(1.6rem,3vw,2.2rem)/1.15 var(--sans); letter-spacing:-.01em; margin:.2em 0 .35em; }
.lede { font-size:1.08rem; max-width:72ch; margin:0; }
h3.sub { font-size:.76rem; text-transform:uppercase; letter-spacing:.13em; font-weight:700; color:var(--ink2); margin:34px 0 14px; }
h3.sub-do { color:var(--do); } h3.sub-dont { color:var(--dont); }
ul { list-style:none; margin:0; padding:0; }
.card { background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:16px 18px; display:flex; flex-direction:column; gap:8px; }
.card h4 { margin:0; font-size:1rem; line-height:1.35; }
.card p { margin:0; font-size:.94rem; }
.tiles { display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:12px; margin-bottom:44px; }
.tile { display:flex; flex-direction:column; gap:8px; height:100%; text-decoration:none; color:var(--ink); background:var(--surface); border:1px solid var(--line); border-top:3px solid var(--teal); border-radius:10px; padding:16px 18px; }
.tile:hover { border-color:var(--ink2); border-top-color:var(--blue); }
.tile h4 { margin:0; font-size:1.05rem; }
.tile p { margin:0; font-size:.88rem; color:var(--ink2); flex:1; }
.tile-n { font-size:.78rem; font-weight:700; color:var(--accent); }
.findings { display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:12px; margin-top:22px; }
.finding p { font-size:1rem; line-height:1.45; }
.uses { display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:12px; }
.use { border-left:3px solid var(--teal); }
.dd { display:grid; grid-template-columns:1fr 1fr; gap:28px; }
@media (max-width:820px) { .dd { grid-template-columns:1fr; } }
.rules { display:flex; flex-direction:column; gap:12px; }
.rule h4 { display:flex; gap:10px; align-items:baseline; }
.mark { flex:none; width:22px; height:22px; border-radius:50%; display:inline-grid; place-items:center; font-size:.74rem; font-weight:700; transform:translateY(2px); }
.do { border-top:3px solid var(--do); } .do .mark { background:var(--do-bg); color:var(--do); }
.dont { border-top:3px solid var(--dont); } .dont .mark { background:var(--dont-bg); color:var(--dont); }
.example { color:var(--ink2); } .example b { color:var(--ink); }
.tool { display:inline-block; font-size:.7rem; font-weight:700; padding:1px 8px; border-radius:999px; border:1px solid var(--line); color:var(--ink2); white-space:nowrap; }
.tool-claude { border-color:var(--accent); color:var(--accent); }
a.cite { display:flex; flex-direction:column; gap:1px; text-decoration:none; color:var(--ink); font-size:.8rem; border-top:1px dashed var(--line); padding-top:8px; margin-top:auto; }
a.cite:hover .cite-title { text-decoration:underline; }
.cite-kind { text-transform:uppercase; letter-spacing:.1em; font-size:.64rem; font-weight:700; color:var(--accent); }
.cite-title { font-weight:700; }
.cite-meta { color:var(--ink2); }
.method { max-width:74ch; margin-top:14px; }
.method li { margin:0 0 10px; padding-left:18px; position:relative; }
.method li::before { content:""; position:absolute; left:0; top:.65em; width:8px; height:3px; background:var(--teal); }
.src-h { margin-top:36px; }
.sources { columns:2 340px; column-gap:36px; font-size:.86rem; margin-top:12px; }
.sources li { break-inside:avoid; margin:0 0 8px; }
.muted { color:var(--ink2); }
.hide { display:none !important; }
.searchnote { display:none; color:var(--ink2); font-size:.9rem; margin:0 0 18px; }
.searching .searchnote { display:block; }
.searching .tiles, .searching h3.sub:has(+ .tiles) { display:none; }
.starts { margin-bottom:28px; } .starts .tile { border-top-color:var(--accent); }
footer { border-top:1px solid var(--line); padding:26px 0 56px; color:var(--ink2); font-size:.86rem; }
footer .wrap { display:flex; justify-content:space-between; align-items:flex-end; gap:24px; }
footer p { margin:0 0 4px; max-width:640px; }
footer img { height:32px; width:auto; display:block; flex:none; }
@media (max-width:720px) { footer .wrap { flex-direction:column; align-items:flex-start; } }
.citebox { border-top:1px solid var(--line); padding-top:28px; padding-bottom:30px; }
.citebox h2 { font-size:1.3rem; }
.citebox > p { max-width:78ch; font-size:.92rem; color:var(--ink2); margin:0 0 14px; }
.cite-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
@media (max-width:820px) { .cite-grid { grid-template-columns:1fr; } }
.cite-item { background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:14px 16px; display:flex; flex-direction:column; gap:8px; }
.cite-text { margin:0; font-size:.9rem; overflow-wrap:anywhere; }
.copy { align-self:flex-start; font:inherit; font-size:.8rem; font-weight:600; padding:5px 12px; border-radius:7px; border:1px solid var(--line); background:var(--page); color:var(--ink); cursor:pointer; }
.copy:hover { border-color:var(--ink2); }
.cite-extra { font-size:.86rem; color:var(--ink2); margin:14px 0 0; max-width:78ch; }
"""

FOOTER = """
<footer>
  <div class="wrap">
    <div>
      <p><b>Springhead Data Analytics.</b> Research and design by Springhead Data. A living guide, added to over time: suggest a case or correction on <a href="{{repo}}/issues">GitHub</a>.</p>
      <p>© {{year}} {{author}}, {{publisher}}. Text and data <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · code MIT · the Springhead Data name and logo are not covered by either licence. Not affiliated with Anthropic.</p>
    </div>
    <img class="mk-light" src="brand/springhead-logo.png" alt=""><img class="mk-dark" src="brand/springhead-logo-light.png" alt="">
  </div>
</footer>"""

PAGES = [("index.html", "Field guide"), ("hallucinations.html", "Hallucination risk"), ("grilling.html", "Grilling experiment")]
BUILT_PAGES = {"index.html"}  # pages added here as they are built, so the nav never links to a missing page


def cite_box(filename, title, credits=""):
    """'Cite and reuse' block shown above the footer on every page."""
    url = SITE_URL + ("" if filename == "index.html" else filename)
    stop = "" if title.endswith(("?", "!", ".")) else "."
    ref = (f'{e(AUTHOR_CITE)} ({YEAR}) <i>{e(title)}</i>{stop} {e(PUBLISHER)}. Available at: '
           f'<a href="{e(url)}">{e(url)}</a> (Accessed: <span class="acc">day month year</span>).')
    credit = (f'“{e(title)}” by {e(AUTHOR)}, {e(PUBLISHER)}, licensed under CC BY 4.0. '
              f'<a href="{e(url)}">{e(url)}</a>')
    extra = f'<p class="cite-extra">{credits}</p>' if credits else ""
    return f'''
<section class="wrap citebox" id="cite" aria-labelledby="cite-h">
  <h2 id="cite-h">Cite and reuse this page</h2>
  <p>You’re free to share and adapt this page, including commercially, under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Credit it as below, link to it, and say if you changed anything. For a finding from a linked study or case, cite that source directly: linked sources belong to their owners. The Springhead Data name and logo are not covered by the licence.</p>
  <div class="cite-grid">
    <div class="cite-item"><h5>To reference it (Harvard style)</h5><p class="cite-text">{ref}</p><button type="button" class="copy">Copy</button></div>
    <div class="cite-item"><h5>To credit it when you reuse it</h5><p class="cite-text">{credit}</p><button type="button" class="copy">Copy</button></div>
  </div>
  {extra}
</section>'''


CITE_SCRIPT = r"""<script>
(() => {
  const d = new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  document.querySelectorAll('.citebox .acc').forEach(n => n.textContent = d);
  document.querySelectorAll('.citebox .copy').forEach(b => b.addEventListener('click', async () => {
    const t = b.parentElement.querySelector('.cite-text').innerText.trim();
    try { await navigator.clipboard.writeText(t); b.textContent = 'Copied'; }
    catch { b.textContent = 'Select and copy'; }
    setTimeout(() => b.textContent = 'Copy', 2000);
  }));
})();
</script>"""


def shell(filename, title, description, body, script="", extra_css="", credits=""):
    current = ' aria-current="page"'
    nav = "".join(f'<a href="{f}"{current if f == filename else ""}>{e(t)}</a>'
                  for f, t in PAGES if f in BUILT_PAGES or f == filename)
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Springhead Data</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<link rel="icon" type="image/png" href="brand/springhead-icon.png">
<script>document.documentElement.classList.add('js')</script>
<style>
{CSS}{extra_css}
</style>
</head>
<body>
<div class="wrap brandbar">
  <a href="index.html" aria-label="Springhead Data"><img class="mk-light" src="brand/springhead-logo.png" alt="Springhead Data Analytics"><img class="mk-dark" src="brand/springhead-logo-light.png" alt="Springhead Data Analytics"></a>
  <nav class="sitenav" aria-label="Pages">{nav}</nav>
</div>
{body}
{cite_box(filename, title, credits)}
{FOOTER.replace("{{repo}}", REPO_URL).replace("{{year}}", YEAR).replace("{{author}}", e(AUTHOR)).replace("{{publisher}}", e(PUBLISHER))}
{script}
{CITE_SCRIPT}
</body>
</html>
"""


GUIDE_BODY = r"""<header class="wrap hero">
  <p class="eyebrow">Springhead Data · AI in practice</p>
  <h1>AI at work: the do’s, the don’ts, and how Claude is really used</h1>
  <p class="dek">Pick a kind of work to see what people are actually doing with Claude, the habits that pay off, and the mistakes that made the news. Every point links to a paper, policy, report or news story.</p>
  <ul class="stats">
    <li><b>{{n_domains}}</b><span>workflows</span></li>
    <li><b>{{n_uses}}</b><span>ways Claude is used</span></li>
    <li><b>{{n_dos}}</b><span>do’s</span></li>
    <li><b>{{n_donts}}</b><span>don’ts, with real cases</span></li>
    <li><b>{{n_sources}}</b><span>sources</span></li>
  </ul>
</header>

<nav class="tabbar" aria-label="Workflows">
  <div class="wrap">
    <div class="tabs" role="tablist">{{tabs}}</div>
    <input id="q" type="search" placeholder="Search every tab" aria-label="Search every tab">
  </div>
</nav>

<main class="wrap">
  <p class="searchnote" id="searchnote" aria-live="polite"></p>
  {{panels}}
</main>

"""

GUIDE_SCRIPT = r"""<script>
(() => {
  const root = document.documentElement;
  const panels = [...document.querySelectorAll('.panel')];
  const tabs = [...document.querySelectorAll('.tabs a')];
  const keys = panels.map(p => p.dataset.tab);
  const q = document.getElementById('q');
  const note = document.getElementById('searchnote');

  function show(key, scroll) {
    if (!keys.includes(key)) key = 'overview';
    panels.forEach(p => p.classList.toggle('on', p.dataset.tab === key));
    tabs.forEach(a => {
      const on = a.getAttribute('href') === '#' + key;
      a.setAttribute('aria-selected', on);
      if (on) a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    });
    if (scroll) {
      const top = document.querySelector('.tabbar').offsetTop;
      if (window.scrollY > top) window.scrollTo({ top });
    }
  }
  window.addEventListener('hashchange', () => { if (q.value) { q.value = ''; search(); } show(location.hash.slice(1), true); });
  show(location.hash.slice(1), false);

  function search() {
    const t = q.value.trim().toLowerCase();
    root.classList.toggle('searching', !!t);
    let total = 0;
    panels.forEach(p => {
      let n = 0;
      p.querySelectorAll('.card').forEach(c => {
        const hit = !t || c.textContent.toLowerCase().includes(t);
        c.classList.toggle('hide', !hit);
        if (hit && t) n++;
      });
      p.querySelectorAll('.dd > div, .uses, .findings').forEach(g => {
        const h = g.matches('.dd > div') ? g : g.previousElementSibling;
        const any = !t || g.querySelector('.card:not(.hide)');
        g.classList.toggle('hide', !any);
        if (h && h.matches('h3.sub') && !g.matches('.dd > div')) h.classList.toggle('hide', !any);
      });
      p.classList.toggle('empty', !!t && n === 0);
      total += n;
    });
    note.textContent = t ? `${total} card${total === 1 ? '' : 's'} match “${q.value.trim()}” across every tab. Clear the search to go back to tabs.` : '';
  }
  q.addEventListener('input', search);
})();
</script>
"""

def build_hallucinations(bench, tasks):
    import hallucinations as hp
    pg = Page()
    helpers = {"e": e, "cite": pg.cite, "nice_date": nice_date, "repo": REPO_URL,
               "register": lambda src: pg.sources.setdefault(src["url"], src)}
    body, script = hp.render(bench, tasks, helpers)
    html_out = shell("hallucinations.html", "Hallucination risk: which models, and which work",
                     "How often AI models make things up, across the main benchmarks and by kind of work: legal citations, "
                     "references, medical answers, news, code and more. A Springhead Data guide.",
                     body, script, extra_css=hp.CSS)
    (OUT.parent / "hallucinations.html").write_text(html_out, encoding="utf-8")
    return len(bench["benchmarks"]), len(tasks["tasks"])


def build_grilling(briefs, scored):
    import grilling as gp
    errors = gp.validate(briefs, scored)
    if errors:
        sys.exit("\n".join(errors))
    body, script, st = gp.render(briefs, scored, {"e": e, "repo": REPO_URL})
    credits = ('The grilling skill tested here is by Matt Pocock, from '
               '<a href="https://github.com/mattpocock/skills">mattpocock/skills</a>, used under the MIT licence. '
               'Our adapted copy and its licence notice are in the '
               f'<a href="{REPO_URL}/tree/main/experiments/grilling-sim">experiment folder</a>.')
    html_out = shell("grilling.html", "Does grilling help AI arrive at the right answer?",
                     "A simulated experiment: Claude Opus 5.5 on twelve vague requests, with plain prompts and with a "
                     "grilling skill that interviews the user first. Blind-judged. A Springhead Data guide.",
                     body, script, extra_css=gp.CSS, credits=credits)
    (OUT.parent / "grilling.html").write_text(html_out, encoding="utf-8")
    return st


if __name__ == "__main__":
    import hallucinations as hp
    bench, tasks = hp.load()
    if bench and tasks:
        BUILT_PAGES.add("hallucinations.html")
    import grilling as gp
    briefs, scored = gp.load()
    if briefs and scored:
        BUILT_PAGES.add("grilling.html")
    domains, overview, playbook = load()
    OUT.write_text(render(domains, overview, playbook), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(domains)} workflow tabs")
    if bench and tasks:
        nb, nt = build_hallucinations(bench, tasks)
        print(f"wrote docs/hallucinations.html: {nb} benchmarks, {nt} kinds of work")
    else:
        print("skipped docs/hallucinations.html: research/hallucination/ data not found")
    if briefs and scored:
        st = build_grilling(briefs, scored)
        print(f"wrote docs/grilling.html: {st['n']} briefs; missed plain {st['plain_opus_missed']}/{st['plain_sonnet_missed']}, "
              f"grill {st['grill_opus_missed']}/{st['grill_sonnet_missed']} of {st['n_req']}")
    else:
        print("skipped docs/grilling.html: experiments/grilling-sim/ data not found")
