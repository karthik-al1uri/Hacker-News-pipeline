"""Tag Hacker News stories with topics using whole-word keyword matching.

    python -m transformation.topics --limit 300 --out data/topic_stories.json
"""

import argparse
import json
import re
from typing import Any, Dict, List

TOPICS: Dict[str, List[str]] = {
    "AI_ML": ["ai", "machine learning", "llm", "llms", "gpt", "neural", "artificial intelligence", "openai",
              "anthropic", "claude", "transformer"],
    "Python": ["python", "django", "flask", "fastapi", "pandas", "numpy"],
    "Security": ["security", "vulnerability", "exploit", "hack", "hacked", "breach", "cve", "malware", "ransomware"],
    "Rust": ["rust", "cargo", "rustlang"],
    "Startups": ["startup", "startups", "founder", "founders", "venture", "funding", "yc", "y combinator"],
}

# Whole-word patterns so "ai" does not match "said" and "rust" does not match "trust".
_PATTERNS = {
    topic: re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b", re.IGNORECASE)
    for topic, keywords in TOPICS.items()
}


def topics_for(title: str) -> List[str]:
    """Return every topic whose keywords appear as whole words in the title."""
    return [topic for topic, pattern in _PATTERNS.items() if pattern.search(title or "")]


def matches_topic(title: str, keywords: List[str]) -> bool:
    """Check whether any keyword appears in the title as a whole word."""
    pattern = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b", re.IGNORECASE)
    return bool(pattern.search(title or ""))


def group_by_topic(stories: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Group cleaned stories by topic. A story can belong to several topics."""
    grouped: Dict[str, List[Dict[str, Any]]] = {topic: [] for topic in TOPICS}
    for story in stories:
        for topic in topics_for(story.get("title", "")):
            grouped[topic].append(story)
    return grouped


def main() -> None:
    from ingestion.fetch_posts import fetch_top_stories
    from transformation.clean import clean_story, deduplicate

    parser = argparse.ArgumentParser(description="Group current HN top stories by topic.")
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument("--out", default="data/topic_stories.json")
    args = parser.parse_args()

    stories = deduplicate([s for s in map(clean_story, fetch_top_stories(limit=args.limit)) if s])
    grouped = group_by_topic(stories)
    with open(args.out, "w") as f:
        json.dump(grouped, f, indent=2)
    for topic, items in grouped.items():
        print(f"{topic:10} {len(items):4d}")
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
