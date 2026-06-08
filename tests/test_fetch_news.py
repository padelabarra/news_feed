import pytest
from unittest.mock import patch, MagicMock
from fetch_news import fetch_feed, deduplicate, categorize_articles, generate_markdown, send_email, main, FEEDS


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


def test_categorize_global_macro():
    articles = [
        {"title": "Global markets rally on supply chain news", "summary": "", "url": "https://example.com/1", "source": "CNBC"},
    ]
    result = categorize_articles(articles)
    assert len(result["Global & Macro"]) == 1


def test_categorize_us():
    articles = [
        {"title": "Federal Reserve raises rates", "summary": "", "url": "https://example.com/2", "source": "NPR"},
    ]
    result = categorize_articles(articles)
    assert len(result["United States"]) == 1


def test_categorize_china():
    articles = [
        {"title": "Beijing announces new yuan policy", "summary": "", "url": "https://example.com/3", "source": "CGTN"},
    ]
    result = categorize_articles(articles)
    assert len(result["China"]) == 1


def test_categorize_latam():
    articles = [
        {"title": "Argentina announces economic reforms", "summary": "", "url": "https://example.com/4", "source": "Infobae"},
    ]
    result = categorize_articles(articles)
    assert len(result["Latin America (LATAM)"]) == 1


def test_categorize_chile():
    articles = [
        {"title": "Chile copper production hits record", "summary": "", "url": "https://example.com/5", "source": "BioBioChile"},
    ]
    result = categorize_articles(articles)
    assert len(result["Chile Focus"]) == 1


def test_categorize_excludes_irrelevant():
    articles = [
        {"title": "Soccer team wins championship", "summary": "Great match", "url": "https://example.com/6", "source": "Sports"},
    ]
    result = categorize_articles(articles)
    total = sum(len(v) for v in result.values())
    assert total == 0


def test_categorize_matches_in_summary():
    articles = [
        {"title": "Economic update", "summary": "The Fed raised rates again", "url": "https://example.com/7", "source": "CBS"},
    ]
    result = categorize_articles(articles)
    assert len(result["United States"]) == 1


def test_categorize_first_match_wins():
    # "inflation" hits United States; if order mattered, "markets" would hit Global & Macro first
    # This article has keywords for both categories; it should land only in the first-matching one
    articles = [
        {"title": "US inflation and global markets update", "summary": "", "url": "https://example.com/9", "source": "CBS"},
    ]
    result = categorize_articles(articles)
    # "markets" (Global & Macro) appears first in CATEGORIES, so this article lands there
    assert len(result["Global & Macro"]) == 1
    assert len(result["United States"]) == 0


EMPTY_CATEGORIES = {
    "Global & Macro": [],
    "United States": [],
    "China": [],
    "Latin America (LATAM)": [],
    "Chile Focus": [],
}


def test_generate_markdown_includes_date():
    result = generate_markdown(EMPTY_CATEGORIES, "2026-06-06")
    assert "2026-06-06" in result


def test_generate_markdown_includes_section_headers():
    result = generate_markdown(EMPTY_CATEGORIES, "2026-06-06")
    assert "Global & Macro" in result
    assert "United States" in result
    assert "China" in result
    assert "Latin America" in result
    assert "Chile Focus" in result


def test_generate_markdown_includes_article_title_and_source():
    categories = {**EMPTY_CATEGORIES, "Chile Focus": [
        {"title": "Copper prices surge", "url": "https://example.com/copper", "summary": "Strong demand from China", "source": "BioBioChile"},
    ]}
    result = generate_markdown(categories, "2026-06-06")
    assert "Copper prices surge" in result
    assert "BioBioChile" in result


def test_generate_markdown_includes_raw_data_links():
    result = generate_markdown(EMPTY_CATEGORIES, "2026-06-06")
    assert "Banco Central de Chile" in result
    assert "InvestChile" in result


def test_generate_markdown_article_url_is_linked():
    categories = {**EMPTY_CATEGORIES, "United States": [
        {"title": "Rate hike", "url": "https://fed.gov/rates", "summary": "", "source": "NPR"},
    ]}
    result = generate_markdown(categories, "2026-06-06")
    assert "https://fed.gov/rates" in result


def test_generate_markdown_no_summary_no_double_blank():
    categories = {**EMPTY_CATEGORIES, "United States": [
        {"title": "Rate hike", "url": "https://fed.gov/rates", "summary": "", "source": "NPR"},
    ]}
    result = generate_markdown(categories, "2026-06-06")
    assert "\n\n\n" not in result
    assert "> " not in result  # no blockquote for empty summary


