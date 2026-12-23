# AgriSmart System Architecture

![AgriSmart System Architecture](agrismart-architecture.png)

Download: [agrismart-architecture.pdf](agrismart-architecture.pdf)

This diagram describes the Flask application currently in this repository. The standalone `frontend-preview/` and `frontend-redesign/` prototypes are not part of the running application.

```mermaid
flowchart TB
    Farmer([Farmer / browser])

    subgraph UI[Presentation layer]
        Template[Flask-rendered pages<br/>templates/agri_feature.html and account templates]
        MainJS[AgriSmart interface<br/>static/agri-preview/app.js]
        TranslationJS[Translation interface<br/>static/agri-preview/translation.js]
        FeatureJS[Feature scripts<br/>static/js: dashboard, market, prices, soil, chat]
        Styles[Styles and images<br/>static/css and static/images]
    end

    subgraph App[Application layer]
        Routes[Flask routes and API handlers<br/>app.py]
        Auth[Accounts, sessions, password reset]
        Disease[Image screening<br/>predict_disease.py]
        Translator[Translation helper<br/>utils/translator.py]
        Chat[Farmer assistant retrieval and responses]
    end

    subgraph Data[Local data and model]
        DB[(SQLite database<br/>accounts and application records)]
        Calendar[(farming_calendar.csv)]
        Soil[(soil_data.csv)]
        Crops[(market_prices.csv<br/>crop catalogue)]
        Knowledge[(agriculture_knowledge.json)]
        ONNX[(ONNX disease model<br/>models/crop_disease_convnext_tiny.onnx<br/>class_indices.json)]
        Uploads[(Private uploaded leaf images)]
    end

    subgraph External[External services]
        Nominatim[OpenStreetMap Nominatim<br/>place lookup]
        Overpass[OpenStreetMap Overpass<br/>nearby markets]
        Meteo[Open-Meteo<br/>weather and forecasts]
        Mandi[India mandi API<br/>price reports]
        News[NewsAPI<br/>optional weather news]
        Google[Google translation service]
        HF[Hugging Face<br/>chat model download/cache]
        SMTP[SMTP provider<br/>password reset email]
        Redis[(Redis<br/>production rate limits and cache)]
    end

    Farmer --> Template
    Farmer --> MainJS
    Template --> MainJS
    Template --> TranslationJS
    Template --> FeatureJS
    Template --> Styles
    MainJS -->|HTTP requests| Routes
    TranslationJS -->|translation requests| Routes
    FeatureJS -->|feature requests| Routes

    Routes --> Auth
    Auth --> DB
    Auth --> SMTP
    Routes --> Disease
    Disease --> ONNX
    Disease --> Uploads
    Routes --> Translator
    Translator --> Google
    Routes --> Chat
    Chat --> Knowledge
    Chat -. model download when needed .-> HF
    Routes --> Calendar
    Routes --> Soil
    Routes --> Crops
    Routes --> Nominatim
    Routes --> Overpass
    Routes --> Meteo
    Routes --> Mandi
    Routes -. optional .-> News
    Routes -. production .-> Redis
```

## Request flow

1. The browser loads Flask-rendered templates, the current `static/agri-preview/` interface, and supporting static assets.
2. JavaScript sends feature requests to Flask routes in `app.py`.
3. Flask reads local CSV/JSON data, uses the local ONNX model for disease screening, and calls external APIs for weather, markets, translation, and optional news.
4. Account data is stored in SQLite. Password reset links are sent through the configured SMTP service. Production deployments use shared Redis for rate limiting and response caching.

## Configuration boundary

Production secrets and service URLs are supplied through environment variables, not this diagram or source control. See the root `.env.example` for variable names and safe placeholders.
