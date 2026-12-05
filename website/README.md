# Study site

Static site for this package: the Baleen paper's result at LRU eviction, our FIFO against LRU test, and the trace bay.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `npm run build` first runs `build/project_data.py`, which writes `public/data.json` from the validated results only.
- `npm run check` compares `dist/data.json` back to claims.json and results/.
- `python3 tools/check_export.py <trace-card.json>` checks a trace card exported from the page.
- Design decisions are in UI-SPEC.md; palette contrast in palette.json; QA settings in qa.config.json.
- Set `SITE_BASE` at build time to serve under a sub-path.
