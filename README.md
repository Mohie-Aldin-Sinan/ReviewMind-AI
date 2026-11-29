# ReviewMind AI

**Turn app-store reviews into a ranked, evidence-backed release plan.**

[Dashboard with a recorded sample analysis](https://mohie-aldin-sinan.github.io/ReviewMind-AI/) · not a live service

ReviewMind AI helps small product teams decide what to fix next. You paste or upload user reviews, the app cleans and de-duplicates them, Gemini groups them into issue categories, and a RICE model ranks the problems so the top of the list is the thing most worth fixing first. The output can be exported as a Markdown release plan.

---

## Table of contents

- [How it works](#how-it-works)
- [Features](#features)
- [Scoring model](#scoring-model)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [API](#api)
- [Configuration](#configuration)
- [Tests](#tests)
- [Project structure](#project-structure)
- [Limitations](#limitations)

---

## How it works

```mermaid
flowchart LR
    A[Reviews<br/>paste or CSV] --> B[Clean and<br/>de-duplicate]
    B --> C[Gemini<br/>issue analysis]
    C --> D[Issue clusters<br/>category, severity, evidence]
    D --> E[RICE scoring<br/>reach, impact, confidence, effort]
    E --> F[Ranked priorities]
    F --> G[Markdown<br/>release plan]
```

1. **Import.** Reviews come in from a CSV export (the app detects the review-text column) or from pasted text, which is split into individual reviews.
2. **Clean.** Each review is tidied, and duplicates are removed. Analysis needs at least three reviews.
3. **Analyse.** The reviews are sent to Gemini, which groups them into categories such as Crash, Performance, Login, Payment, UX, Feature Request and Support, and extracts bugs, complaints, feature requests and positive feedback.
4. **Prioritise.** Each issue is scored with a RICE model (see below) and sorted.
5. **Export.** The ranked list and supporting evidence become a Markdown release plan.

## Features

- Import reviews from **CSV files** or **pasted** app-store feedback
- Clean and de-duplicate reviews before analysis
- AI-assisted grouping into mobile-app issue categories
- Ranked priorities with a transparent scoring breakdown
- Exportable Markdown release plan
- Built-in sample dataset for a quick demo (`datasets/mobile_app_reviews_sample.csv`)

## Scoring model

Each issue gets a RICE score:

```
RICE = (Reach × Impact × Confidence) ÷ Effort
```

| Factor | How it is estimated |
|---|---|
| **Reach** | Share of reviews mentioning the issue, capped at 100% |
| **Impact** | Mapped from the reported severity |
| **Confidence** | Rises with how often the issue appears and how large a share of reviews it covers, up to 100% |
| **Effort** | A base estimate per category, raised by one step for high-severity issues (capped at 5) |

The estimates are simple, deliberate rules, so every score can be traced back to its inputs.

## Architecture

```mermaid
flowchart TB
    subgraph Browser
        UI[Dashboard<br/>frontend/index.html]
    end

    subgraph Backend [FastAPI backend]
        IMP[Import<br/>CSV and paste]
        CLEAN[Clean and<br/>de-duplicate]
        AN[Analysis<br/>Gemini client]
        PRI[RICE prioritisation]
    end

    GEM[(Google Gemini API)]

    UI -->|POST /api/import/*| IMP
    UI -->|POST /api/analyze| CLEAN --> AN
    AN -->|generateContent| GEM
    UI -->|POST /api/prioritize| PRI
```

The frontend is plain HTML, CSS and JavaScript, with no build step. It talks to the FastAPI backend over JSON.

## Quick start

**Requirements:** Python 3.13 (the version tested) and, for AI analysis, a [Gemini API key](https://aistudio.google.com/).

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # add GEMINI_API_KEY
python dev_server.py             # serves http://127.0.0.1:8000
```

Keep the server running. From the repository root, open `frontend/index.html` in your browser.

**Demo workflow**

1. Start the backend.
2. Open `frontend/index.html`.
3. Choose `datasets/mobile_app_reviews_sample.csv`, or paste reviews separated by blank lines.
4. Select **Analyze Reviews**.
5. Review the ranked priorities and select **Export Plan** for the Markdown release plan.

**Recording a sample for the hosted demo**

The hosted dashboard replays a saved analysis rather than calling the API. To refresh it, run the backend and then, from the repository root:

```bash
python record_sample.py datasets/mobile_app_reviews_sample.csv "Mobile App"
```

This writes `frontend/sample-analysis.json`. The page loads that file on GitHub Pages and shows it as a recorded sample.

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Status, and whether a Gemini key is configured |
| `POST` | `/api/import/csv` | Parse CSV text into reviews |
| `POST` | `/api/import/paste` | Split pasted text into reviews |
| `POST` | `/api/analyze` | Clean, de-duplicate and analyse reviews with Gemini |
| `POST` | `/api/prioritize` | Score and rank a list of issues with RICE |

Analysis returns `503` when no Gemini key is configured, and `400` when fewer than three reviews are supplied.

## Configuration

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | For analysis | none | Gemini API key |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Model used for analysis |
| `APP_ENV` | No | `development` | Shown by the health endpoint |

Keep the key in `backend/.env`, which is git-ignored. Never commit it.

## Tests

From the repository root, with the backend requirements installed:

```bash
pip install pytest
python -m pytest tests
```

The suite covers the core backend logic, including the import, cleaning and scoring rules.

## Project structure

```text
ReviewMind-AI/
├── backend/
│   ├── app.py            # FastAPI routes, cleaning, analysis and RICE scoring
│   ├── dev_server.py     # local development server
│   └── requirements.txt
├── frontend/
│   ├── index.html        # dashboard
│   ├── app.js            # import, analysis and export logic
│   ├── sample-analysis.json  # recorded analysis for the hosted demo
│   └── styles.css
├── datasets/
│   └── mobile_app_reviews_sample.csv
├── record_sample.py      # records an analysis to frontend/sample-analysis.json
└── tests/
    └── test_backend_core.py
```

## Limitations

- Analysis quality depends on the model. Check the grouping against the source reviews before acting on it.
- The RICE inputs are heuristics, not measurements. Use them to order a conversation, not as a precise forecast.
- The sample dataset is small and illustrative.
- Live analysis runs locally against your own Gemini key. It has no user accounts or stored data.
- The hosted dashboard on GitHub Pages shows one recorded analysis of the sample reviews. It doesn't call the model, and edits to its reviews don't change the result.
