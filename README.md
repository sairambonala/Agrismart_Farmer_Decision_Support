# AgriSmart

AgriSmart is a Flask web application that brings crop health screening, weather, market information, soil guidance, seasonal planning, government scheme information, and an agriculture support chatbot into one interface. The application is intended to help farmers explore information and plan; it does not replace local agricultural or veterinary advice.

## Features

- **Crop health:** Screens one or more uploaded or camera-captured leaf images against a bundled ONNX classifier. The model has 38 labels covering 14 crops. It can return an uncertain result when confidence is low or image views disagree. It does not support every crop or disease.
- **Weather:** Gets current conditions and a seven-day forecast from Open-Meteo and resolves place names with Open-Meteo and OpenStreetMap Nominatim. Forecasts are model estimates. Weather news is optional and requires a NewsAPI key.
- **Nearby markets:** Searches OpenStreetMap data through public Overpass services using the location permission you grant in the browser. The app does not save the coordinates.
- **Crop prices:** Retrieves mandi reports through the India API mandi service. The included `data/market_prices.csv` supplies crop search options; its older prices are not presented as current reports.
- **Soil guidance:** Uses the included `data/soil_data.csv` profiles to show general soil and crop guidance.
- **Farm calendar:** Uses `data/farming_calendar.csv` with state and season guidance. District and crop inputs add context to the display, but do not change the underlying state-level seasonal timing.
- **Government schemes:** Shows information and links for selected central schemes and selected state programmes. Check the linked official source for current rules and eligibility.
- **Farmer assistant:** Uses semantic retrieval over `data/agriculture_knowledge.json`. The sentence-transformer model (`all-MiniLM-L6-v2`) is downloaded/cached from Hugging Face on first use. The chatbot provides general guidance, not a field-specific diagnosis.
- **Languages:** Provides English, Malayalam, Tamil, Telugu, Kannada, and Hindi interface translation through the original `googletrans` 4.0.0-rc1 client pinned in `requirements.txt`. Translation needs internet access and depends on Google's external service; service failures may leave individual phrases in English.
- **Accounts:** Registration and email/password login are available; passwords are required and hashed. Email password resets use 30-minute one-time links and require SMTP configuration. The dashboard route requires a session; the home page and other feature routes are currently public. Sessions last 12 hours and can be ended with the **Log out** button.

The current application UI is rendered by `templates/agri_feature.html` and uses `static/agri-preview/`. The `frontend-preview/` and `frontend-redesign/` folders contain standalone design prototypes; Flask does not serve them as the main application UI.

## Requirements

- Python 3.11 (recommended runtime for the pinned ML dependency stack)
- Internet access for first-time chatbot model download and external weather, translation, news, and market services
- A NewsAPI key only if weather news is required

The disease model and label file are bundled at `models/crop_disease_convnext_tiny.onnx` and `models/class_indices.json`. Disease inference runs locally with ONNX Runtime. `models/plant_disease_vit_int8.onnx` and `models/repaired_model.h5` are legacy artifacts and are not used by the current application.

## Local setup

From the project root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 app.py
```

Open <http://127.0.0.1:5000>. Stop the local server with **Ctrl+C**. If you rename or move the project after creating `.venv`, recreate the virtual environment; Python virtual environments contain absolute paths and are not reliably relocatable.

## Configuration

`app.py` reads configuration from the process environment. `.env.example` is a reference template; the application does not automatically load a `.env` file.

| Variable | Purpose | Local default / guidance |
| --- | --- | --- |
| `AGRISMART_ENV` | Selects production security behavior | Defaults to `development`; set to `production` only behind HTTPS |
| `FLASK_SECRET_KEY` | Signs session cookies | Optional in local development; required in production. Use a unique random value and keep it secret |
| `PUBLIC_BASE_URL` | Canonical public origin for HTTPS redirects | Required in production, for example `https://your-domain.example` |
| `DATABASE_URL` | SQLAlchemy connection string | Defaults to local SQLite at `instance/farmers.db` |
| `NEWS_API_KEY` | Fetches weather news | Optional; keep it in deployment secrets, never source control |
| `TRUSTED_PROXY_COUNT` | Number of trusted reverse proxies | Defaults to `0`; configure only when deployed behind known proxies |
| `RATE_LIMIT_STORAGE_URI` | Shared rate-limit and response-cache storage | Required in production; use a private Redis URL, preferably `rediss://` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Password-reset email delivery | Configure a TLS-enabled SMTP service; credentials belong in deployment secrets |

For local configuration in zsh, set values in the terminal before starting the server. For example, create a session secret with `python3 -c 'import secrets; print(secrets.token_hex(32))'`, then export the generated value as `FLASK_SECRET_KEY`. For production, configure all values in the hosting provider’s environment/secret manager, use private Redis storage and TLS-enabled SMTP, and serve the app through a production WSGI server and HTTPS reverse proxy. See [`SECURITY_REVIEW.md`](SECURITY_REVIEW.md) for launch considerations.

## Data and project layout

```text
app.py                         Flask routes, APIs, sessions, and app setup
predict_disease.py             ONNX image preprocessing and inference
test_model.py                  Command-line disease model smoke checker
models/                        ONNX model, labels, and model documentation
data/agriculture_knowledge.json Chatbot knowledge base
data/market_prices.csv         Crop search catalogue / legacy price data
data/soil_data.csv             Soil guidance profiles
data/farming_calendar.csv      Seasonal calendar data
templates/                     Flask page templates
static/agri-preview/           Current application UI JavaScript, CSS, and art
frontend-preview/              Standalone earlier UI prototype
frontend-redesign/             Standalone redesign prototype
utils/translator.py            Translation helper
requirements.txt               Direct Python runtime dependencies
SECURITY_REVIEW.md              Security changes and outstanding launch work
```

The files `data/agriculture_chatbot_500.csv` and `data/market_prices_multilingual.csv` are retained legacy/support data and are not used by the current chatbot and crop price results respectively.

## Model smoke check

To run the bundled classifier against an image file:

```bash
python3 test_model.py path/to/leaf-image.jpg
```

The model is a screening aid. Supported labels, upstream metrics, attribution, and limitations are described in [`models/PLANT_DISEASE_MODEL.md`](models/PLANT_DISEASE_MODEL.md).

## Security notes

Passwords are hashed. State-changing requests use CSRF tokens; upload sizes are limited and newly uploaded detector images are stored privately. Production rate limits and feature response caches use shared Redis; local development uses in-process storage. The built-in server is for local development only. Before a public launch, follow the remaining deployment actions in [`SECURITY_REVIEW.md`](SECURITY_REVIEW.md), including rotating the previously exposed NewsAPI credential and configuring Redis and SMTP.

## Model attribution

The bundled plant disease model has its own attribution and license details in [`models/PLANT_DISEASE_MODEL.md`](models/PLANT_DISEASE_MODEL.md). A separate project-level `LICENSE` file is not present in this repository.
