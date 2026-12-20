# pord landing page

Static marketing page for pord. It lives apart from the Python package in `src/`: no build step, no dependencies.

```bash
cd landing && python3 -m http.server 4000
```

Then open http://localhost:4000.

- `index.html`: content and structure
- `styles.css`: the DevStats palette (bone `#F5F1EA`, ink `#0A0A0A`, hazard `#FF5A1F`), Geist and Geist Mono, a 32px grid
- `dots.js`: stipple engine (thousands of fine dots sampled from offscreen drawings) and dot-matrix icons
- `scenes.js`: the two animated dot scenes: the hero (requests moving from a rented API to a model you own, with a live bill) and "How pord works" (720 dots, one per request, moving through the five steps as you scroll)
- `main.js`: wires the scenes to scroll, the pinned three-stage story, the report chart and the "what you keep" grid
- `.claude/skills/frontend-design`: Anthropic's frontend-design skill, used to build this page

The report figures come from `examples/hinglish-support/results/report.md`. The terminal output and the three story mockups (marked Illustrative) use made-up numbers. SEO and meta tags are not done yet.
