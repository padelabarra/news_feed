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


CATEGORIES: dict[str, list[str]] = {
    "Global & Macro": ["macroeconomy", "markets", "commodities", "supply chain", "global trade"],
    "United States": ["usa", "us economy", "washington", "dollar", "inflation", "treasury", "wall street", "fed", "rates"],
    "China": ["china", "beijing", "yuan", "pboc", "tariffs", "shanghai", "manufacturing"],
    "Latin America (LATAM)": ["latam", "latinoamérica", "argentina", "brazil", "perú", "colombia", "mercados"],
    "Chile Focus": ["chile", "santiago", "cobre", "copper", "litio", "lithium", "inflación", "tasas", "banco central"],
}


def categorize_articles(articles: list[dict]) -> dict[str, list[dict]]:
    buckets: dict[str, list[dict]] = {cat: [] for cat in CATEGORIES}
    for article in articles:
        text = (article.get("title", "") + " " + article.get("summary", "")).lower()
        for category, keywords in CATEGORIES.items():
            if any(kw in text for kw in keywords):
                buckets[category].append(article)
                break  # first matching category wins; avoids cross-listing
    return buckets
