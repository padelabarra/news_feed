# Feed Upgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace 7 broken/stale RSS feeds with 14 verified working sources and expand CATEGORIES keywords so every section of the daily brief contains current articles.

**Architecture:** Two changes only — the `FEEDS` list and `CATEGORIES` dict in `fetch_news.py`, plus matching tests and a README update. No changes to pipeline logic, email, or scheduling.

**Tech Stack:** Python 3.11, feedparser, pytest, existing fetch_news.py single-file architecture.

---

## File Map

| Path | Change |
|------|--------|
| `fetch_news.py` | Replace `FEEDS` list (lines 132–144); expand `CATEGORIES` keyword lists (lines 45–51) |
| `tests/test_fetch_news.py` | Add 8 new keyword tests; all existing 27 tests must keep passing |
| `README.md` | Add Sources section listing the active feeds by region |

---

### Task 1: Probe unverified feeds and finalize feed list

**Files:**
- No code changes — research only, feeds into Task 2

- [ ] **Step 1: Run probe script**

From `/Users/padelabarra/Documents/Codigo/ClaudeCode/news_feed`, run:

```python
python3 - << 'EOF'
import urllib.request

CANDIDATES = [
    ("MercoPress",            "https://en.mercopress.com/rss"),
    ("Cooperativa Economía",  "https://www.cooperativa.cl/noticias/economia/site/tax/port/all/rss____1.xml"),
    ("La Tercera feed/",      "https://www.latercera.com/feed/"),
    ("La Tercera rss",        "https://www.latercera.com/rss/"),
    ("DF.cl noticias",        "https://www.df.cl/noticias/feed"),
    ("DF.cl root",            "https://www.df.cl/feed"),
    ("Pulso",                 "https://www.pulso.cl/feed/"),
]

for name, url in CANDIDATES:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        resp = urllib.request.urlopen(req, timeout=8)
        content = resp.read(500).decode("utf-8", errors="ignore")
        is_rss = "<rss" in content or "<feed" in content or "<channel" in content
        print(f"{'✅' if is_rss else '❌'} {name}: HTTP {resp.status} | RSS={is_rss}")
    except Exception as e:
        print(f"❌ {name}: {e}")
EOF
```

- [ ] **Step 2: Build final feed list based on probe results**

Use this decision table:

| Feed | Condition |
|------|-----------|
| MercoPress | Include if ✅; drop if ❌ (LATAM stays at 2: BBC Mundo + Perfil) |
| Cooperativa Economía | Include if ✅ (second Chile feed); drop if ❌ (Chile stays at 1) |
| La Tercera or DF.cl | Include the first ✅ one as a third Chile source; drop all if none |

Write the results down — you will use them verbatim in Task 2.

---

### Task 2: Expand CATEGORIES keywords (TDD)

**Files:**
- Modify: `tests/test_fetch_news.py` (append 8 tests)
- Modify: `fetch_news.py` (expand CATEGORIES dict)

- [ ] **Step 1: Append the 8 failing tests to `tests/test_fetch_news.py`**

Add at the end of the file:

```python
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
```

- [ ] **Step 2: Run to verify tests fail**

```bash
pytest tests/test_fetch_news.py -k "gdp or central_bank or federal_reserve or unemployment or xi_jinping or hong_kong or brasil or ipc or pib" -v
```

Expected: all 9 new tests FAIL with `AssertionError` (keywords not yet in CATEGORIES).

- [ ] **Step 3: Replace CATEGORIES in `fetch_news.py`**

Find the `CATEGORIES` dict (currently lines 45–51) and replace it entirely with:

```python
CATEGORIES: dict[str, list[str]] = {
    "Global & Macro": [
        "macroeconomy", "markets", "commodities", "supply chain", "global trade",
        "equity", "bonds", "interest rate", "central bank", "gdp", "trade deficit", "monetary",
    ],
    "United States": [
        "usa", "us economy", "washington", "dollar", "inflation", "treasury",
        "wall street", "fed", "rates",
        "federal reserve", "recession", "unemployment", "cpi", "congress",
    ],
    "China": [
        "china", "beijing", "yuan", "pboc", "tariffs", "shanghai", "manufacturing",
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
```

- [ ] **Step 4: Run full test suite**

```bash
pytest tests/ -v
```

Expected: 36 passed (27 existing + 9 new), 0 failures.

- [ ] **Step 5: Commit**

```bash
git add fetch_news.py tests/test_fetch_news.py
git commit -m "feat: expand CATEGORIES keywords for Bloomberg, SCMP, and Yahoo Finance vocabulary"
```

---

### Task 3: Replace FEEDS list

**Files:**
- Modify: `fetch_news.py` (lines 132–144)

- [ ] **Step 1: Replace the FEEDS constant in `fetch_news.py`**

Find the `FEEDS` list (lines 132–144) and replace it with the list below. For Chile, include the feeds that were ✅ in Task 1 (Cooperativa Economía and/or La Tercera/DF.cl). If none of the optional Chile probes passed, use only the two Cooperativa entries shown. If MercoPress was ❌, remove that line.