def test_send_email_ssl_port_465(monkeypatch):
    monkeypatch.setenv("SMTP_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "465")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "apppassword")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    mock_server = MagicMock()
    with patch("fetch_news.smtplib.SMTP_SSL") as mock_smtp_ssl:
        mock_smtp_ssl.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_ssl.return_value.__exit__ = MagicMock(return_value=False)
        send_email("<html>content</html>", "2026-06-06")

    mock_server.login.assert_called_once_with("sender@example.com", "apppassword")
    mock_server.sendmail.assert_called_once()
    args = mock_server.sendmail.call_args[0]
    assert args[0] == "sender@example.com"
    assert args[1] == "receiver@example.com"


def test_send_email_starttls_port_587(monkeypatch):
    monkeypatch.setenv("SMTP_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "apppassword")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    mock_server = MagicMock()
    with patch("fetch_news.smtplib.SMTP") as mock_smtp:
        mock_smtp.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp.return_value.__exit__ = MagicMock(return_value=False)
        send_email("<html>content</html>", "2026-06-06")

    mock_server.starttls.assert_called_once()
    mock_server.login.assert_called_once_with("sender@example.com", "apppassword")
    mock_server.sendmail.assert_called_once()


def test_send_email_subject_contains_date(monkeypatch):
    monkeypatch.setenv("SMTP_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "465")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "apppassword")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    mock_server = MagicMock()
    with patch("fetch_news.smtplib.SMTP_SSL") as mock_smtp_ssl:
        mock_smtp_ssl.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_ssl.return_value.__exit__ = MagicMock(return_value=False)
        send_email("<html>content</html>", "2026-06-06")

    import email as email_module
    from email.header import decode_header, make_header
    raw_message = mock_server.sendmail.call_args[0][2]
    msg_obj = email_module.message_from_string(raw_message)
    decoded_subject = str(make_header(decode_header(msg_obj["Subject"])))
    assert "2026-06-06" in decoded_subject
    assert "Daily Macro Brief" in decoded_subject
    assert "📊" in decoded_subject


def test_send_email_uses_smtp_username_when_set(monkeypatch):
    monkeypatch.setenv("SMTP_SERVER", "in-v3.mailjet.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USERNAME", "apikey123")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "secretkey")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    mock_server = MagicMock()
    with patch("fetch_news.smtplib.SMTP") as mock_smtp:
        mock_smtp.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp.return_value.__exit__ = MagicMock(return_value=False)
        send_email("<html>content</html>", "2026-06-08")

    mock_server.login.assert_called_once_with("apikey123", "secretkey")


def test_send_email_unsupported_port_raises(monkeypatch):
    monkeypatch.setenv("SMTP_SERVER", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "25")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "apppassword")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    with pytest.raises(ValueError, match="Unsupported SMTP_PORT"):
        send_email("<html>content</html>", "2026-06-06")


def test_main_calls_pipeline_and_writes_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SMTP_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "465")
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.com")
    monkeypatch.setenv("SENDER_PASSWORD", "apppassword")
    monkeypatch.setenv("RECEIVER_EMAIL", "receiver@example.com")

    with patch("fetch_news.feedparser.parse") as mock_parse, \
         patch("fetch_news.smtplib.SMTP_SSL") as mock_smtp:
        mock_feed = MagicMock()
        mock_feed.entries = [MagicMock(title="Test", link="https://example.com", summary="")]
        mock_parse.return_value = mock_feed
        mock_smtp.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_smtp.return_value.__exit__ = MagicMock(return_value=False)
        main()

    brief_file = tmp_path / "daily_brief.md"
    assert brief_file.exists()
    content = brief_file.read_text()
    assert "Daily Brief" in content


def test_categorize_global_macro_gdp():
    articles = [{"title": "Global GDP growth slows amid monetary tightening", "summary": "", "url": "https://example.com/t1", "source": "Bloomberg"}]
    result = categorize_articles(articles)
    assert len(result["Global & Macro"]) == 1


def test_categorize_global_macro_central_bank():
    articles = [{"title": "Central bank raises interest rate to curb inflation", "summary": "", "url": "https://example.com/t2", "source": "Bloomberg"}]
    result = categorize_articles(articles)
    assert len(result["Global & Macro"]) == 1


def test_categorize_us_federal_reserve():
    articles = [{"title": "Federal Reserve signals pause in rate hikes", "summary": "", "url": "https://example.com/t3", "source": "Yahoo Finance"}]
    result = categorize_articles(articles)
    assert len(result["United States"]) == 1


def test_categorize_us_unemployment():
    articles = [{"title": "US unemployment claims rise for third consecutive week", "summary": "", "url": "https://example.com/t4", "source": "Yahoo Finance"}]
    result = categorize_articles(articles)
    assert len(result["United States"]) == 1


def test_categorize_china_xi_jinping():
    articles = [{"title": "Xi Jinping arrives in North Korea for state visit", "summary": "", "url": "https://example.com/t5", "source": "SCMP"}]
    result = categorize_articles(articles)
    assert len(result["China"]) == 1


def test_categorize_china_hong_kong():
    articles = [{"title": "Hong Kong property prices decline for fourth quarter", "summary": "", "url": "https://example.com/t6", "source": "SCMP"}]
    result = categorize_articles(articles)
    assert len(result["China"]) == 1


def test_categorize_latam_brasil():
    articles = [{"title": "Brasil eleva tasas de interés ante presión inflacionaria", "summary": "", "url": "https://example.com/t7", "source": "Perfil"}]
    result = categorize_articles(articles)
    assert len(result["Latin America (LATAM)"]) == 1


def test_categorize_chile_ipc():
    articles = [{"title": "IPC de mayo sorprende al alza en Chile", "summary": "", "url": "https://example.com/t8", "source": "Cooperativa"}]
    result = categorize_articles(articles)
    assert len(result["Chile Focus"]) == 1


def test_categorize_chile_pib():
    articles = [{"title": "PIB chileno crece 2.3% en primer trimestre de 2026", "summary": "", "url": "https://example.com/t9", "source": "Cooperativa"}]
    result = categorize_articles(articles)
    assert len(result["Chile Focus"]) == 1
