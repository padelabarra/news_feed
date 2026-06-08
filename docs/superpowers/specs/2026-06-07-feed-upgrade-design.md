# Feed Upgrade Design — Option C

**Date:** 2026-06-07
**Scope:** Replace broken/stale RSS feeds with verified working sources; expand CATEGORIES keywords to match new source vocabulary.

---

## Problem

7 of 11 current feeds return 0 articles or stale content:
- CNBC, AP News, CBS News, CGTN, Infobae, BioBioChile, El Mostrador → 0 articles
- China Daily → 100 articles dated December 2017
- Global & Macro category → 0 matched articles (no Bloomberg/Reuters in feed list)

---

## Solution

Replace broken feeds with verified free RSS sources. Add 1 extra feed per region for depth (Option C). Expand CATEGORIES keywords to match the vocabulary Bloomberg, SCMP, and Yahoo Finance actually use.

---

## Feed List (~14 feeds)

### Global & Macro (3)

| Source | URL |
|--------|-----|
| Bloomberg Markets | `https://feeds.bloomberg.com/markets/news.rss` |
| Bloomberg World | `https://feeds.bloomberg.com/news.rss` |
| Asia Times | `https://www.asiatimes.com/feed/` |

All three verified working June 2026 with current-dated articles.

### United States (2)

| Source | URL |
|--------|-----|
| NPR Business | `https://feeds.npr.org/1006/rss.xml` |
| Yahoo Finance | `https://finance.yahoo.com/news/rssindex` |

Both verified working. NPR kept from original list.

### China (2)

| Source | URL |
|--------|-----|
| SCMP China | `http://www.scmp.com/rss/4/feed/` |
| SCMP Business | `http://www.scmp.com/rss/5/feed/` |

Both verified working June 2026. Replaces China Daily (stale) and CGTN (broken). SCMP is the leading English-language Hong Kong/China news outlet — independent editorial line vs. state media.

### Latin America (3)

| Source | URL |
|--------|-----|
| BBC Mundo | `https://feeds.bbci.co.uk/mundo/rss.xml` |
| Perfil (Argentina) | `https://www.perfil.com/feed` |
| MercoPress | `https://en.mercopress.com/rss` |

BBC Mundo and Perfil verified. MercoPress to be confirmed during implementation (South Atlantic/LATAM-focused English-language outlet).

### Chile Focus (2–3)

| Source | URL |
|--------|-----|
| Cooperativa (all) | `https://www.cooperativa.cl/noticias/site/tax/port/all/rss____1.xml` |
| Cooperativa (economy) | `https://www.cooperativa.cl/noticias/economia/site/tax/port/all/rss____1.xml` |
| La Tercera / DF.cl | TBD — probe during implementation |

**Chile constraint:** La Tercera (404), Emol (redirects), BioBioChile (404), El Mostrador (404), DF.cl (404) all returned non-working URLs as of June 2026. Implementation will probe alternative URL patterns for La Tercera and Diario Financiero. If none work, the section ships with 2 Cooperativa feeds. BBC Mundo and Perfil also contribute Chile-relevant articles via keyword matching.

---

## CATEGORIES Keyword Updates

### Global & Macro
**Keep:** macroeconomy, markets, commodities, supply chain, global trade
**Add:** equity, bonds, interest rate, central bank, gdp, trade deficit, monetary

### United States
**Keep:** usa, us economy, washington, dollar, inflation, treasury, wall street, fed, rates
**Add:** federal reserve, recession, unemployment, cpi, congress

### China
**Keep:** china, beijing, yuan, pboc, tariffs, shanghai, manufacturing
**Add:** xi jinping, hong kong, renminbi, belt and road, trade surplus

### Latin America (LATAM)
**Keep:** latam, latinoamérica, argentina, brazil, perú, colombia, mercados
**Add:** brasil, elecciones, economía, petróleo, deuda

### Chile Focus
**Keep:** chile, santiago, cobre, copper, litio, lithium, inflación, tasas, banco central
**Add:** ipc, pib, minería, bcentral, hacienda, peso chileno

---

## Code Changes

### `fetch_news.py`
- Replace `FEEDS` list entirely (14 entries replacing 11)
- Expand keyword lists in `CATEGORIES` dict

### `tests/test_fetch_news.py`
- Add tests for at least 2 new keywords per category (one per major addition)
- Verify `test_main_calls_pipeline_and_writes_file` still passes (FEEDS count changes but test patches feedparser so it's unaffected)

### `README.md`
- Update the feed source list description if one exists, or note sources in a brief Sources section

---

## Out of Scope

- Changing categorization logic (still first-match-wins, keyword substring matching)
- Adding new geographic categories
- Changing email format or scheduling
- Any changes to `send_email`, `generate_markdown`, `deduplicate`, or `main()`

---

## Success Criteria

- All 5 categories return ≥ 1 article on a typical weekday run
- Global & Macro no longer shows "No relevant articles found today"
- China section shows 2026-dated content (not 2017)
- All 27 existing tests still pass
- New keyword tests pass
