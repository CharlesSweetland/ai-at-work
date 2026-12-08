"""Build docs/index.html from research/*.json.

Run: python build.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
RESEARCH = ROOT / "research"
OUT = ROOT / "docs" / "index.html"

DOMAIN_ORDER = ["research", "software", "law", "healthcare", "education",
                "journalism", "consulting", "security"]
SHORT = {"research": "Research", "software": "Software", "law": "Law", "healthcare": "Healthcare",
         "education": "Education", "journalism": "Journalism", "consulting": "Finance & consulting",
         "security": "Cybersecurity"}
REPO_URL ="https://github.com/CharlesSweetland/ai-at-work"
UPDATED = "December 2026"

e = lambda s: html.escape(str(s or ""), quote=True)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def nice_date(d):
    d = str(d or "")
    parts = d.split("-")
    try:
        if len(parts) >= 2:
            return f"{MONTHS[int(parts[1]) - 1]} {parts[0]}"
    except (ValueError, IndexError):
        pass
    return d


def cite(src, all_sources):
    if not src or not src.get("url"):
        return ""
    url = src["url"]
    if url not in all_sources:
        all_sources[url] = src
    meta = " · ".join(x for x in [e(src.get("publisher")), e(nice_date(src.get("date")))] if x)
    kind = e(src.get("type", ""))
    return (f'<a class="cite" href="{e(url)}" target="_blank" rel="noopener">'
            f'<span class="cite-kind">{kind}</span>'
            f'<span class="cite-title">{e(src.get("title"))}</span>'
            f'<span class="cite-meta">{meta}</span></a>')


def load():
    domains = []
    for key in DOMAIN_ORDER:
        p = RESEARCH / f"{key}.json"
        if p.exists():
            domains.append(json.loads(p.read_text(encoding="utf-8")))
    ov = RESEARCH / "overview.json"
    overview = json.loads(ov.read_text(encoding="utf-8")) if ov.exists() else {}
    return domains, overview


def claude_badge(text):
    return "claude" in str(text or "").lower()


def render_domain(d, srcs):
    key = e(d["domain"])
    uses = "".join(
        f'<li class="use"><h4>{e(u.get("workflow"))}</h4><p>{e(u.get("detail"))}</p>{cite(u.get("source"), srcs)}</li>'
        for u in d.get("claude_uses", []))
    dos = "".join(
        f'<li class="rule do"><h4><span class="mark" aria-hidden="true">✓</span>{e(x.get("rule"))}</h4>'
        f'<p>{e(x.get("why"))}</p>'
        f'<p class="example"><b>Example.</b> {e(x.get("example"))}</p>{cite(x.get("source"), srcs)}</li>'
        for x in d.get("dos", []))
    donts = ""
    for x in d.get("donts", []):
        tool = x.get("tool") or ""
        badge = (f'<span class="tool{" tool-claude" if claude_badge(tool) else ""}">{e(tool)}</span>'
                 if tool and tool.lower() != "unknown" else "")
        donts += (f'<li class="rule dont" data-claude="{"1" if claude_badge(tool) else "0"}">'
                  f'<h4><span class="mark" aria-hidden="true">✕</span>{e(x.get("rule"))}</h4>'
                  f'<p>{e(x.get("why"))}</p>'
                  f'<p class="example"><b>What happened.</b> {e(x.get("example"))} {badge}</p>'
                  f'{cite(x.get("source"), srcs)}</li>')
    return f'''
<section class="domain" id="{key}">
  <header class="domain-head">
    <p class="eyebrow">Workflow</p>
    <h2>{e(d.get("title"))}</h2>
    <p class="lede">{e(d.get("summary"))}</p>
  </header>
  <h3 class="sub">How Claude is being used</h3>
  <ul class="uses">{uses}</ul>
  <div class="dd">
    <div><h3 class="sub sub-do">Do</h3><ul class="rules">{dos}</ul></div>
    <div><h3 class="sub sub-dont">Don’t</h3><ul class="rules">{donts}</ul></div>
  </div>
</section>'''


def render(domains, overview):
    srcs = {}
    nav = "".join(f'<a href="#{e(d["domain"])}">{e(SHORT.get(d["domain"], d["title"]))}</a>' for d in domains)
    findings = "".join(
        f'<li><p>{e(f.get("finding"))}</p>{cite(f.get("source"), srcs)}</li>'
        for f in overview.get("headline_findings", []))
    gdos = "".join(
        f'<li class="rule do"><h4><span class="mark" aria-hidden="true">✓</span>{e(x.get("rule"))}</h4><p>{e(x.get("why"))}</p>{cite(x.get("source"), srcs)}</li>'
        for x in overview.get("cross_cutting_dos", []))
    gdonts = "".join(
        f'<li class="rule dont"><h4><span class="mark" aria-hidden="true">✕</span>{e(x.get("rule"))}</h4><p>{e(x.get("why"))}</p>{cite(x.get("source"), srcs)}</li>'
        for x in overview.get("cross_cutting_donts", []))
    body = "".join(render_domain(d, srcs) for d in domains)

    n_dos = sum(len(d.get("dos", [])) for d in domains)
    n_donts = sum(len(d.get("donts", [])) for d in domains)
    n_uses = sum(len(d.get("claude_uses", [])) for d in domains)

    src_items = sorted(srcs.values(), key=lambda s: (str(s.get("publisher", "")).lower(), str(s.get("title", ""))))
    src_list = "".join(
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s.get("title"))}</a> '
        f'<span class="muted">— {", ".join(x for x in [e(s.get("publisher")), e(nice_date(s.get("date")))] if x)}</span></li>'
        for s in src_items)

    return TEMPLATE.format(
        nav=nav, findings=findings, gdos=gdos, gdonts=gdonts, body=body,
        n_domains=len(domains), n_dos=n_dos, n_donts=n_donts, n_uses=n_uses,
        n_sources=len(srcs), sources=src_list, repo=REPO_URL, updated=UPDATED)


TEMPLATE = r'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI at work: the do’s, the don’ts, and how Claude is really used</title>
<meta name="description" content="Evidence-backed do’s and don’ts for using AI across research, software, law, healthcare, education, journalism, consulting and security — with real cases and how Claude is used in each workflow.">
<style>
:root {{
  --bg:#f7f5f0; --paper:#fffdf8; --ink:#1d1c1a; --muted:#6b675f; --line:#e3ded3;
  --do:#1f6b45; --do-bg:#e8f2ec; --dont:#a63a22; --dont-bg:#f8e9e4; --accent:#b4572c;
  --serif: "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  --sans: ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
}}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#16150f; --paper:#1f1d18; --ink:#ece8df; --muted:#a39e93; --line:#35322b;
    --do:#7fc79e; --do-bg:#1d2b23; --dont:#ee9a83; --dont-bg:#33201b; --accent:#e49a6f; }}
}}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; scroll-padding-top:64px; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 var(--sans); }}
a {{ color:inherit; }}
.wrap {{ max-width:1120px; margin:0 auto; padding:0 24px; }}
.hero {{ padding:72px 0 40px; border-bottom:1px solid var(--line); }}
.hero .eyebrow {{ color:var(--accent); }}
h1 {{ font:600 clamp(2.1rem,5vw,3.5rem)/1.08 var(--serif); margin:.2em 0 .4em; max-width:18ch; letter-spacing:-.01em; }}
.hero p.dek {{ font-size:1.2rem; color:var(--muted); max-width:62ch; margin:0 0 28px; }}
.stats {{ display:flex; flex-wrap:wrap; gap:28px; margin:0; padding:0; list-style:none; }}
.stats b {{ display:block; font:600 1.9rem/1 var(--serif); }}
.stats span {{ color:var(--muted); font-size:.85rem; }}
.eyebrow {{ text-transform:uppercase; letter-spacing:.12em; font-size:.75rem; font-weight:600; color:var(--muted); margin:0; }}
nav.toc {{ position:sticky; top:0; z-index:5; background:color-mix(in srgb,var(--bg) 92%,transparent); backdrop-filter:blur(6px); border-bottom:1px solid var(--line); }}
nav.toc .wrap {{ display:flex; gap:6px; overflow-x:auto; scrollbar-width:none; padding-top:10px; padding-bottom:10px; align-items:center; }}
nav.toc a {{ white-space:nowrap; text-decoration:none; font-size:.88rem; padding:6px 12px; border-radius:999px; border:1px solid var(--line); background:var(--paper); }}
nav.toc a:hover, nav.toc a.on {{ border-color:var(--ink); }}
nav.toc input {{ margin-left:auto; min-width:180px; font:inherit; font-size:.88rem; padding:6px 12px; border-radius:999px; border:1px solid var(--line); background:var(--paper); color:var(--ink); }}
section {{ padding:56px 0; border-bottom:1px solid var(--line); }}
h2 {{ font:600 clamp(1.7rem,3.4vw,2.4rem)/1.15 var(--serif); margin:.15em 0 .35em; }}
.lede {{ font-size:1.1rem; max-width:70ch; color:var(--ink); }}
h3.sub {{ font:600 .8rem/1 var(--sans); text-transform:uppercase; letter-spacing:.12em; margin:36px 0 14px; color:var(--muted); }}
h3.sub-do {{ color:var(--do); }} h3.sub-dont {{ color:var(--dont); }}
ul {{ list-style:none; margin:0; padding:0; }}
.findings {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:14px; }}
.findings li {{ background:var(--paper); border:1px solid var(--line); border-radius:10px; padding:18px; display:flex; flex-direction:column; justify-content:space-between; gap:12px; }}
.findings p {{ margin:0; font-family:var(--serif); font-size:1.05rem; line-height:1.45; }}
.uses {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:14px; }}
.use {{ background:var(--paper); border:1px solid var(--line); border-left:3px solid var(--accent); border-radius:8px; padding:16px 18px; display:flex; flex-direction:column; gap:8px; }}
.use h4 {{ margin:0; font-size:1rem; }}
.use p {{ margin:0; font-size:.95rem; }}
.dd {{ display:grid; grid-template-columns:1fr 1fr; gap:28px; }}
@media (max-width:820px) {{ .dd {{ grid-template-columns:1fr; }} }}
.rules {{ display:flex; flex-direction:column; gap:12px; }}
.rule {{ border-radius:10px; padding:16px 18px; border:1px solid var(--line); background:var(--paper); }}
.rule h4 {{ margin:0 0 6px; font-size:1.02rem; display:flex; gap:10px; align-items:baseline; }}
.rule .mark {{ flex:none; width:22px; height:22px; border-radius:50%; display:inline-grid; place-items:center; font-size:.75rem; font-weight:700; transform:translateY(2px); }}
.do .mark {{ background:var(--do-bg); color:var(--do); }}
.dont .mark {{ background:var(--dont-bg); color:var(--dont); }}
.do {{ border-top:3px solid var(--do); }} .dont {{ border-top:3px solid var(--dont); }}
.rule p {{ margin:0 0 8px; font-size:.95rem; }}
.rule .example {{ color:var(--muted); }}
.rule .example b {{ color:var(--ink); font-weight:600; }}
.tool {{ display:inline-block; font-size:.72rem; font-weight:600; padding:1px 8px; border-radius:999px; border:1px solid var(--line); color:var(--muted); white-space:nowrap; }}
.tool-claude {{ border-color:var(--accent); color:var(--accent); }}
a.cite {{ display:flex; flex-direction:column; gap:1px; text-decoration:none; font-size:.82rem; border-top:1px dashed var(--line); padding-top:8px; margin-top:auto; }}
a.cite:hover .cite-title {{ text-decoration:underline; }}
.cite-kind {{ text-transform:uppercase; letter-spacing:.1em; font-size:.66rem; font-weight:700; color:var(--accent); }}
.cite-title {{ font-weight:600; }}
.cite-meta {{ color:var(--muted); }}
.method {{ max-width:72ch; }}
.method li {{ margin:0 0 10px; padding-left:18px; position:relative; }}
.method li::before {{ content:"—"; position:absolute; left:0; color:var(--muted); }}
.sources {{ columns:2 340px; column-gap:36px; font-size:.88rem; }}
.sources li {{ break-inside:avoid; margin:0 0 8px; }}
.muted {{ color:var(--muted); }}
footer {{ padding:40px 0 64px; color:var(--muted); font-size:.88rem; }}
.hide {{ display:none !important; }}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">A field guide · updated {updated}</p>
    <h1>AI at work: the do’s, the don’ts, and how Claude is really used</h1>
    <p class="dek">Eight kinds of work, each with what people are actually doing with Claude, the habits that pay off, and the mistakes that made the news. Every point links to a paper, policy, report or news story.</p>
    <ul class="stats">
      <li><b>{n_domains}</b><span>workflows</span></li>
      <li><b>{n_uses}</b><span>ways Claude is used</span></li>
      <li><b>{n_dos}</b><span>do’s</span></li>
      <li><b>{n_donts}</b><span>don’ts, with real cases</span></li>
      <li><b>{n_sources}</b><span>sources</span></li>
    </ul>
  </div>
</header>

<nav class="toc" aria-label="Sections">
  <div class="wrap">
    <a href="#big-picture">Big picture</a>
    {nav}
    <a href="#sources">Sources</a>
    <input id="q" type="search" placeholder="Filter, e.g. citations" aria-label="Filter the guide">
  </div>
</nav>

<main>
<section id="big-picture">
  <div class="wrap">
    <p class="eyebrow">Across all work</p>
    <h2>The big picture</h2>
    <p class="lede">What Anthropic’s own usage research says about how people use Claude at work.</p>
    <ul class="findings">{findings}</ul>
    <div class="dd">
      <div><h3 class="sub sub-do">Do, whatever the job</h3><ul class="rules">{gdos}</ul></div>
      <div><h3 class="sub sub-dont">Don’t, whatever the job</h3><ul class="rules">{gdonts}</ul></div>
    </div>
  </div>
</section>

<div class="wrap">{body}</div>

<section id="method">
  <div class="wrap">
    <p class="eyebrow">Read this before relying on it</p>
    <h2>How this was put together</h2>
    <ul class="method">
      <li>Sources were gathered by web search in December 2026 and each link was checked at the time. Anthropic’s own reports and customer stories are a vendor talking about its product: useful for <i>how</i> Claude is used, not proof that it works.</li>
      <li>The cautionary cases involve many AI tools, not only Claude. Where a case names a tool, the card says which. A tool’s mistake usually says more about the workflow around it than about that tool.</li>
      <li>This is a guide, not legal, medical or financial advice. Check your own regulator, employer and publisher policies, which change often.</li>
      <li>The research and first draft were produced with Claude and then checked. Corrections are welcome as issues or pull requests on <a href="{repo}">GitHub</a>.</li>
    </ul>
  </div>
</section>

<section id="sources">
  <div class="wrap">
    <p class="eyebrow">Every link in this guide</p>
    <h2>Sources ({n_sources})</h2>
    <ul class="sources">{sources}</ul>
  </div>
</section>
</main>

<footer>
  <div class="wrap">
    Text licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Source on <a href="{repo}">GitHub</a>. Not affiliated with Anthropic.
  </div>
</footer>

<script>
(() => {{
  const q = document.getElementById('q');
  const cards = [...document.querySelectorAll('.rule, .use, .findings li')];
  q.addEventListener('input', () => {{
    const t = q.value.trim().toLowerCase();
    cards.forEach(c => c.classList.toggle('hide', t && !c.textContent.toLowerCase().includes(t)));
  }});
  const links = [...document.querySelectorAll('nav.toc a')];
  const obs = new IntersectionObserver(es => es.forEach(en => {{
    if (en.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id));
  }}), {{ rootMargin: '-40% 0px -55% 0px' }});
  document.querySelectorAll('section[id]').forEach(s => obs.observe(s));
}})();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    domains, overview = load()
    OUT.write_text(render(domains, overview), encoding="utf-8")
    print(f"wrote {OUT} ({len(domains)} domains)")
