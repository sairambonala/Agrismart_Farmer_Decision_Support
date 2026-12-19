# AgriSmart frontend preview

A standalone, frontend-only redesign based on the existing project's documented feature set and pages (`welcome`, dashboard, disease detection, weather, nearby markets, crop prices, soil guidance, farmer calendar, government schemes and the farming chatbot). The existing Flask app, templates, routes, database, APIs and project logic are not modified or used by this preview.

## Preview it

Open `index.html` directly in a modern browser, or serve this folder as static files from the project root:

```bash
python3 -m http.server 8000 --directory frontend-preview
```

Then visit <http://localhost:8000>. This is a static preview only; it does not start or call the Flask backend. Camera capture requires browser permission and may require localhost/HTTPS; image upload and the rest of the prototype work without it.

## Files

- `index.html` — standalone page shell, navigation, language selector and accessibility landmarks.
- `styles.css` — responsive warm agricultural design system, states and reduced-motion support.
- `app.js` — client-side page previews, sample datasets and demo-only interactions.

## Important: preview data and integration boundary

Every displayed price, forecast, market result, calendar and sample chat/disease result is illustrative UI data, not current or authoritative farming information. Only the official scheme links navigate outside the preview. No form submits data, no backend endpoint is called, and no uploaded image is transmitted. The language selector demonstrates the six requested choices, but does not translate the preview text.

For any future, separately approved integration, `app.js` is the isolated place to identify sample records and demo event handlers (`sample`, `render*`, and `bind*`). Replace a demo handler/data source only after agreeing on the integration; this preview intentionally contains no route/API wiring.
