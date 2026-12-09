# Adding to the guide

This is a living guide. Every card on the site comes from one JSON file in `research/`; nothing needs editing in the HTML.

## The quick version

1. Open the workflow's file, e.g. `research/law.json`.
2. Add an item to `claude_uses`, `dos` or `donts` (shapes below).
3. Set the file's `updated` to the current month, e.g. `"2027-03"`.
4. Run `python build.py`. It checks every file and stops with a clear message if anything is missing.
5. Run `python check_links.py` to confirm the new link resolves.
6. Commit and push. The site updates within a minute or two.

## The standard every entry meets

- **One real, checkable source per card.** Open the page yourself and link that exact page, not a homepage or a search result. Prefer the primary source (the paper, judgment, policy or company announcement) over coverage of it.
- **Facts only from the source.** Figures, dates and names must match what the source says. If something can't be verified, leave it out.
- **Your own words.** Summarise; never quote more than about 15 words.
- **Say which tool, when known.** Don'ts have a `tool` field. Cases involving any AI tool are welcome; the point is the workflow lesson.
- **Vendor claims are labelled as such.** If the only evidence is Anthropic's or a customer's own account, say so in the text ("the company reports…").
- **British English.**

## Item shapes

Every item has a `source`:

```json
"source": {
  "title": "Exact page title",
  "publisher": "Who published it",
  "date": "YYYY-MM or YYYY-MM-DD (leave empty if the page has no date)",
  "url": "https://…",
  "type": "paper | news | report | policy | case-study | blog"
}
```

**How Claude is used** (`claude_uses`): `workflow` (short name), `detail` (1–2 specific sentences), `source`.

**Do** (`dos`): `rule` (imperative, ≤10 words), `why` (1–2 sentences), `example` (the real example, 1–2 sentences), `source`.

**Don't** (`donts`): `rule` (starts with "Don't", ≤10 words), `why`, `example` (who, what, when, consequence), `tool` (e.g. "ChatGPT", "Claude Code", "Unknown"), `source`.

## Adding a new workflow tab

Copy any workflow file to `research/<key>.json` (lower case, no spaces) and fill in:

| Field | What it is |
|---|---|
| `domain` | the same as the file name, e.g. `"marketing"` |
| `title` | the heading on its tab, e.g. `"Marketing & advertising"` |
| `tab` | the short label on the tab bar, e.g. `"Marketing"` |
| `order` | where the tab sits (1 = first); use 9, 10… for new tabs |
| `updated` | `"YYYY-MM"` |
| `summary` | 2–3 sentences: how AI fits this work and the key tension |

Aim for 4–6 items in each of `claude_uses`, `dos` and `donts`. The build picks the file up automatically.

## The big picture

`research/overview.json` holds the cross-work findings (Anthropic's Economic Index reports and similar) and the do's and don'ts that apply to every job. When a new Economic Index report comes out, add its headline findings there.

## Suggesting without editing

Open an issue with the link and a sentence on which workflow it belongs to.

## The best-practice playbook

`research/playbook.json` holds the Best practice tab: the pre-flight questions, the oversight ladder and the principles. Each principle's `evidence` points to existing do/don't cards by workflow and rule text:

```json
{"domain": "law", "match": "Don't file citations you have not read yourself"}
```

`match` only needs to be the start of the rule. If a rule is renamed or removed, the build stops and names the broken reference. Use `"domain": "overview"` for the cross-cutting rules.

## The hallucination risk page

`docs/hallucinations.html` is built from two files in `research/hallucination/`:

- `benchmarks.json` holds the model leaderboards. Each benchmark has `results` (model, lab, value), its metric, whether lower is better, a data date, caveats and a source. To refresh a benchmark, update its `results` and `data_date`. Which benchmarks are charted, and in which group, is set in `GROUPS` at the top of `hallucinations.py`; any others appear under "More benchmarks".
- `tasks.json` holds error rates by kind of work. Each task has `cost_of_error` (high/medium/low), `detectability` (hard/moderate/easy), a reason for each, and `findings` (tool, `lab`, `rate_low`/`rate_high` as numbers, `rate_text`, metric, sample, source). Use `lab` values from: OpenAI, Anthropic, Google, Microsoft, Perplexity, xAI, Meta, DeepSeek, Specialist, Multiple, Human. Set the rates to `null` for figures that aren't error rates; they're listed but not scored.

The risk ranking is computed from those fields. The method is explained on the page.

## The grilling experiment page

`docs/grilling.html` is built by `grilling.py` from `experiments/grilling-sim/briefs.json` and `experiments/grilling-sim/judge/scored.json`, so its figures always match the judges' scores. The per-brief run facts (whether plain asked first, rounds, questions) are in `RUNS` at the top of `grilling.py`. If the experiment is rerun, rerun `judge/analyse.py`, update `RUNS` and `RESULTS.md`, then build.

## Citation and copyright

Every page gets a "Cite and reuse this page" box and a copyright line from `build.py` (`AUTHOR`, `PUBLISHER`, `YEAR` near the top). A new page gets them automatically through `shell()`; pass `credits=` for any third-party material it uses. Keep third-party files' own licences next to them, as in `experiments/grilling-sim/THIRD_PARTY.md`.
