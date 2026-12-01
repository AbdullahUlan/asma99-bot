import os
import logging
import asyncio
import psycopg
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
NAMES = [
("الرَّحْمَنُ", "Ар-Рахман", "Всемилостивый"),
("الرَّحِيمُ", "Ар-Рахим", "Милосердный"),
("الْمَلِكُ", "Аль-Малик", "Властелин"),
("الْقُدُّوسُ", "Аль-Куддус", "Пресвятой"),
("السَّلَامُ", "Ас-Салям", "Дарующий мир"),
]
def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10)
def init_db():
    with connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS progress (user_id BIGINT PRIMARY KEY, position INTEGER NOT NULL DEFAULT 0)")
def next_name(user_id):
    with connect() as conn:
        row = conn.execute("INSERT INTO progress (user_id, position) VALUES (%s, 1) ON CONFLICT (user_id) DO UPDATE SET position = progress.position + 1 RETURNING position", (user_id,)).fetchone()
        return (row[0]-1) % len(NAMES)
def previous_name(user_id):
    with connect() as conn:
        row = conn.execute("INSERT INTO progress (user_id, position) VALUES (%s, 1) ON CONFLICT (user_id) DO UPDATE SET position = GREATEST(1, progress.position - 1) RETURNING position", (user_id,)).fetchone()
        return (row[0]-1) % len(NAMES)

def current_position(user_id):
    with connect() as conn:
        row = conn.execute("SELECT position FROM progress WHERE user_id = %s", (user_id,)).fetchone()
        return row[0] if row else 0

def keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Назад", callback_data="prev"), InlineKeyboardButton("Далее", callback_data="next")]])

async def progress(update, context):
    position = await asyncio.to_thread(current_position, update.effective_user.id)
    await update.effective_message.reply_text(f"Шаг обучения: {position}. Доступно имён: {len(NAMES)}.")

async def navigate(update, context):
    query = update.callback_query
    await query.answer()
    if query.data not in ("prev", "next"):
        return
    action = previous_name if query.data == "prev" else next_name
    i = await asyncio.to_thread(action, update.effective_user.id)
    await show_name(update, i)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Ассаляму алейкум! Это бот для изучения прекрасных имён Аллаха.\n/next — следующее имя\n/help — помощь")
async def lesson(update: Update, context: ContextTypes.DEFAULT_TYPE):
    i = await asyncio.to_thread(next_name, update.effective_user.id)
    await show_name(update, i)

async def show_name(update, i):
    ar, ru, meaning = NAMES[i]
    await update.effective_message.reply_text(f"{i+1}. {ar}\n{ru}\n{meaning}\n\n/next — продолжить", reply_markup=keyboard())
async def ready(app):
    await asyncio.to_thread(init_db)
    await app.bot.set_my_commands([("start","Начать"),("next","Следующее имя"),("help","Помощь"),("progress","Прогресс")])
def main():
    app = Application.builder().token(os.environ["BOT_TOKEN"]).post_init(ready).build()
    app.add_handler(CommandHandler(["start","help"], start))
    app.add_handler(CommandHandler("next", lesson))
    app.add_handler(CommandHandler("progress", progress))
    app.add_handler(CallbackQueryHandler(navigate, pattern="^(prev|next)$"))
    app.run_polling()
if __name__ == "__main__":
    main()
