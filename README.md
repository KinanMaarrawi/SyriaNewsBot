# Syria News Bot

A Telegram bot that collects Syria news from several RSS feeds, removes duplicate stories, and sends you a short AI summary on demand or on a schedule.

**Status:** unfinished personal project. The core works (fetching, ranking, de-duplicating, summarising, scheduling), but schedules are kept in memory and are lost when the bot restarts.

## What it does

- Pulls headlines from seven feeds: SANA, The New York Times, the Daily Mail, The Guardian, AJ+, Al Arabiya English and BBC Middle East.
- Scores each article by Syria-related keywords (places, actors), each source's weight, and how recent it is, then keeps the top five.
- Drops near-duplicate stories using TF-IDF cosine similarity (threshold 0.75), so one event covered by five outlets appears once.
- Asks `gpt-4o-mini` for a 3–5 point brief based only on the headlines. The prompt tells it not to add names or facts that aren't in the text.
- In Telegram, `/start` offers **Instant News** and **Schedule**. A schedule is daily, or weekly on Mondays, at a time you send as `HH:MM` (UTC).

## Running it

Requires Python 3.10+, a Telegram bot token from [@BotFather](https://t.me/BotFather), and an OpenAI API key.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # add TELEGRAM_BOT_TOKEN and OPENAI_API_KEY
python bot.py
```

## Code

| File | Purpose |
|---|---|
| `news.py` | RSS fetching, relevance and freshness scoring, de-duplication |
| `ai.py` | The summary prompt and OpenAI call |
| `bot.py` | Telegram handlers and scheduling (python-telegram-bot JobQueue) |

## Limitations

- The summary only sees headlines, not article text, so it can miss nuance. Don't rely on it as your main news source.
- Schedules and preferences live in memory only.
- No rate limiting. Anyone who finds the bot can use it, and each request costs an OpenAI call.
