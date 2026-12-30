# CampusCycle Demand Intelligence

A bicycle rental demand dashboard with interactive charts, data exploration, a rental prediction model, and a document-grounded AI assistant.

## Live application

- [Dashboard](https://campuscycle-demands-1.onrender.com)
- [API documentation](https://campuscycle-demands.onrender.com/docs)

## Features

- **Overview** — Filter by season, working day, weather, and date range. View rental totals, hourly averages, peak hour, and monthly trends.
- **Explore Data** — Search dates, sort records, and navigate pages.
- **Predictions** — Estimate hourly rentals using a trained linear regression model.
- **Assistant** — Ask questions about the project findings and view supporting source excerpts.

## Technology

- React, Vite, and Recharts for the frontend
- FastAPI and pandas for the API and data analysis
- scikit-learn and joblib for model inference
- LangChain, FAISS, and Google Gemini for document retrieval and answers
- Docker and Render for deployment

## Local setup

Prerequisites include Python 3.13, Node.js 20.19+ or 22.12+, and the Bike Sharing Demand `train.csv` file from the [Kaggle competition](https://www.kaggle.com/competitions/bike-sharing-demand/data). Place `train.csv` in the repository root. The dataset is excluded from Git.

From the repository root in PowerShell, install the backend dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

For the assistant, create `backend/.env` with your own `GEMINI_API_KEY`. Keep this file private and never commit it.

Start the API in one terminal.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --reload --port 8000
```

Start the frontend in a second terminal from the repository root.

```powershell
Set-Location frontend
npm.cmd ci
$env:VITE_API_URL = "http://127.0.0.1:8000"
npm.cmd run dev
```

Open [http://localhost:5173](http://localhost:5173). Interactive API documentation is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | API status |
| GET | `/summary` | Filtered metrics and chart data |
| GET | `/records` | Searchable, sorted, paginated records |
| POST | `/predict` | Rental estimate from input values |
| POST | `/ask` | Answer a question using project documents |

The prediction model was trained on historical data. Its estimates are not live forecasts, and the API currently accepts years 2011–2012. The documented evaluation metrics are MAE 98.5, RMSE 131.3, and R² 0.64.

## Render deployment

The backend uses the root `Dockerfile`. Configure `GEMINI_API_KEY` in the backend environment and set `ALLOWED_ORIGINS` to the frontend URL. Multiple origins can be comma-separated.

Provide the training dataset as a Render secret file named `train.csv.gz.b64` (base64-encoded gzip) or `train.csv`. The API reads it from `/etc/secrets/` at startup.

Deploy the frontend as a Static Site with root directory `frontend`, build command `npm ci && npm run build`, and publish directory `dist`. Set `VITE_API_URL` to the public backend URL before building.

## Project structure

```text
backend/
  main.py          API, data processing, and predictions
  rag.py           Assistant retrieval and generation
  model.joblib     Trained regression model
  docs/            Assistant reference documents
frontend/
  src/             React components and styles
Dockerfile         Backend container definition
```