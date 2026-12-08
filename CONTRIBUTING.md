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
