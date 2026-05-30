# AMIA — Autonomous Market Intelligence Agent

> An autonomous financial intelligence platform for breakout detection, false breakout analysis, sentiment intelligence, and explainable market reasoning.

## Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, React, TypeScript, Tailwind CSS, Recharts |
| Backend | Python 3.11+, FastAPI, LangGraph |
| Database | SQLite (dev) → PostgreSQL (prod) |
| AI Orchestration | LangGraph StateGraph |
| Data Sources | yfinance, NewsAPI, Reddit (PRAW) |

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Agent Pipeline

```
Market Scanner → Sentiment + False Breakout (parallel) → Confidence Optimizer → Explainability → Signal Store
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your API keys.

## Project Structure

```
amia/
├── backend/         # FastAPI + LangGraph agents
├── frontend/        # Next.js dashboard
├── scripts/         # Seed + utility scripts
├── docs/            # Architecture docs
└── Makefile         # Dev commands
```
