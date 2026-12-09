from transformation.sentiment import score_sentiment


def test_sentiment_range_and_direction():
    good = score_sentiment("This is a wonderful, amazing release")
    bad = score_sentiment("Terrible outage causes awful data loss")
    assert -1 <= bad < 0 < good <= 1


def test_sentiment_empty():
    assert score_sentiment("") == 0.0
