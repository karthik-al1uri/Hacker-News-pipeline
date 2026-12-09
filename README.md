# Hacker News Trend Pipeline

[![CI](https://github.com/karthik-al1uri/Hacker-News-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/karthik-al1uri/Hacker-News-pipeline/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

This pipeline tracks what Hacker News is talking about and how it feels about it. Every 15 minutes it downloads the current top stories from the public Firebase API in parallel, retrying failed requests with backoff. It cleans and deduplicates the stories, scores each title's sentiment with VADER, and upserts them into PostgreSQL. New stories are inserted. Stories already in the database get their score and comment count updated, so the dashboard can show how a story grows over time. A Streamlit dashboard shows trending keywords, community mood and when activity peaks. Docker Compose starts the database, the pipeline and the dashboard together.

![Dashboard](assets/image.png)

## Architecture

```
HN Firebase API ──► ingestion/            16 parallel workers, pooled session, retries with backoff, 10 s timeouts
                        │
                        ▼
                    transformation/       clean (drops deleted, dead and untitled items), dedupe,
                        │                 VADER sentiment, whole-word topic tagging
                        ▼
                    storage/  PostgreSQL  SQLAlchemy 2.0 ORM; insert new stories, refresh existing ones
                        │
                        ▼
                    dashboard/ Streamlit  keyword treemap, mood gauge, hour-by-day heatmap, search and filters

pipeline/scheduler.py runs one cycle at startup, then every INTERVAL_MINUTES (APScheduler).
```

## Quick start

```bash
cp .env.example .env
docker compose up --build        # postgres, pipeline and dashboard
open http://localhost:8501
```

The first cycle runs immediately, so the dashboard has data within about a minute.

### Without Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export DB_URL=postgresql://user:password@localhost:5433/hn_trends   # or any SQLAlchemy URL
python -m pipeline.scheduler --once      # a single cycle
streamlit run dashboard/app.py
```

Topic snapshot (AI/ML, Python, Security, Rust, Startups):

```bash
python -m transformation.topics --limit 300 --out data/topic_stories.json
```

## Configuration

| Variable | Default | |
| --- | --- | --- |
| `DB_URL` | required | SQLAlchemy URL. The pipeline fails with a clear error if it's missing |
| `FETCH_LIMIT` | `100` | Top stories fetched per cycle (HN serves up to 500) |
| `INTERVAL_MINUTES` | `15` | Minutes between cycles |

## Repository layout

```
ingestion/        hn_client.py (session, retries, timeouts), fetch_posts.py (parallel fetch, keeps HN order)
transformation/   clean.py, sentiment.py (VADER), topics.py (whole-word topic tagging + CLI)
storage/          db.py (lazy engine from DB_URL), models.py (Story), schema.sql
pipeline/         scheduler.py (one cycle, upsert, APScheduler loop, --once)
dashboard/        app.py (Streamlit + Plotly; 72-hour bounded query cached for 60 s)
tests/            pytest suite; the pipeline tests run against a throwaway SQLite database
notebooks/        exploration.ipynb
```

## Tests

```bash
pytest -q
ruff check .
```

The suite covers cleaning edge cases (deleted, dead, untitled and non-story items), deduplication, parallel fetching with failures and ordering, sentiment direction, topic matching (so that "said" doesn't count as "ai" and "trust" doesn't count as "rust"), full pipeline cycles (insert, then refresh, then insert again), and the Streamlit dashboard itself. Streamlit's `AppTest` renders the dashboard headlessly against a seeded database, checking the 72-hour query bound, the time-range filter, searches containing regex characters such as `C++`, and the empty-database message. CI runs ruff, pytest and a Docker build on every push.

## License

MIT
