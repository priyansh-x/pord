# pord landing page

Static marketing page for pord. It lives apart from the Python package in `src/`: no build step, no dependencies.

```bash
cd landing && python3 -m http.server 4000
```

Then open http://localhost:4000.

- `index.html`: content and structure
- `styles.css`: the DevStats palette (bone `#F5F1EA`, ink `#0A0A0A`, hazard `#FF5A1F`), Geist and Geist Mono, a 32px grid
- `dots.js`: the dot-particle engine; shapes are drawn offscreen and sampled into dots
- `main.js`: hero cycle, scroll story, workflow terminal, report chart, rollout widget
- `.claude/skills/frontend-design`: Anthropic's frontend-design skill, used to build this page

The report figures come from `examples/hinglish-support/results/report.md`. The terminal output in "How it works" is abridged and illustrative. SEO and meta tags are not done yet.
