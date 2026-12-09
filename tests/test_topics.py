from transformation.topics import group_by_topic, matches_topic, topics_for


def test_whole_word_matching_avoids_false_positives():
    assert topics_for("He said trust matters") == []  # no "ai" in "said", no "rust" in "trust"
    assert "Rust" in topics_for("Why we rewrote our parser in Rust")
    assert "AI_ML" in topics_for("Show HN: An AI pair programmer")


def test_multi_topic_and_case_insensitive():
    topics = topics_for("PYTHON security CVE found in a popular startup's SDK")
    assert {"Python", "Security"} <= set(topics)


def test_matches_topic_helper():
    assert matches_topic("Y Combinator W26 batch", ["y combinator"])
    assert not matches_topic("Hackathon recap", ["hack"])


def test_group_by_topic():
    grouped = group_by_topic([{"title": "LLM agents in Python"}, {"title": "Gardening tips"}])
    assert len(grouped["AI_ML"]) == 1 and len(grouped["Python"]) == 1
    assert sum(len(v) for v in grouped.values()) == 2
