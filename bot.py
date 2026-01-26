from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from ai import summarize_articles
from news import get_syria_news
from datetime import time as dtime
import os


TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

user_prefs = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["Daily", "Weekly"], ["News"]]
    await update.message.reply_text(
        "How often should I send Syria news?",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            one_time_keyboard=False,
            resize_keyboard=True,
        ),
    )


async def handle_freq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_prefs[user_id] = {"freq": update.message.text}
    await update.message.reply_text("What time? (HH:MM, 24h)")


async def handle_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    time_str = update.message.text

    try:
        hour, minute = map(int, time_str.split(":"))
    except ValueError:
        await update.message.reply_text("Invalid time format. Use HH:MM (24h).")
        return

    freq = user_prefs[user_id]["freq"]

    # Remove old jobs
    for job in context.job_queue.get_jobs_by_name(str(chat_id)):
        job.schedule_removal()

    if freq == "Daily":
        context.job_queue.run_daily(
            scheduled_send,
            time=dtime(hour=hour, minute=minute),
            chat_id=chat_id,
            name=str(chat_id),
        )

    elif freq == "Weekly":
        context.job_queue.run_daily(
            scheduled_send,
            time=dtime(hour=hour, minute=minute),
            days=(0,),  # Monday; change if you want
            chat_id=chat_id,
            name=str(chat_id),
        )

    await update.message.reply_text(f"Scheduled!\nFrequency: {freq}\nTime: {time_str}")


async def send_news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    articles = get_syria_news()

    msg = "*Syria News*\n\n"
    for i, a in enumerate(articles, 1):
        msg += f"{i}. [{a['title']}]({a['link']})\n"

    summary = summarize_articles(articles)

    msg += "\n*TL;DR*\n" + summary

    await update.message.reply_text(
        msg, parse_mode="Markdown", disable_web_page_preview=True
    )


async def scheduled_send(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    chat_id = job.chat_id

    articles = get_syria_news()
    if not articles:
        await context.bot.send_message(
            chat_id=chat_id, text="No major Syria-related developments today."
        )
        return

    msg = "*Syria News*\n\n"
    for i, a in enumerate(articles, 1):
        msg += f"{i}. [{a['title']}]({a['link']})\n"

    summary = summarize_articles(articles)
    msg += "\n*TL;DR*\n" + summary

    await context.bot.send_message(
        chat_id=chat_id, text=msg, parse_mode="Markdown", disable_web_page_preview=True
    )


app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.Regex("Daily|Weekly"), handle_freq))
app.add_handler(MessageHandler(filters.Regex(r"\d{2}:\d{2}"), handle_time))
app.add_handler(CommandHandler("news", send_news))

app.run_polling()
