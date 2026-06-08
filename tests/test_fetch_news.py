from unittest.mock import patch, MagicMock
from fetch_news import fetch_feed, deduplicate


def test_fetch_feed_returns_articles():
    mock_entry = MagicMock()
    mock_entry.title = "Test Article"
    mock_entry.link = "https://example.com/article"
    mock_entry.summary = "A short summary"

    mock_feed = MagicMock()
    mock_feed.entries = [mock_entry]

    with patch("fetch_news.feedparser.parse", return_value=mock_feed):
        articles = fetch_feed("https://example.com/rss", "Test Source")

    assert len(articles) == 1
    assert articles[0]["title"] == "Test Article"
    assert articles[0]["url"] == "https://example.com/article"
    assert articles[0]["summary"] == "A short summary"
    assert articles[0]["source"] == "Test Source"


def test_fetch_feed_handles_exception():
    with patch("fetch_news.feedparser.parse", side_effect=Exception("timeout")):
        articles = fetch_feed("https://bad.example.com/rss", "Bad Source")

    assert articles == []


def test_fetch_feed_handles_missing_fields():
    mock_entry = MagicMock(spec=[])  # no attributes at all
    mock_entry.configure_mock(**{})

    mock_feed = MagicMock()
    mock_feed.entries = [mock_entry]

    with patch("fetch_news.feedparser.parse", return_value=mock_feed):
        articles = fetch_feed("https://example.com/rss", "Sparse Source")

    assert len(articles) == 1
    assert articles[0]["title"] == "No Title"
    assert articles[0]["url"] == ""
    assert articles[0]["summary"] == ""
    assert articles[0]["source"] == "Sparse Source"


def test_fetch_feed_empty_feed():
    mock_feed = MagicMock()
    mock_feed.entries = []

    with patch("fetch_news.feedparser.parse", return_value=mock_feed):
        articles = fetch_feed("https://example.com/rss", "Empty Source")

    assert articles == []


def test_deduplicate_by_url():
    articles = [
        {"title": "Article One", "url": "https://example.com/1", "summary": "", "source": "A"},
        {"title": "Article One Copy", "url": "https://example.com/1", "summary": "", "source": "B"},
    ]
    result = deduplicate(articles)
    assert len(result) == 1
    assert result[0]["title"] == "Article One"


def test_deduplicate_by_title():
    articles = [
        {"title": "Same Title", "url": "https://example.com/1", "summary": "", "source": "A"},
        {"title": "Same Title", "url": "https://example.com/2", "summary": "", "source": "B"},
    ]
    result = deduplicate(articles)
    assert len(result) == 1


def test_deduplicate_keeps_unique_articles():
    articles = [
        {"title": "Article One", "url": "https://example.com/1", "summary": "", "source": "A"},
        {"title": "Article Two", "url": "https://example.com/2", "summary": "", "source": "B"},
    ]
    result = deduplicate(articles)
    assert len(result) == 2


def test_deduplicate_empty_url_articles_not_collapsed():
    articles = [
        {"title": "Article A", "url": "", "summary": "", "source": "A"},
        {"title": "Article B", "url": "", "summary": "", "source": "B"},
    ]
    result = deduplicate(articles)
    assert len(result) == 2
