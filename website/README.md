# website

A one-page size bench for the XSUM result. Pick a model size to see its instruction-tuning gain with the article count behind it, compare it with another instruction-tuned size, and export the comparison as JSON.

- `build/project_data.py` writes `public/data.json` from validated results only; `build/check_projection.py` checks every shown figure against `../claims.json`.
- `tools/check_export.py <file>` checks an exported record against `public/data.json`.
- `src/`: TypeScript and CSS for the page. `UI-SPEC.md`, `palette.json` and `UNSLOP_REVIEW.md` record the design decisions and checks.
- Build: `npm ci && npm run build && npm run check`. Preview: `npm run preview` (127.0.0.1). Base path: set `SITE_BASE` before building.
