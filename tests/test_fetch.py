"""Tests for HN data fetching."""

from unittest.mock import patch

import requests

from ingestion.fetch_posts import fetch_top_stories


def fake_item(story_id):
    if story_id == 3:
        return {"id": 3, "type": "job", "title": "We're hiring"}
    if story_id == 4:
        return None  # deleted item
    if story_id == 5:
        raise requests.ConnectionError("boom")
    return {"id": story_id, "type": "story", "title": f"Story {story_id}"}


def test_fetch_top_stories_filters_and_keeps_order():
    with patch("ingestion.fetch_posts.get_top_story_ids", return_value=[1, 2, 3, 4, 5, 6]), \
         patch("ingestion.fetch_posts.get_story_by_id", side_effect=fake_item):
        result = fetch_top_stories(limit=6)
    assert [s["id"] for s in result] == [1, 2, 6]


def test_fetch_respects_limit():
    with patch("ingestion.fetch_posts.get_top_story_ids", return_value=list(range(1, 50))), \
         patch("ingestion.fetch_posts.get_story_by_id", side_effect=lambda i: {"id": i, "type": "story"}) as m:
        result = fetch_top_stories(limit=10)
    assert len(result) == 10
    assert m.call_count == 10
