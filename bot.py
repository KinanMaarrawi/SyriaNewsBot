from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
    JobQueue,
)
from datetime import time as dtime
import os

from news import get_syria_news
from ai import summarize_articles


TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

user_prefs = {}


# ---------- ENTRY POINT ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("Schedule", callback_data="schedule"),
            InlineKeyboardButton("Instant News", callback_data="news"),
        ]
    ]
    await update.message.reply_text(
        "What would you like to do?",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ---------- BUTTON HANDLERS ----------
async def handle_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("Daily", callback_data="freq_daily"),
            InlineKeyboardButton("Weekly", callback_data="freq_weekly"),
        ]
    ]

    await query.edit_message_text(
        "How often should I send Syria news?",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def handle_instant_news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await send_news(query, context)


async def handle_frequency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    freq = "Daily" if query.data == "freq_daily" else "Weekly"

    user_prefs[user_id] = {"freq": freq}

    await query.edit_message_text(
        f"{freq} selected.\n\nPlease send the time in HH:MM (24h)."
    )


# ---------- TIME INPUT ----------
async def handle_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    time_str = update.message.text

    if user_id not in user_prefs:
        await update.message.reply_text("Please choose Schedule first.")
        return

    try:
        hour, minute = map(int, time_str.split(":"))
    except ValueError:
        await update.message.reply_text("Invalid format. Use HH:MM (24h).")
        return

    freq = user_prefs[user_id]["freq"]

    # remove old jobs
    for job in context.job_queue.get_jobs_by_name(str(chat_id)):
        job.schedule_removal()

    if freq == "Daily":
        context.job_queue.run_daily(
            scheduled_send,
            time=dtime(hour=hour, minute=minute),
            chat_id=chat_id,
            name=str(chat_id),
        )
    else:  # Weekly (Monday)
        context.job_queue.run_daily(
            scheduled_send,
            time=dtime(hour=hour, minute=minute),
            days=(0,),
            chat_id=chat_id,
            name=str(chat_id),
        )

    await update.message.reply_text(f"Scheduled!\nFrequency: {freq}\nTime: {time_str}")


# ---------- NEWS ----------
async def send_news(update_or_query, context: ContextTypes.DEFAULT_TYPE):
    articles = get_syria_news()

    if not articles:
        await context.bot.send_message(
            chat_id=update_or_query.effective_chat.id,
            text="No major Syria-related developments today.",
        )
        return

    msg = "*Syria News*\n\n"
    for i, a in enumerate(articles, 1):
        msg += f"{i}. [{a['title']}]({a['link']})\n"

    summary = summarize_articles(articles)
    msg += "\n*TL;DR*\n" + summary

    await context.bot.send_message(
        chat_id=update_or_query.effective_chat.id,
        text=msg,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


# ---------- SCHEDULED JOB ----------
async def scheduled_send(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.chat_id
    articles = get_syria_news()

    if not articles:
        await context.bot.send_message(
            chat_id=chat_id,
            text="No major Syria-related developments today.",
        )
        return

    msg = "*Syria News*\n\n"
    for i, a in enumerate(articles, 1):
        msg += f"{i}. [{a['title']}]({a['link']})\n"

    summary = summarize_articles(articles)
    msg += "\n*TL;DR*\n" + summary

    await context.bot.send_message(
        chat_id=chat_id,
        text=msg,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


job_queue = JobQueue()

app = ApplicationBuilder().token(TOKEN).job_queue(job_queue).build()

job_queue.set_application(app)
job_queue.start()


app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(handle_schedule, pattern="^schedule$"))
app.add_handler(CallbackQueryHandler(handle_instant_news, pattern="^news$"))
app.add_handler(CallbackQueryHandler(handle_frequency, pattern="^freq_"))
app.add_handler(MessageHandler(filters.Regex(r"^\d{2}:\d{2}$"), handle_time))

app.run_polling()
