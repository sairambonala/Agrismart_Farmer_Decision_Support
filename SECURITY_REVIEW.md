# AgriSmart security review

Review date: 2026-12-23 (disease model & error-handling update)

## Implemented protections

- Flask session signing now uses `FLASK_SECRET_KEY`; production startup fails when it is absent. Production also requires an HTTPS `PUBLIC_BASE_URL` and redirects insecure requests.
- Session cookies are HttpOnly, SameSite=Lax, and Secure in production. Non-static responses use `private, no-store`.
- Passwords are stored with Werkzeug's password hashing. Registration validates required values and enforces password length. Legacy accounts without a password hash can set one using their registered email and phone, then use password login.
- State-changing requests require a session CSRF token. Login, registration, detector (`60 per 5 minutes` on `/disease`), chat, market, and other API endpoints have rate limits. AJAX and `/api/` requests return structured JSON error responses for `413`, `429`, and unhandled `500` errors instead of HTML error pages or stack traces.
- Disease inference runs locally on CPU via ONNX Runtime using `models/crop_disease_convnext_tiny.onnx` (int8-quantized ConvNeXt-Tiny, 38 classes) with 3-view TTA and an abstention gate (`confidence >= 0.50` and `view_agreement >= 2`).
- Uploads are capped at 13 MB. New detector images are stored under Flask's private instance directory and served through a filename-restricted route. Existing `static/uploads/leaf-*.jpg` files are blocked from direct serving and ignored by Git; they were left in place.
- Browser news API credentials were removed from the template. The browser calls a same-origin server endpoint, which reads `NEWS_API_KEY` from the environment.
- Added basic CSP, frame, MIME sniffing, referrer, permissions, and production HSTS headers.
- Database access uses SQLAlchemy ORM for application records. Production can select its database through `DATABASE_URL`.
- Password reset now emails a signed 30-minute link, invalidates it after password change, and returns the same response for existing and unknown addresses. Passwords remain required at registration and reset.
- Production rate limits and feature-response caches use shared Redis. Production startup fails without a Redis URL; local development uses in-process storage.
- Weather now returns a seven-day forecast as well as current conditions. Calendar accepts district and crop context while identifying timing as state-level guidance.
- Project CSV files are loaded relative to `app.py`, so starting Flask from another working directory no longer breaks data loading.
- Restored the original synchronous `googletrans` 4.0.0-rc1 call path for language translation. This release pins old HTTPX dependencies and is a deliberate compatibility tradeoff; the dependency audit findings below apply.
- Updated Flask, Flask-SQLAlchemy, SQLAlchemy, ONNX Runtime, Pillow, and Requests pins.
- 

## Checks performed

- Python syntax compilation passed for `app.py`, `predict_disease.py`, `test_model.py`, and `utils/translator.py`.
- Searched routes, database access, upload paths, and Git history for relevant security patterns and the previously exposed news credential.
- Python 3.11 Flask `test_client()` smoke checks passed for all feature pages, `/dashboard` unauthenticated redirect (`302`), missing-CSRF rejection (`400` JSON on `/disease`), `POST /disease` screening, `POST /chat`, `/get-calendar`, and `/api/market-prices/catalog`. Disease detector accuracy and abstention behavior were verified locally on the 26 bundled PlantVillage reference images and the 234-image PlantDoc `test/` split. Live production Redis, SMTP, and external APIs were not tested in this run.
- Historical secrets require provider revocation. Git history rewriting alone does not invalidate credentials and may disrupt collaborators.

## 28-point pre-launch security checklist

1. **Proper authentication** — Implemented: email/password login and registration with session management.
2. **Hide API keys** — Implemented in current code (`NEWS_API_KEY` and SMTP credentials read from environment variables; browser key removed).
3. **Secure your database** — Local SQLite at `instance/farmers.db`; production requires managed DB + restricted access (see Finding #5).
4. **Enforce HTTPS** — Implemented in production mode (`AGRISMART_ENV=production` redirects HTTP → `PUBLIC_BASE_URL` with 308 and sets HSTS).
5. **Hash passwords** — Implemented via Werkzeug password hashing (`generate_password_hash` / `check_password_hash`).
6. **Validate forms server-side** — Implemented across auth, disease upload, market, weather, and API routes.
7. **Protect against XSS (Cross-Site Scripting)** — Implemented via Jinja2 auto-escaping, client-side `esc()` escaping in `app.js`, and CSP headers.
8. **Log + monitor suspicious activity** — Implemented via `app.logger` warnings for invalid CSRF tokens and exception logging.
9. **Lock down admin routes** — No admin-only routes exist in the current application (see Finding #7).
10. **Use parameterized queries** — Implemented via SQLAlchemy ORM.
11. **Check environment variables** — Implemented: production startup fails if `FLASK_SECRET_KEY`, `PUBLIC_BASE_URL`, or Redis `RATE_LIMIT_STORAGE_URI` are missing.
12. **Add rate limiting** — Implemented via `Flask-Limiter` across auth, `/disease` (`60 per 5 minutes`), chat, market, weather, and API routes.
13. **Restrict CORS settings** — Same-origin Flask serving; no permissive wildcard CORS headers configured.
14. **Add security headers** — Implemented in `add_security_headers()` (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Content-Security-Policy`, production HSTS).
15. **Secure session cookies** — Implemented: `HttpOnly`, `SameSite=Lax`, and `Secure` in production.
16. **Add CSRF protection** — Implemented in `protect_requests()` for all `POST`/`PUT`/`PATCH`/`DELETE` requests using constant-time `hmac.compare_digest`.
17. **Make password reset links expire** — Implemented: signed 30-minute one-time tokens invalidated after password change.
18. **Restrict file upload types + sizes** — Implemented: `MAX_CONTENT_LENGTH=13 MB`, 12 MB image read cap, `>= 96×96` px and `<= 25 MP` checks, PIL verification, and private storage under `instance/private_uploads/`.
19. **Verify prices + payments** — No payment processing endpoints exist in the current application (see Finding #7).
20. **Disable production debug mode** — Implemented: `debug=False, use_reloader=False` in `app.py`; production should use a WSGI server behind HTTPS.
21. **Update vulnerable dependencies** — Partially done (Flask, SQLAlchemy, ONNX Runtime, Pillow, Requests updated); remaining `pip-audit` findings tracked in Finding #6.
22. **Remove unused packages** — Runtime dependencies scoped in `requirements.txt` (with `googletrans` 4.0.0-rc1 compatibility tradeoff noted in Finding #6).
23. **Check for exposed files** — Implemented: `static/uploads/leaf-*.jpg` blocked from direct serving; newly uploaded leaf images stored in `instance/private_uploads/`.
24. **Scan Git history for leaked secrets** — Checked Git history and identified the prior NewsAPI key exposure in `templates/weather.html`.
25. **Revoke + replace compromised keys** — Pending operator action in the NewsAPI provider console (see Finding #1).
26. **Run a thorough security review** — Completed and documented in this file.
27. **Test the protections** — Verified via `py_compile`, Flask `test_client()` route/CSRF/upload checks, and `predict_disease()` evaluation.
28. **Report of findings + fixes** — Documented in the sections above.
