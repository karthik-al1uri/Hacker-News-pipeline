from unittest.mock import patch

import pytest

from pipeline.scheduler import run_pipeline
from storage.models import Story


def raw(i, score=10, comments=1):
    return {"id": i, "type": "story", "title": f"Great news number {i}", "by": "u", "score": score,
            "descendants": comments, "time": 1700000000 + i}


def test_inserts_then_refreshes(sqlite_db):
    with patch("pipeline.scheduler.fetch_top_stories", return_value=[raw(1), raw(2), raw(2)]):
        first = run_pipeline(limit=3)
    assert first["inserted"] == 2 and first["updated"] == 0

    with patch("pipeline.scheduler.fetch_top_stories", return_value=[raw(1, score=99, comments=7), raw(3)]):
        second = run_pipeline(limit=3)
    assert second == {"fetched": 2, "valid": 2, "inserted": 1, "updated": 1}

    session = sqlite_db.SessionLocal()
    try:
        story = session.get(Story, 1)
        assert (story.score, story.num_comments) == (99, 7)
        assert story.sentiment_score > 0
        assert session.query(Story).count() == 3
    finally:
        session.close()


def test_missing_db_url_is_a_clear_error(monkeypatch):
    from storage import db

    monkeypatch.delenv("DB_URL", raising=False)
    db.reset_engine()
    with pytest.raises(RuntimeError, match="DB_URL"):
        db.get_engine()
