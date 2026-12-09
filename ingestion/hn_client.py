"""Hacker News Firebase API client with timeouts, retries and connection pooling."""

from typing import Any, Dict, List, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://hacker-news.firebaseio.com/v0"
TIMEOUT = 10  # seconds

_session: Optional[requests.Session] = None


def get_session() -> requests.Session:
    """Return a shared session that retries transient errors with backoff."""
    global _session
    if _session is None:
        retry = Retry(total=3, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retry, pool_maxsize=32)
        _session = requests.Session()
        _session.mount("https://", adapter)
    return _session


def get_top_story_ids() -> List[int]:
    """Fetch the current top 500 story IDs from Hacker News."""
    response = get_session().get(f"{BASE_URL}/topstories.json", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_story_by_id(story_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single item by its HN ID. Returns None for deleted items."""
    response = get_session().get(f"{BASE_URL}/item/{story_id}.json", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()
