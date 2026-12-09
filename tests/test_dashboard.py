"""Render the Streamlit dashboard headlessly against a seeded SQLite database."""

import time
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from storage.models import Story  # noqa: E402

NOW = int(time.time())
APP = str(Path(__file__).resolve().parent.parent / "dashboard" / "app.py")


def seed(db_module):
    session = db_module.SessionLocal()
    session.add_all([
        Story(id=1, title="Show HN: Rust compiler in Python", author="a", score=320, num_comments=80,
              url="https://example.com/1", sentiment_score=0.4, story_type="story", created_at=NOW - 3600),
        Story(id=2, title="Ask HN: Is C++ still worth learning?", author="b", score=45, num_comments=60,
              url="", sentiment_score=0.1, story_type="story", created_at=NOW - 5 * 3600),
        Story(id=3, title="Major outage takes down cloud provider", author="c", score=900, num_comments=400,
              url="https://example.com/3", sentiment_score=-0.6, story_type="story", created_at=NOW - 30 * 3600),
        Story(id=4, title="Old story outside every window", author="d", score=10, num_comments=1,
              url="", sentiment_score=0.0, story_type="story", created_at=NOW - 10 * 24 * 3600),
    ])
    session.commit()
    session.close()


def run_app():
    import streamlit as st

    st.cache_data.clear()  # the data cache outlives a single AppTest run
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    return at


def test_dashboard_renders(sqlite_db):
    seed(sqlite_db)
    at = run_app()
    assert not at.exception
    assert not at.error


def test_load_data_is_bounded_to_72_hours(sqlite_db):
    seed(sqlite_db)
    from dashboard.app import load_data

    load_data.clear()
    df = load_data()
    load_data.clear()
    assert sorted(df["id"]) == [1, 2, 3]


def test_search_with_regex_characters_does_not_crash(sqlite_db):
    seed(sqlite_db)
    at = run_app()
    at.text_input[0].input("C++").run()
    assert not at.exception


def test_empty_database_shows_message(sqlite_db):
    at = run_app()
    assert not at.exception
    assert at.error and "pipeline.scheduler" in at.error[0].value
