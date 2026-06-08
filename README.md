# Automated Daily Macro Newsletter

Fetches macroeconomic RSS feeds, filters by keyword, generates a daily digest, and emails it as HTML — fully automated via GitHub Actions.

## Quick Start

### 1. Fork or push this repo to GitHub

### 2. Create a Gmail App Password

1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Sign in → type `DailyBrief` in the app name field → click **Create**
3. Copy the 16-character App Password shown

> **Important:** App Passwords only work when 2-Step Verification is enabled on your Google account.

### 3. Add GitHub Repository Secrets

Go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret name | Example value | Description |
|-------------|--------------|-------------|
| `SMTP_SERVER` | `smtp.gmail.com` | Gmail SMTP server |
| `SMTP_PORT` | `465` | Use 465 for SSL, 587 for STARTTLS |
| `SENDER_EMAIL` | `youremail@gmail.com` | Gmail address that sends the brief |
| `SENDER_PASSWORD` | `abcd efgh ijkl mnop` | The 16-char App Password (copy without spaces) |
| `RECEIVER_EMAIL` | `yourinbox@gmail.com` | Where the brief is delivered |

### 4. Enable the workflow

Go to **Actions → Daily Macro News Brief → Enable workflow**.

The pipeline runs automatically at **11:00 UTC daily** (~7 AM or 8 AM Chile time depending on DST).

To trigger it immediately: **Actions → Daily Macro News Brief → Run workflow**.

## Local Testing

> **Warning:** Running this script will send a real email to `RECEIVER_EMAIL`. Ensure your secrets are set correctly before running.

```bash
pip install -r requirements.txt

export SMTP_SERVER=smtp.gmail.com
export SMTP_PORT=465
export SENDER_EMAIL=you@gmail.com
export SENDER_PASSWORD="your app password"
export RECEIVER_EMAIL=you@gmail.com

python fetch_news.py
```

You can also inspect the generated `daily_brief.md` before email dispatch.

## Running Tests

```bash
pytest tests/ -v
```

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
| Chile | La Tercera | Chilean newspaper, economy and politics |

To add or replace a feed, edit the `FEEDS` list in `fetch_news.py`.
