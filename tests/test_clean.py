"""Tests for data cleaning utilities."""

from transformation.clean import clean_story, deduplicate

RAW = {
    "id": 12345,
    "title": "  Test Story ",
    "by": "testuser",
    "score": 100,
    "descendants": 50,
    "url": "https://example.com",
    "type": "story",
    "time": 1234567890,
}


def test_clean_story_returns_expected_keys():
    result = clean_story(RAW)
    expected = {"id", "title", "author", "score", "num_comments", "url", "story_type", "created_at"}
    assert set(result) == expected
    assert result["title"] == "Test Story"
    assert result["num_comments"] == 50


def test_clean_story_rejects_non_stories():
    assert clean_story({**RAW, "type": "job"}) is None
    assert clean_story(None) is None


def test_clean_story_rejects_deleted_and_untitled():
    assert clean_story({**RAW, "deleted": True}) is None
    assert clean_story({**RAW, "dead": True}) is None
    assert clean_story({**RAW, "title": None}) is None


def test_clean_story_fills_missing_fields():
    result = clean_story({"id": 1, "title": "Ask HN: x", "type": "story", "by": None, "url": None})
    assert result["author"] == "" and result["url"] == "" and result["score"] == 0


def test_deduplicate_keeps_first():
    stories = [{"id": 1, "v": "a"}, {"id": 2}, {"id": 1, "v": "b"}, None, {"id": None}]
    assert deduplicate(stories) == [{"id": 1, "v": "a"}, {"id": 2}]
