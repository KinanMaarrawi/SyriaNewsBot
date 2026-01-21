# Syria News Telegram Bot

A lightweight Telegram bot that aggregates Syria-related news from multiple RSS sources and delivers concise AI-powered summaries on a scheduled basis.

This project was built primarily for **personal use** and as a **learning / portfolio project**, not as a production-ready news platform.

---

## What it does

- Aggregates Syria-related news from multiple international and regional RSS feeds
- Filters and ranks articles based on relevance
- Deduplicates overlapping stories
- Generates a short **TL;DR summary** using an OpenAI's ChatGPT
- Delivers updates via Telegram:
  - On-demand (`/news`)
  - On a daily or weekly schedule

The goal is to get a **high-level situational overview**, not exhaustive coverage.

---

## How it’s used

### Telegram commands
- `/start` – set delivery frequency and time
- `/news` – get the latest aggregated headlines + TL;DR
- Scheduled messages are sent automatically once configured

### Scheduling
- **Daily**: sent at the configured wall-clock time
- **Weekly**: sent once every 7 days
- Scheduling is handled in-process using `python-telegram-bot`’s JobQueue

---

## How it works (high level)

- **RSS ingestion** via `feedparser`
- **Keyword-based relevance filtering**
- **Simple story deduplication**
- **LLM-assisted summarisation** using headlines and short context snippets  
  (not full article bodies, by design)
- Deployed as a long-running service using `systemd` on an Oracle Cloud VM

---

## Caveats & limitations

This project intentionally cuts corners:

- ❌ Does **not** scrape or read full article bodies  
- ❌ Summaries are based on **headlines + brief context only**
- ❌ No persistence layer (user preferences are in-memory)
- ❌ No rate limiting, auth, or multi-user isolation
- ❌ Not hardened for adversarial input or scale
- ❌ LLM output is best-effort and may miss nuance

Because of this, **it should not be relied on as a primary news source**.

---

## Obligatory AI Disclaimer

Like most of my quick one-off projects, this project was semi-vibecoded.

The intent was to:
- explore Telegram bots
- experiment with scheduling
- deploy a small always-on service
- demonstrate real-world glue code, not perfect architecture

---

## Production readiness

This is **not production-ready** software.

It is currently:
- suitable for personal use
- suitable as a portfolio/demo project
- suitable as a foundation *if* I decide to develop it further

Turning this into a production service would require:
- persistent storage
- better source validation
- stronger ranking logic
- observability & logging
- abuse safeguards
- clearer editorial guarantees

None of that is implemented (yet).

---

## Deployment notes

- Runs on **Oracle Cloud Free Tier**
- Managed via `systemd`
- Designed to run 24/7 with automatic restarts

---

## Why this exists

I wanted:
- a low-noise way to track Syria-related developments
- something I control end-to-end
- a small but real deployed system I can point to

This repo reflects that goal.

