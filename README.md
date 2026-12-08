# AI at work: the do's, the don'ts, and how Claude is really used

A Springhead Data field guide.

**Live site:** https://charlessweetland.github.io/ai-at-work/ · [Hallucination risk page](https://charlessweetland.github.io/ai-at-work/hallucinations.html)

An evidence-backed field guide to using AI across eight kinds of work: academic research, software engineering, law, healthcare, education, journalism, finance & consulting, and cybersecurity.

For each workflow it covers:

- **How Claude is being used**: concrete uses from Anthropic's usage research, customer case studies and independent studies.
- **Do's**: good practice, each tied to a policy, guideline or study.
- **Don'ts**: pitfalls, each tied to a real case (fake legal citations, AI-written peer reviews, deleted production databases, invented book lists, and more). The cases involve many AI tools, not only Claude, and each one says which tool was involved.

It also has a **best-practice playbook** distilled from all the cases, and a **hallucination risk page** comparing models across 10 public benchmarks and ranking 10 kinds of work by risk, with 91 measured findings across tools.

Every point links to its source: 119 in total, checked in December 2026. This is a living guide: more workflows and cases are added over time. Each workflow is its own tab.

## Caveats

- Anthropic's reports and customer stories are a vendor describing its own product. They are good evidence of *how* Claude is used, not proof that it works.
- This is not legal, medical or financial advice. Policies change quickly, so check your own regulator, employer and publisher.
- The research and first draft were produced with Claude, then reviewed. Corrections are welcome: open an issue or a pull request.

## How it's built

```
research/*.json   the content: one file per workflow, plus overview.json and playbook.json
research/hallucination/  benchmarks.json + tasks.json for the hallucination risk page
hallucinations.py builds docs/hallucinations.html (called by build.py)
build.py          turns the JSON into docs/index.html (no dependencies)
check_links.py    checks that every source URL still resolves
docs/             the site served by GitHub Pages (docs/brand/ = Springhead Data logos)
```

**Adding to it:** see [CONTRIBUTING.md](CONTRIBUTING.md). In short, edit a JSON file, run `python build.py` (which validates every entry), run `python check_links.py`, and push. You can add a new workflow tab by adding a new JSON file, with no code changes.

## Licence

Text and data are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code is under the MIT licence. Linked sources belong to their owners. The Springhead Data name and logo (`docs/brand/`) are trademarks of Springhead Data Analytics and are not covered by either licence. Not affiliated with Anthropic.
