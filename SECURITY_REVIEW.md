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

## Findings and remaining actions

1. **Rotate the exposed NewsAPI credential.** A prior committed version of `templates/weather.html` contained a NewsAPI key. This requires access to the NewsAPI provider console: revoke the old key, create a replacement, and set `NEWS_API_KEY` only in the deployment environment. Do not paste the replacement into source control.
2. **Configure production values before launch.** Set `AGRISMART_ENV=production`, a unique random `FLASK_SECRET_KEY`, `PUBLIC_BASE_URL=https://your-domain`, and a production `DATABASE_URL`. Generate a key with `python -c "import secrets; print(secrets.token_hex(32))"`. Configure TLS at the public reverse proxy. Set `TRUSTED_PROXY_COUNT` only to the exact number of trusted proxies.
3. **Configure shared Redis before production startup.** Rate limits and response caches use `RATE_LIMIT_STORAGE_URI`; production startup refuses to continue without Redis. Configure a private authenticated TLS Redis service and verify availability in the hosting environment.
4. **Configure and verify password-reset email delivery.** The expiring reset flow is implemented, but requires SMTP settings. Send and redeem a reset message in staging before launch.
5. **Review production data services.** The default database is local SQLite. Use a managed/restricted production database, backups, least-privilege credentials, and provider encryption at rest. Keep database and backup files outside public/static directories.
6. **Resolve dependency findings before public launch.** Restoring the original synchronous translator reinstates its old HTTPX dependency. The final `pip-audit -r requirements.txt` run found 22 known vulnerabilities across Transformers, HTTPX, h11, h2, hpack, and idna. Translation checks passed, but these dependencies need remediation before public deployment. Staging still needs live Redis, SMTP, and provider-failure checks.
7. **Admin and payment checks.** No admin-only routes or payment processing endpoints were found in this app; if either is added, require authorization checks server-side and verify all prices/payment callbacks with the payment provider.

## Checks performed

- Python syntax compilation passed for `app.py`, `predict_disease.py`, `test_model.py`, and `utils/translator.py`.
- Searched routes, database access, upload paths, and Git history for relevant security patterns and the previously exposed news credential.
- Python 3.11 Flask `test_client()` smoke checks passed for all feature pages, `/dashboard` unauthenticated redirect (`302`), missing-CSRF rejection (`400` JSON on `/disease`), `POST /disease` screening, `POST /chat`, `/get-calendar`, and `/api/market-prices/catalog`. Disease detector accuracy and abstention behavior were verified locally on the 26 bundled PlantVillage reference images and the 234-image PlantDoc `test/` split. Live production Redis, SMTP, and external APIs were not tested in this run.
- Historical secrets require provider revocation. Git history rewriting alone does not invalidate credentials and may disrupt collaborators.
