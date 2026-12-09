"""Data cleaning and deduplication utilities."""

from typing import Any, Dict, List, Optional


def clean_story(raw: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Normalize a raw HN item. Returns None for anything that is not a usable story."""
    if not raw or raw.get("type") != "story" or raw.get("deleted") or raw.get("dead"):
        return None
    title = (raw.get("title") or "").strip()
    if not title:
        return None

    return {
        "id": raw.get("id"),
        "title": title,
        "author": (raw.get("by") or "").strip(),
        "score": raw.get("score") or 0,
        "num_comments": raw.get("descendants") or 0,
        "url": raw.get("url") or "",
        "story_type": raw.get("type", "story"),
        "created_at": raw.get("time") or 0,
    }


def deduplicate(stories: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate stories by ID, keeping the first occurrence."""
    seen = set()
    unique = []
    for story in stories:
        if story and story.get("id") and story["id"] not in seen:
            seen.add(story["id"])
            unique.append(story)
    return unique
