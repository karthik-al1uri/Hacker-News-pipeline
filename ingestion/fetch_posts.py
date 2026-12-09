"""Functions for fetching stories from Hacker News."""

import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List

import requests

from ingestion.hn_client import get_story_by_id, get_top_story_ids

logger = logging.getLogger(__name__)
MAX_WORKERS = 16


def _safe_get(story_id: int):
    try:
        return get_story_by_id(story_id)
    except requests.RequestException as exc:
        logger.warning("Skipping story %s: %s", story_id, exc)
        return None


def fetch_top_stories(limit: int = 100, max_workers: int = MAX_WORKERS) -> List[Dict[str, Any]]:
    """Fetch up to ``limit`` top stories concurrently, keeping HN's ranking order.

    Items that fail to download, were deleted, or are not stories (jobs, polls) are dropped.
    """
    story_ids = get_top_story_ids()[:limit]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        items = list(pool.map(_safe_get, story_ids))
    return [item for item in items if item and item.get("type") == "story"]
