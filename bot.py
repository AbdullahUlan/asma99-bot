import os
import logging
import asyncio
import psycopg
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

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
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Ассаляму алейкум! Это бот для изучения прекрасных имён Аллаха.\n/next — следующее имя\n/help — помощь")
async def lesson(update: Update, context: ContextTypes.DEFAULT_TYPE):
    i = await asyncio.to_thread(next_name, update.effective_user.id)
    ar, ru, meaning = NAMES[i]
    await update.effective_message.reply_text(f"{i+1}. {ar}\n{ru}\n{meaning}\n\n/next — продолжить")
async def ready(app):
    await asyncio.to_thread(init_db)
    await app.bot.set_my_commands([("start","Начать"),("next","Следующее имя"),("help","Помощь")])
def main():
    app = Application.builder().token(os.environ["BOT_TOKEN"]).post_init(ready).build()
    app.add_handler(CommandHandler(["start","help"], start))
    app.add_handler(CommandHandler("next", lesson))
    app.run_polling()
if __name__ == "__main__":
    main()
