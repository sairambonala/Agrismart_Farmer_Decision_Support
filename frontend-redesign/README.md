# AgriSmart (`agrismart_project`) — Frontend-Only Redesign Preview

This folder contains a **standalone, frontend-only redesign** of `agrismart_project`. It is completely isolated from the existing Flask backend, templates, routes, SQLite database, and ML models—none of the original project files were modified or connected.

## Files Created

- `index.html` — Semantic page shell with skip link, responsive sidebar navigation, mobile bottom quick-bar, sticky header with `A+` text-size toggle, Farmer Profile modal, 6-language selector, and preview-mode notice banner.
- `styles.css` — Warm agricultural design system (parchment, deep forest green, and harvest amber palette), large-text mode, `@media print` report styles, accessible contrast & focus rings, responsive desktop/mobile layouts, and `prefers-reduced-motion` support.
- `data/sampleData.js` — Isolated sample datasets (including 7-day price trends) and 6-language UI strings (`English`, `తెలుగు`, `हिन्दी`, `தமிழ்`, `ಕನ್ನಡ`, `മലയാളം`).
- `app.js` — Client-side router, interactive feature views, camera/upload leaf preview, Read-Aloud (`speechSynthesis`), voice input (`SpeechRecognition`), interactive calendar checklists, bookmarks, and clearly commented integration boundaries.
- `README.md` — Preview instructions and integration notes.

## How to Preview Separately

Because `app.js` uses standard ES modules (`<script type="module">`), serve the `frontend-redesign` folder over a local static HTTP server rather than opening `index.html` via `file://`:

```bash
cd /Users/bonalasairam/Downloads/AI-based-farmer-assistant-main/AI-based-farmer-assistant-main
python3 -m http.server 8080 --directory frontend-redesign
```

Then open **http://localhost:8080** in your browser.

> **Note:** Camera capture in Disease Detection requires browser permission and works on `localhost` or HTTPS. You can also test Disease Detection immediately using drag-and-drop file upload or the three built-in sample leaf presets.

## Sample Data & Integration Boundary

- **Preview Only:** All crop prices, weather forecasts, nearby markets, soil profiles, calendar tasks, disease diagnoses, and chatbot replies are illustrative sample data.
- **No Backend Calls:** No forms submit to Flask, and no uploaded images leave your browser. Only the official Government Scheme links (`pmkisan.gov.in`, `pmfby.gov.in`, etc.) and `enam.gov.in` open external portals.
- **Future Integration:** When you approve the design, `app.js` lists the exact Flask integration points (`/predict-disease`, `/weather`, `/market`, `/prices`, `/soil`, `/calendar`, `/schemes`, `/farmer-ai`, `/set-language`) at the top of the file, and `data/sampleData.js` can be replaced with live API responses.
