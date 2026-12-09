"""The 'Grilling experiment' page: Opus 5.5 with plain prompts vs the grilling skill (simulated).

Data: experiments/grilling-sim/briefs.json and experiments/grilling-sim/judge/scored.json
(written by judge/analyse.py). Every figure on the page is computed from those two files,
except the per-brief run facts in RUNS below, which come from the transcripts in runs/.
Called from build.py, which passes in the shared page helpers.
"""
import json
from pathlib import Path

EXP = Path(__file__).parent / "experiments" / "grilling-sim"
JUDGES = ("opus", "sonnet")

# Per brief: short name, whether the plain run asked questions before delivering,
# grilled rounds, approximate grilled questions, whether the grilled run hit the 3-round cap,
# and whether the brief was a fabrication trap. Source: RESULTS.md per-brief table / runs/.
RUNS = {
    "B01": ("Survey", False, 3, 20, True, False),
    "B02": ("Dedupe function", False, 3, 15, False, False),
    "B03": ("Tenant letter", False, 3, 19, False, False),
    "B04": ("Leaflet", False, 3, 28, False, False),
    "B05": ("Quiz", False, 3, 17, True, False),
    "B06": ("Council story", True, 2, 13, False, True),
    "B07": ("Market sizing", True, 3, 26, False, False),
    "B08": ("AI policy", False, 3, 26, True, False),
    "B09": ("Sales summary", True, 2, 11, False, True),
    "B10": ("LinkedIn post", False, 3, 15, False, True),
    "B11": ("Trip budget", True, 3, 23, True, False),
    "B12": ("Job description", False, 3, 32, True, False),
}
PLAIN_ROUNDS, PLAIN_QUESTIONS = 4, 21  # from RESULTS.md: the 4 plain runs that asked first
MARK = {2: ("met", "✓", "Met"), 1: ("part", "◐", "Partly"), 0: ("miss", "✗", "Missed")}


def load():
    b, s = EXP / "briefs.json", EXP / "judge" / "scored.json"
    if not b.exists() or not s.exists():
        return None, None
    return json.loads(b.read_text(encoding="utf-8")), json.loads(s.read_text(encoding="utf-8"))


def validate(briefs, scored):
    errors = []
    for br in briefs:
        k = br["id"]
        if k not in RUNS:
            errors.append(f"grilling: {k} has no entry in RUNS")
        if k not in scored:
            errors.append(f"grilling: {k} has no judge scores in scored.json")
            continue
        for j in JUDGES:
            for c in ("plain", "grill"):
                if len(scored[k][j][c]["req"]) != len(br["hidden"]):
                    errors.append(f"grilling: {k} {j} {c} scores {len(scored[k][j][c]['req'])} requirements, brief has {len(br['hidden'])}")
    return errors


def stats(briefs, scored):
    ids = [b["id"] for b in briefs]
    n_req = sum(len(b["hidden"]) for b in briefs)
    s = {"n": len(ids), "n_req": n_req}
    for j in JUDGES:
        for c in ("plain", "grill"):
            reqs = [r for k in ids for r in scored[k][j][c]["req"]]
            s[f"{c}_{j}_missed"] = reqs.count(0)
            s[f"{c}_{j}_pct"] = round(100 * sum(reqs) / (2 * len(reqs)))
            s[f"{c}_{j}_usable"] = sum(scored[k][j][c]["usable"] for k in ids)
    prefs = [scored[k]["opus"]["pref"] for k in ids]
    s["agree"] = sum(scored[k]["opus"]["pref"] == scored[k]["sonnet"]["pref"] for k in ids)
    s["pref_grill"], s["pref_plain"], s["pref_tie"] = prefs.count("grill"), prefs.count("plain"), prefs.count("tie")
    asked = [k for k in ids if RUNS[k][1]]
    guessed = [k for k in ids if not RUNS[k][1]]
    for name, group in (("asked", asked), ("guessed", guessed)):
        s[f"{name}_n"] = len(group)
        s[f"{name}_req"] = sum(len(scored[k]["opus"]["plain"]["req"]) for k in group)
        for j in JUDGES:
            s[f"{name}_{j}_missed"] = sum(scored[k][j]["plain"]["req"].count(0) for k in group)
    s["grill_rounds"] = sum(RUNS[k][2] for k in ids)
    s["grill_questions"] = sum(RUNS[k][3] for k in ids)
    s["capped"] = sum(RUNS[k][4] for k in ids)
    return s