```python
FEEDS: list[tuple[str, str]] = [
    # Global & Macro
    ("https://feeds.bloomberg.com/markets/news.rss", "Bloomberg Markets"),
    ("https://feeds.bloomberg.com/news.rss", "Bloomberg World"),
    ("https://www.asiatimes.com/feed/", "Asia Times"),
    # United States
    ("https://feeds.npr.org/1006/rss.xml", "NPR Business"),
    ("https://finance.yahoo.com/news/rssindex", "Yahoo Finance"),
    # China
    ("http://www.scmp.com/rss/4/feed/", "SCMP China"),
    ("http://www.scmp.com/rss/5/feed/", "SCMP Business"),
    # Latin America
    ("https://feeds.bbci.co.uk/mundo/rss.xml", "BBC Mundo"),
    ("https://www.perfil.com/feed", "Perfil Argentina"),
    ("https://en.mercopress.com/rss", "MercoPress"),          # remove if ❌ in Task 1
    # Chile
    ("https://www.cooperativa.cl/noticias/site/tax/port/all/rss____1.xml", "Cooperativa"),
    ("https://www.cooperativa.cl/noticias/economia/site/tax/port/all/rss____1.xml", "Cooperativa Economía"),  # include if ✅ in Task 1
    # Add La Tercera or DF.cl here if ✅ in Task 1
]
```

- [ ] **Step 2: Run full test suite**

```bash
pytest tests/ -v
```

Expected: all tests pass (the `test_main_calls_pipeline_and_writes_file` test mocks feedparser, so it is unaffected by feed URL changes).

- [ ] **Step 3: Live pipeline smoke test (no email)**

```python
python3 - << 'EOF'
import fetch_news
from datetime import date

today = date.today().isoformat()
print(f"Fetching feeds for {today}...")

all_articles = []
for url, source in fetch_news.FEEDS:
    articles = fetch_news.fetch_feed(url, source)
    print(f"  {source}: {len(articles)} articles")
    all_articles.extend(articles)

all_articles = fetch_news.deduplicate(all_articles)
print(f"\nAfter dedup: {len(all_articles)} unique articles")

categories = fetch_news.categorize_articles(all_articles)
for cat, arts in categories.items():
    print(f"  {cat}: {len(arts)}")

with open("daily_brief.md", "w", encoding="utf-8") as f:
    f.write(fetch_news.generate_markdown(categories, today))
print("\nWritten to daily_brief.md")
EOF
```

Expected: every category shows ≥ 1 article; Global & Macro is no longer 0; China shows 2026-dated content.

- [ ] **Step 4: Commit**

```bash
git add fetch_news.py
git commit -m "feat: replace feed list with 14 verified sources across all regions"
```

---

### Task 4: Update README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Add a Sources section to `README.md`**

Read the file and append the following section before the final newline (after "Running Tests"):

```markdown
## Sources

The pipeline fetches from these free, publicly accessible RSS feeds:

| Region | Outlet | Notes |
|--------|--------|-------|
| Global & Macro | Bloomberg Markets | Real-time market and finance news |
| Global & Macro | Bloomberg World | Broader global economic coverage |
| Global & Macro | Asia Times | Asia-Pacific political economy |
| United States | NPR Business | US economy and policy |
| United States | Yahoo Finance | Markets, earnings, macro data |
| China | SCMP China | South China Morning Post — China politics and economy |
| China | SCMP Business | South China Morning Post — Asia business |
| Latin America | BBC Mundo | Spanish-language LATAM coverage |
| Latin America | Perfil | Argentine business and politics |
| Latin America | MercoPress | South Atlantic and LATAM English-language news |
| Chile | Cooperativa | Chile news and general coverage |
| Chile | Cooperativa Economía | Chile economy section |

To add or replace a feed, edit the `FEEDS` list in `fetch_news.py`.
```

- [ ] **Step 2: Run tests to confirm nothing broke**

```bash
pytest tests/ -v
```

Expected: all tests pass.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: add Sources section listing active RSS feeds by region"
```

---

## Self-Review Against Spec

| Spec Requirement | Task |
|-----------------|------|
| Replace 7 broken feeds | Task 3 |
| 3 Global & Macro feeds (Bloomberg ×2, Asia Times) | Task 3 |
| 2 US feeds (NPR + Yahoo Finance) | Task 3 |
| 2 China feeds (SCMP China + SCMP Business) | Task 3 |
| 3 LATAM feeds (BBC Mundo + Perfil + MercoPress) | Task 3 |
| 2–3 Chile feeds (Cooperativa + probed alternatives) | Tasks 1 + 3 |
| Expand Global & Macro keywords (equity, bonds, gdp, central bank…) | Task 2 |
| Expand US keywords (federal reserve, unemployment, cpi…) | Task 2 |
| Expand China keywords (xi jinping, hong kong, renminbi…) | Task 2 |
| Expand LATAM keywords (brasil, elecciones, economía…) | Task 2 |
| Expand Chile keywords (ipc, pib, minería, bcentral…) | Task 2 |
| Tests for new keywords | Task 2 |
| All 27 existing tests still pass | Tasks 2, 3, 4 |
| README updated with source list | Task 4 |
| Live smoke test shows ≥ 1 article per category | Task 3 Step 3 |
