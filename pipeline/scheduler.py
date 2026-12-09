"""Pipeline: fetch HN top stories, clean, score sentiment, upsert into Postgres.

    python -m pipeline.scheduler          # run now, then every 15 minutes
    python -m pipeline.scheduler --once   # single run (cron / CI friendly)
"""

import argparse
import logging
import os

from apscheduler.schedulers.blocking import BlockingScheduler

from ingestion.fetch_posts import fetch_top_stories
from storage.db import SessionLocal, init_db
from storage.models import Story
from transformation.clean import clean_story, deduplicate
from transformation.sentiment import score_sentiment

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

FETCH_LIMIT = int(os.getenv("FETCH_LIMIT", "100"))
INTERVAL_MINUTES = int(os.getenv("INTERVAL_MINUTES", "15"))


def run_pipeline(limit: int = FETCH_LIMIT) -> dict:
    """Run one fetch-clean-score-store cycle.

    New stories are inserted with a sentiment score. Stories already stored get their
    score and comment count refreshed, so trends reflect how a story grows over time.
    Returns counts for logging and tests.
    """
    raw = fetch_top_stories(limit=limit)
    stories = deduplicate([s for s in map(clean_story, raw) if s])
    logger.info("Fetched %d items, %d valid unique stories", len(raw), len(stories))

    db = SessionLocal()
    inserted = updated = 0
    try:
        ids = [s["id"] for s in stories]
        existing = {row.id: row for row in db.query(Story).filter(Story.id.in_(ids)).all()} if ids else {}
        for data in stories:
            row = existing.get(data["id"])
            if row is not None:
                if (row.score, row.num_comments) != (data["score"], data["num_comments"]):
                    row.score, row.num_comments = data["score"], data["num_comments"]
                    updated += 1
                continue
            db.add(Story(**data, sentiment_score=score_sentiment(data["title"])))
            inserted += 1
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Pipeline run failed; transaction rolled back")
        raise
    finally:
        db.close()

    logger.info("Inserted %d new stories, refreshed %d", inserted, updated)
    return {"fetched": len(raw), "valid": len(stories), "inserted": inserted, "updated": updated}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--once", action="store_true", help="run a single cycle and exit")
    args = parser.parse_args()

    init_db()
    run_pipeline()
    if args.once:
        return

    scheduler = BlockingScheduler()
    scheduler.add_job(run_pipeline, "interval", minutes=INTERVAL_MINUTES)
    logger.info("Scheduler started: running every %d minutes", INTERVAL_MINUTES)
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    main()
