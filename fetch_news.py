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
    "Global & Macro": [
        "macroeconomy", "markets", "commodities", "supply chain", "global trade",
        "equity", "bonds", "interest rate", "central bank", "gdp", "trade deficit", "monetary",
        "manufacturing",
    ],
    "United States": [
        "usa", "us economy", "washington", "dollar", "inflation", "treasury",
        "wall street", "rates",
        "federal reserve", "recession", "unemployment", "cpi", "congress",
    ],
    "China": [
        "china", "beijing", "yuan", "pboc", "tariffs", "shanghai",
        "xi jinping", "hong kong", "renminbi", "belt and road", "trade surplus",
    ],
    "Latin America (LATAM)": [
        "latam", "latinoamérica", "argentina", "brazil", "perú", "colombia", "mercados",
        "brasil", "elecciones", "economía", "petróleo", "deuda",
    ],
    "Chile Focus": [
        "chile", "santiago", "cobre", "copper", "litio", "lithium", "inflación",
        "tasas", "banco central",
        "ipc", "pib", "minería", "bcentral", "hacienda", "peso chileno",
    ],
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


SECTION_ICONS: dict[str, str] = {
    "Global & Macro": "🌎 Global & Macro Economy",
    "United States": "🇺🇸 United States",
    "China": "🇨🇳 China",
    "Latin America (LATAM)": "🏔️ Latin America (LATAM)",
    "Chile Focus": "🇨🇱 Chile Focus",
}

RAW_DATA_LINKS = (
    "## 🔗 Essential Raw Data Links\n\n"
    "- [Banco Central de Chile Press Room](https://www.bcentral.cl/en/web/banco-central/press-room)\n"
    "- [InvestChile News](https://investchile.gob.cl/news/)\n"
)


def generate_markdown(categories: dict[str, list[dict]], report_date: str) -> str:
    lines = [
        "# 📊 Daily Brief: Global, US, China & LATAM Macro Digest",
        f"**Generated on:** {report_date}",
        "",
    ]

    for category, icon_label in SECTION_ICONS.items():
        articles = categories.get(category, [])
        lines.append(f"## {icon_label}")
        if not articles:
            lines.append("*No relevant articles found today.*")
        else:
            for article in articles:
                lines.append(f"### [{article['title']}]({article['url']}) — {article['source']}")
                summary = article.get("summary", "").strip().replace("\n", " ").replace("\r", "")
                if summary:
                    lines.append(f"> {summary[:300]}")
                    lines.append("")
        lines.append("")

    lines.append(RAW_DATA_LINKS)
    return "\n".join(lines)


def send_email(html_content: str, report_date: str) -> None:
    smtp_server = os.environ["SMTP_SERVER"]
    smtp_port = int(os.environ["SMTP_PORT"])
    sender = os.environ["SENDER_EMAIL"]
    password = os.environ["SENDER_PASSWORD"]
    receiver = os.environ["RECEIVER_EMAIL"]
    smtp_username = os.environ.get("SMTP_USERNAME", sender)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"📊 Daily Macro Brief: {report_date}"
    msg["From"] = sender
    msg["To"] = receiver
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    context = ssl.create_default_context()
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(smtp_username, password)
            server.sendmail(sender, receiver, msg.as_string())
    elif smtp_port == 587:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls(context=context)
            server.login(smtp_username, password)
            server.sendmail(sender, receiver, msg.as_string())
    else:
        raise ValueError(f"Unsupported SMTP_PORT {smtp_port}. Use 465 (SSL) or 587 (STARTTLS).")


FEEDS: list[tuple[str, str]] = [
    # Global & Macro
    ("https://feeds.bloomberg.com/markets/news.rss", "Bloomberg Markets"),
    ("https://feeds.bloomberg.com/news.rss", "Bloomberg World"),
    ("https://www.asiatimes.com/feed/", "Asia Times"),
    # United States
    ("https://feeds.npr.org/1006/rss.xml", "NPR Business"),
    ("https://finance.yahoo.com/news/rssindex", "Yahoo Finance"),
    # China
    ("https://www.scmp.com/rss/4/feed/", "SCMP China"),
    ("https://www.scmp.com/rss/5/feed/", "SCMP Business"),
    # Latin America
    ("https://feeds.bbci.co.uk/mundo/rss.xml", "BBC Mundo"),
    ("https://www.perfil.com/feed", "Perfil Argentina"),
    ("https://en.mercopress.com/rss", "MercoPress"),
    # Chile
    ("https://www.cooperativa.cl/noticias/site/tax/port/all/rss____1.xml", "Cooperativa"),
    ("https://www.latercera.com/rss/", "La Tercera"),
]


def main() -> None:
    today = date.today().isoformat()

    all_articles: list[dict] = []
    for url, source in FEEDS:
        all_articles.extend(fetch_feed(url, source))

    all_articles = deduplicate(all_articles)
    categories = categorize_articles(all_articles)
    markdown_content = generate_markdown(categories, today)

    with open("daily_brief.md", "w", encoding="utf-8") as f:
        f.write(markdown_content)

    html_content = md_lib.markdown(markdown_content, extensions=["extra"])
    send_email(html_content, today)
    print(f"Daily brief generated and sent for {today}")


if __name__ == "__main__":
    main()
