import feedparser
import os
import smtplib
import ssl
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import markdown as md_lib


def fetch_feed(url: str, source_name: str) -> list[dict]:
    try:
        feed = feedparser.parse(url)
        articles = []
        for entry in feed.entries:
            articles.append({
                "title": getattr(entry, "title", "No Title"),
                "url": getattr(entry, "link", ""),
                "summary": getattr(entry, "summary", ""),
                "source": source_name,
            })
        return articles
    except Exception:
        return []


def deduplicate(articles: list[dict]) -> list[dict]:
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    unique: list[dict] = []
    for article in articles:
        url = article.get("url", "")
        title = article.get("title", "").strip().lower()
        if url:
            if url in seen_urls:
                continue
            seen_urls.add(url)
        if title and title in seen_titles:
            continue
        seen_titles.add(title)
        unique.append(article)
    return unique
