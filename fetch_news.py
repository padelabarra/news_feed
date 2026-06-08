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
