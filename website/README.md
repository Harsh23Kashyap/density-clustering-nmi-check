# website

Static Vite and TypeScript page for this study. `npm run build` first runs `build/project_data.py`, which writes `public/data.json` from the validated results, then builds `dist/`. `npm run check` runs `build/check_projection.py`, which compares data.json back to the results and to claims C3 and C14. `tools/check_export.py <file>` accepts an exported comparison only if its hash, claim ids and seed values match.

The base path comes from the `SITE_BASE` environment variable (default `./`). `npm run preview` serves on 127.0.0.1. UI-SPEC.md holds the design, UNSLOP_REVIEW.md the design audit.