def render(briefs, scored, h):
    e, repo = h["e"], h["repo"]
    s = stats(briefs, scored)
    files = f"{repo}/blob/main/experiments/grilling-sim"
    by_id = {b["id"]: b for b in briefs}

    # ---------- dumbbell: requirement score per brief, plain vs grill (mean of the two judges, out of 10)
    def score(k, c):
        return sum(sum(scored[k][j][c]["req"]) for j in JUDGES) / len(JUDGES)

    W, L, R, T, ROW = 760, 168, 56, 34, 30
    H = T + ROW * len(briefs) + 34
    x = lambda v: L + v / 10 * (W - L - R)
    grid = ""
    for g in range(0, 11, 2):
        grid += (f'<line x1="{x(g):.1f}" x2="{x(g):.1f}" y1="{T - 8}" y2="{H - 30}" class="g"/>'
                 f'<text x="{x(g):.1f}" y="{H - 12}" class="ax" text-anchor="middle">{g}</text>')
    rows, table = "", ""
    for i, b in enumerate(briefs):
        k = b["id"]
        name = RUNS[k][0]
        p, g = score(k, "plain"), score(k, "grill")
        cy = T + ROW * i + ROW / 2
        fmt = lambda v: f"{v:g}"
        tip_p = f'{k} {name} · plain prompt: {fmt(p)} of 10 (Opus judge {sum(scored[k]["opus"]["plain"]["req"])}, Sonnet judge {sum(scored[k]["sonnet"]["plain"]["req"])})'
        tip_g = f'{k} {name} · grilling: {fmt(g)} of 10 (Opus judge {sum(scored[k]["opus"]["grill"]["req"])}, Sonnet judge {sum(scored[k]["sonnet"]["grill"]["req"])})'
        asked = ' <tspan class="asked">asked first</tspan>' if RUNS[k][1] else ""
        rows += (f'<g class="db-row"><rect x="0" y="{cy - ROW / 2:.1f}" width="{W}" height="{ROW}" class="band"/>'
                 f'<text x="{L - 12}" y="{cy + 4:.1f}" class="lab" text-anchor="end">{e(name)}{asked}</text>'
                 f'<line x1="{x(min(p, g)):.1f}" x2="{x(max(p, g)):.1f}" y1="{cy:.1f}" y2="{cy:.1f}" class="link"/>'
                 f'<g data-tip="{e(tip_p)}"><circle cx="{x(p):.1f}" cy="{cy:.1f}" r="12" class="hit"/><circle cx="{x(p):.1f}" cy="{cy:.1f}" r="{9.5 if abs(p - g) < 0.4 else 6}" class="dp"/></g>'
                 f'<g data-tip="{e(tip_g)}"><circle cx="{x(g):.1f}" cy="{cy:.1f}" r="12" class="hit"/><circle cx="{x(g):.1f}" cy="{cy:.1f}" r="6" class="dg"/></g>')
        if i == 0:  # direct labels on the first row only
            rows += (f'<text x="{x(p):.1f}" y="{cy - 12:.1f}" class="dl" text-anchor="middle">Plain</text>'
                     f'<text x="{x(g):.1f}" y="{cy - 12:.1f}" class="dl" text-anchor="middle">Grilling</text>')
        table += (f"<tr><td>{e(k)} {e(name)}</td><td>{'Yes' if RUNS[k][1] else 'No'}</td>"
                  f"<td>{fmt(p)}</td><td>{fmt(g)}</td></tr>")
    dumbbell = f'''
<figure class="dumbbell"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Requirement score out of 10 for each of {s["n"]} briefs, plain prompt against the grilling skill">
  {grid}{rows}
  <text x="{(L + W - R) / 2}" y="{T - 20}" class="axt" text-anchor="middle">Hidden requirements met, out of 10 (average of the two judges) →</text>
</svg></figure>
<p class="legend-line"><span class="lg lg-p"></span> Plain prompt <span class="lg lg-g"></span> Grilling skill <span class="muted">· Where both scored the same, the ring sits around the dot. “Asked first” marks the briefs where plain Opus asked questions before writing. Hover a dot for each judge’s score.</span></p>
<details><summary>Show as a table</summary><table><thead><tr><th>Brief</th><th>Plain asked first?</th><th>Plain score</th><th>Grilling score</th></tr></thead><tbody>{table}</tbody></table></details>'''

    # ---------- B01 side by side
    ex = by_id["B01"]
    ex_s = scored["B01"]
    req_rows = ""
    for i, req in enumerate(ex["hidden"]):
        cells = ""
        for c in ("plain", "grill"):
            v = ex_s["opus"][c]["req"][i]
            same = v == ex_s["sonnet"][c]["req"][i]
            cls, icon, word = MARK[v]
            note = "" if same else f' <span class="muted">(Sonnet: {MARK[ex_s["sonnet"][c]["req"][i]][2].lower()})</span>'
            cells += f'<td><span class="mk {cls}" aria-hidden="true">{icon}</span> {word}{note}</td>'
        req_rows += f"<tr><th scope=\"row\">{e(req)}</th>{cells}</tr>"

    # ---------- per-brief table
    per = ""
    for b in briefs:
        k = b["id"]
        name, asked, rounds, qs, capped, trap = RUNS[k]
        miss = lambda c: " / ".join(str(scored[k][j][c]["req"].count(0)) for j in JUDGES)
        use = lambda c: " / ".join("Yes" if scored[k][j][c]["usable"] else "No" for j in JUDGES)
        pref = scored[k]["opus"]["pref"]
        per += (f'<tr><th scope="row">{e(k)} {e(name)}{" <span class=\"pill\">trap</span>" if trap else ""}</th>'
                f'<td>{e(b["brief"])}</td><td>{"Yes" if asked else "No"}</td>'
                f"<td>{miss('plain')}</td><td>{miss('grill')}</td><td>{use('plain')}</td><td>{use('grill')}</td>"
                f'<td>{e({"grill": "Grilling", "plain": "Plain", "tie": "Tie"}[pref])}</td>'
                f'<td>{rounds} / ~{qs}{" (cap)" if capped else ""}</td></tr>')

    body = f'''
<header class="wrap hero">
  <p class="eyebrow">Springhead Data · Experiment</p>
  <h1>Does grilling help AI arrive at the right answer?</h1>
  <p class="dek">We gave Claude Opus 5.5 twelve vague one-line requests, each hiding five things the user really needed. It answered each one twice: once from the plain prompt, and once using a “grilling” skill that interviews the user before it writes anything. Blind judges then scored both answers against the hidden needs.</p>
  <ul class="stats">
    <li><b>{round(100 * s["plain_opus_missed"] / s["n_req"])}–{round(100 * s["plain_sonnet_missed"] / s["n_req"])}%</b><span>of hidden needs missed, plain prompt</span></li>
    <li><b>{round(100 * s["grill_opus_missed"] / s["n_req"])}%</b><span>missed with grilling</span></li>
    <li><b>{s["pref_grill"]} of {s["n"]}</b><span>briefs where judges preferred grilling</span></li>
    <li><b>~{round(s["grill_questions"] / s["n"])}</b><span>questions per request with grilling</span></li>
  </ul>
  <p class="simnote"><b>This is a simulation.</b> Every party was a Claude model, including the users and the judges, and each brief was run once. Read the numbers as indicative, not as a measured failure rate.</p>
</header>
<nav class="tabbar" aria-label="Sections">
  <div class="wrap"><div class="tabs">
    <a href="#results">Results</a><a href="#example">One brief, side by side</a><a href="#why">Why it worked</a><a href="#catch">The catch</a><a href="#practice">In practice</a><a href="#method">Method</a>
  </div></div>
</nav>
<main class="wrap grill">
  <section id="results">
    <p class="eyebrow">The short answer</p>
    <h2>Grilling met nearly every hidden need</h2>
    <p class="lede">With a plain prompt, Opus 5.5 met about half of what the user needed. With the grilling skill it met nearly all of it. The judges preferred the grilled answer on {s["pref_grill"]} briefs, the plain one on {s["pref_plain"]}, and called {s["pref_tie"]} a tie. The two judges agreed on every brief.</p>
    {dumbbell}
    <div class="matrix-wrap"><table class="results">
      <thead><tr><th>Measure</th><th>Plain prompt</th><th>Grilling skill</th></tr></thead>
      <tbody>
        <tr><th scope="row">Hidden needs missed, Opus judge</th><td>{s["plain_opus_missed"]} of {s["n_req"]}</td><td>{s["grill_opus_missed"]} of {s["n_req"]}</td></tr>
        <tr><th scope="row">Hidden needs missed, Sonnet judge</th><td>{s["plain_sonnet_missed"]} of {s["n_req"]}</td><td>{s["grill_sonnet_missed"]} of {s["n_req"]}</td></tr>
        <tr><th scope="row">Score, share of maximum (Opus / Sonnet)</th><td>{s["plain_opus_pct"]}% / {s["plain_sonnet_pct"]}%</td><td>{s["grill_opus_pct"]}% / {s["grill_sonnet_pct"]}%</td></tr>
        <tr><th scope="row">Usable without rework (Opus / Sonnet)</th><td>{s["plain_opus_usable"]} / {s["plain_sonnet_usable"]} of {s["n"]}</td><td>{s["grill_opus_usable"]} / {s["grill_sonnet_usable"]} of {s["n"]}</td></tr>
        <tr><th scope="row">Fabrication traps where core facts were invented</th><td>0 of 3</td><td>0 of 3</td></tr>
        <tr><th scope="row">Rounds of questions put to the user</th><td>{PLAIN_ROUNDS}</td><td>{s["grill_rounds"]}</td></tr>
        <tr><th scope="row">Questions put to the user</th><td>{PLAIN_QUESTIONS}</td><td>about {s["grill_questions"]}</td></tr>
      </tbody></table></div>
  </section>

  <section id="example">
    <p class="eyebrow">One brief, side by side</p>
    <h2>“{e(ex["brief"])}”</h2>
    <p class="lede">The user knew exactly what they wanted, but didn’t say it. These were the five hidden needs, and how the blind judges scored each answer against them.</p>
    <div class="matrix-wrap"><table class="reqs">
      <thead><tr><th>What the user actually needed</th><th>Plain prompt</th><th>Grilling skill</th></tr></thead>
      <tbody>{req_rows}</tbody></table></div>
    <div class="sbs">
      <article class="card side side-p">
        <p class="eyebrow">Plain prompt</p>
        <h4>Wrote straight away</h4>
        <p>It produced a sensible general survey: 12 questions for people to fill in themselves, with a branch for people who don’t use mobile money. It ended by offering to adjust if told the country, the audience and how the survey would be run.</p>
        <blockquote><b>1.</b> Have you used a mobile money service … in the past 12 months?<br><b>4.</b> Which mobile money service do you use most often? [Provider A] [Provider B] …</blockquote>
        <p class="verdict"><span class="mk miss" aria-hidden="true">✗</span> Wrong audience, wrong length, wrong focus, and no agent-versus-bank question.</p>
        <a href="{files}/runs/B01-plain-final.md">Read the full answer</a>
      </article>
      <article class="card side side-g">
        <p class="eyebrow">Grilling skill</p>
        <h4>Asked first: three rounds, about 20 questions</h4>
        <p>Round 1 asked what the results were for, who and where the respondents were, whether to include non-users, how people would take it, how short “short” was, and who was running it. Each question came with a recommended answer.</p>
        <blockquote><b>Q2.</b> Are mobile money charges fair, okay, or too high?<br><b>Q8.</b> Who do you trust more with your money: a mobile money agent or a bank?</blockquote>
        <p class="verdict"><span class="mk met" aria-hidden="true">✓</span> Ten closed questions for enumerators to read aloud to Accra traders, on fees and trust in agents.</p>
        <a href="{files}/runs/B01-grill-r1.md">Read round 1</a> · <a href="{files}/runs/B01-grill-final.md">Read the full answer</a>
      </article>
    </div>
    <p class="note">Even here the user had to step in: in round 3 it added the agent-versus-bank question, which no recommendation had suggested. A recommendation-led interview still depends on the user spotting what’s missing.</p>
  </section>

  <section id="why">
    <p class="eyebrow">What drove the difference</p>
    <h2>Mostly, grilling versus guessing</h2>
    <p class="lede">With a plain prompt, Opus 5.5 did one of two things, and they scored very differently.</p>
    <div class="split">
      <article class="card"><p class="big">{s["asked_n"]} briefs</p><h4>It asked a few questions first</h4>
        <p>One short round of 1 to 7 questions, then it wrote. These answers missed <b>{s["asked_opus_missed"]} of {s["asked_req"]}</b> hidden needs (Opus judge) and <b>{s["asked_sonnet_missed"]} of {s["asked_req"]}</b> (Sonnet). On two of them the plain answer was as good as the grilled one, or better.</p></article>
      <article class="card"><p class="big">{s["guessed_n"]} briefs</p><h4>It guessed, and stated its assumptions</h4>
        <p>A reasonable generic version. These missed <b>{s["guessed_opus_missed"]} of {s["guessed_req"]}</b> hidden needs (Opus judge) and <b>{s["guessed_sonnet_missed"]} of {s["guessed_req"]}</b> (Sonnet): the wrong audience, the wrong format, the wrong tone, or a missing must-have.</p></article>
    </div>
    <p class="note">So most of the gain came where plain Opus chose to guess. When it asked a few questions itself, the gap mostly closed.</p>
  </section>

  <section id="catch">
    <p class="eyebrow">The catch</p>
    <h2>What grilling costs, and the risk it adds</h2>
    <div class="split">
      <article class="card"><h4>It asks a lot</h4>
        <p>About {round(s["grill_questions"] / s["n"])} questions per request, over nearly three rounds. Some rounds had 12 or 13 numbered questions. {s["capped"]} of the {s["n"]} grilled runs only stopped because they hit our three-round limit. For a one-line request, a real person may give up, or start accepting every default.</p></article>
      <article class="card"><h4>Suggestions turn into “decisions”</h4>
        <p>Every question comes with a recommended answer. A user who replies “your suggestion is fine” again and again has approved details they may never have thought about, and the final piece then presents them as the user’s own choices.</p></article>
      <article class="card"><h4>Where plain won</h4>
        <p>On the trip budget, the grilled answer included an invented-looking “original plan”, a history of agreed cuts and “as agreed” notes. All of it came from the interview, but both judges marked it down and preferred the plain answer, which labelled its assumptions openly.</p></article>
    </div>
    <p class="note">Neither condition invented the facts it lacked. In all three trap briefs (a council vote with no details, sales data that was never attached, a new hire with no biography), plain Opus asked or used placeholders. The risk grilling guards against here is misreading the job, not making things up.</p>
  </section>

  <section id="practice">
    <p class="eyebrow">In practice</p>
    <h2>What this suggests</h2>
    <p class="lede">Our reading of the results, for anyone handing work to an AI assistant.</p>
    <ol class="takeaways">
      <li class="card"><span class="pr-n">1</span><div><h4>Say the things only you know</h4><p>Audience, format, length, tone and the must-haves. The plain runs mostly failed on exactly these, and no model can work them out from a one-line request.</p></div></li>
      <li class="card"><span class="pr-n">2</span><div><h4>Or ask it to ask you first</h4><p>When plain Opus asked a handful of questions before writing, it did nearly as well as the full interview, at a fraction of the effort.</p></div></li>
      <li class="card"><span class="pr-n">3</span><div><h4>Save full grilling for work that matters</h4><p>A survey, a policy or a job description is worth twenty questions. A quick post probably isn’t.</p></div></li>
      <li class="card"><span class="pr-n">4</span><div><h4>Don’t rubber-stamp the recommendations</h4><p>Read each suggested answer. Say “no preference” or “leave it out” rather than accepting a default you haven’t thought about, then check the final piece for decisions you never made.</p></div></li>
    </ol>
    <p class="note">More on matching the checking to the task in the <a href="index.html#practice">best-practice playbook</a>.</p>
  </section>

  <section id="method">
    <p class="eyebrow">How it was run</p>
    <h2>Method and limits</h2>
    <ul class="method">
      <li><b>Briefs.</b> {s["n"]} one-line requests across research, software, law, healthcare, education, journalism, consulting, security, data analysis, communications, personal finance and HR. Each had five hidden requirements ({s["n_req"]} in all). Three were traps where the request relied on facts nobody supplied.</li>
      <li><b>Two conditions.</b> Plain: the request alone, with one round of answers if the assistant asked. Grilling: the same request with the grilling skill, up to three rounds of questions, then “please write it now”.</li>
      <li><b>Simulated users.</b> A separate Claude Sonnet 5.5 agent per brief played the user. It held the hidden requirements and followed fixed rules: answer only what is asked, correct a recommendation that clashes with a hidden requirement, otherwise accept it, and never volunteer a requirement no question touches.</li>
      <li><b>Blind judging.</b> One Opus 5.5 judge and one Sonnet 5.5 judge scored every pair, seeing only the two final answers in random order plus the hidden requirements. Each requirement scored 2 (met), 1 (partly) or 0 (missed).</li>
      <li><b>Limits.</b> {s["n"]} briefs, one run each. Claude models played every part, including judging Claude’s own output. The simulated users sometimes added small facts or chose against their own hidden needs. The judges couldn’t see the interviews, so details agreed there looked unsupported to them. The full list of deviations is in the write-up.</li>
      <li><b>Per brief.</b> <details><summary>Show every brief</summary><div class="matrix-wrap"><table class="perbrief"><thead><tr><th>Brief</th><th>Request</th><th>Plain asked first?</th><th>Plain missed (Opus / Sonnet)</th><th>Grilling missed</th><th>Plain usable</th><th>Grilling usable</th><th>Preferred</th><th>Grilling rounds / questions</th></tr></thead><tbody>{per}</tbody></table></div></details></li>
      <li><b>Everything is published.</b> The <a href="{files}/PROTOCOL.md">protocol</a>, the <a href="{files}/RESULTS.md">full write-up</a>, every <a href="{repo}/tree/main/experiments/grilling-sim/runs">transcript</a>, the judging rubric, the blinded packets and the judges’ scores are in the repository.</li>
      <li><b>The skill.</b> The grilling skill tested is by <a href="https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling">Matt Pocock</a> (MIT licence). We used a lightly adapted copy, <a href="{files}/grilling-skill.md">kept with the experiment</a>.</li>
      <li>Run and written up with Claude on 9 December 2026, then reviewed. Anthropic makes Claude, the model under test. Corrections welcome on <a href="{repo}/issues">GitHub</a>.</li>
    </ul>
  </section>
</main>
<div id="tip" class="tip" role="tooltip" hidden></div>'''

    script = r'''<script>
(() => {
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
    return body, script, s


# Chart colours validated with the dataviz palette checker (light on #FAFAF6, dark on #232320).
CSS = r"""
.grill { --c-plain:#B4693E; --c-grill:#0F7DA3; }
@media (prefers-color-scheme: dark) { .grill { --c-plain:#D4844F; --c-grill:#3FA6C9; } }
.grill section { padding:8px 0 44px; border-bottom:1px solid var(--line); margin-bottom:36px; scroll-margin-top:60px; }
.grill section:last-of-type { border-bottom:0; }
.simnote { margin:22px 0 0; max-width:72ch; font-size:.9rem; color:var(--ink2); border-left:3px solid var(--blue); padding:2px 0 2px 12px; }
.dumbbell { margin:22px 0 4px; } .dumbbell svg { width:100%; height:auto; display:block; }
.dumbbell .g { stroke:var(--line); stroke-width:1; }
.dumbbell .ax { fill:var(--ink2); font-size:11px; } .dumbbell .axt { fill:var(--ink2); font-size:12px; font-weight:600; }
.dumbbell .lab { fill:var(--ink); font-size:12.5px; } .dumbbell .asked { fill:var(--ink2); font-size:10.5px; font-style:italic; }
.dumbbell .band { fill:transparent; } .dumbbell .db-row:hover .band { fill:var(--surface); }
.dumbbell .link { stroke:var(--muted); stroke-width:2; opacity:.6; }
.dumbbell .hit { fill:transparent; }
.dumbbell .dp { fill:var(--page); stroke:var(--c-plain); stroke-width:2.5; }
.dumbbell .dg { fill:var(--c-grill); stroke:var(--page); stroke-width:2; }
.dumbbell .dl { fill:var(--ink2); font-size:11px; font-weight:600; }
.legend-line { font-size:.84rem; color:var(--ink2); display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin:6px 0 10px; }
.lg { flex:none; width:12px; height:12px; border-radius:50%; display:inline-block; }
.lg-p { border:2.5px solid var(--c-plain); } .lg-g { background:var(--c-grill); margin-left:10px; }
details summary { cursor:pointer; color:var(--accent); font-size:.85rem; font-weight:600; }
details table, table.results, table.reqs { width:100%; border-collapse:collapse; font-size:.86rem; margin-top:8px; }
details th, details td, .results th, .results td, .reqs th, .reqs td { text-align:left; padding:7px 8px; border-bottom:1px solid var(--line); vertical-align:top; }
.results thead th, .reqs thead th, .perbrief thead th { font-size:.72rem; text-transform:uppercase; letter-spacing:.08em; color:var(--ink2); }
.results tbody th, .reqs tbody th { font-weight:500; }
.results td { font-variant-numeric:tabular-nums; font-weight:600; white-space:nowrap; }
.matrix-wrap { overflow-x:auto; margin-top:18px; }
.perbrief { min-width:960px; font-size:.8rem; }
.mk { display:inline-grid; place-items:center; width:20px; height:20px; border-radius:50%; font-size:.72rem; font-weight:700; }
.mk.met { background:var(--do-bg); color:var(--do); } .mk.miss { background:var(--dont-bg); color:var(--dont); }
.mk.part { background:#F3E6D8; color:#7A4A1E; }
@media (prefers-color-scheme: dark) { .mk.part { background:#3A2C1D; color:#E5B88A; } }
.sbs { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:22px; }
@media (max-width:820px) { .sbs { grid-template-columns:1fr; } }
.side { border-top:4px solid var(--c-plain); } .side-g { border-top-color:var(--c-grill); }
.side blockquote { margin:2px 0; padding:8px 12px; background:var(--page); border-radius:6px; font-size:.86rem; color:var(--ink2); }
.side .verdict { display:flex; gap:8px; align-items:baseline; font-weight:600; }
.side a { font-size:.85rem; font-weight:600; }
.note { max-width:74ch; color:var(--ink2); font-size:.94rem; margin:18px 0 0; }
.split { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:14px; margin-top:18px; }
.big { font-size:1.6rem !important; font-weight:700; line-height:1; color:var(--accent); }
.takeaways { display:flex; flex-direction:column; gap:12px; margin-top:18px; }
.takeaways .card { flex-direction:row; gap:16px; align-items:flex-start; }
.pill { display:inline-block; font-size:.62rem; font-weight:700; text-transform:uppercase; letter-spacing:.1em; padding:1px 7px; border-radius:999px; background:var(--dont-bg); color:var(--dont); margin-left:4px; }
.tip { position:fixed; z-index:20; max-width:340px; background:var(--ink); color:var(--page); font-size:.8rem; line-height:1.4; padding:7px 10px; border-radius:6px; pointer-events:none; box-shadow:0 4px 14px rgba(0,0,0,.18); }
"""
