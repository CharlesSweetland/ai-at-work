# AI at work guide

Public site: https://charlessweetland.github.io/ai-at-work/. It's served from `docs/` on `main`, so **every push goes live**. Commit and push only when the user asks.

- The content is `research/*.json`. Follow `CONTRIBUTING.md` for the item shapes and the source standard.
- To build, run `python build.py`. It validates every file and writes `docs/index.html`; never hand-edit that file.
- After adding sources, run `python check_links.py`. A 403 from a big publisher is usually just bot blocking; check those links by hand.
- When the user asks to add to the guide, do the research with web search and open every page you cite. Never add a source, figure or date you didn't see on the page. Bump the workflow's `updated` field.
- Branding: Springhead Data (logos in `docs/brand/`, palette noted at the top of the CSS in `build.py`). Teal `#8FC9CB` and blue `#60B4D0` are decorative only on light backgrounds. The brand is not covered by the CC BY or MIT licences.
- Keep the tone neutral and practical. Don'ts are lessons about workflows, not attacks on a vendor.
