import os
import threading
import requests
from io import BytesIO
from flask import Flask
from openpyxl import load_workbook
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ---- Flask сервер для Render ----
app = Flask("")

@app.route("/")
def home():
    return "Bot is alive!"

threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))).start()

# ---- Telegram Bot ----
TOKEN = os.environ["TELEGRAM_TOKEN"]  # Токен берём из переменной окружения
app_bot = ApplicationBuilder().token(TOKEN).build()

# Ссылка на Excel с расписанием
SCHEDULE_URL = "https://docs.yandex.ru/docs/view?url=ya-disk-public%3A%2F%2FG2u6am%2BaPfLVjN4bBQx5se4CgvhZz7fJrbYFk8rQhVrCHXWHDKYdDWALjqMHzZ%2Bwq%2FJ6bpmRyOJonT3VoXnDag%3D%3D&name=Расписание.xlsx"

def get_schedule():
    response = requests.get(SCHEDULE_URL)
    response.raise_for_status()
    file = BytesIO(response.content)
    wb = load_workbook(file)
    sheet = wb.active

    schedule_text = ""
    for row in sheet.iter_rows(values_only=True):
        schedule_text += " | ".join([str(cell) if cell else "" for cell in row]) + "\n"
    return schedule_text

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот группы СТ-251. Используй /schedule чтобы получить расписание."
    )

async def schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Получаю расписание...")
    try:
        text = get_schedule()
        if len(text) > 4096:
            for i in range(0, len(text), 4000):
                await update.message.reply_text(text[i:i+4000])
        else:
            await update.message.reply_text(text)
    except Exception as e:
        await update.message.reply_text(f"Ошибка при получении расписания: {e}")

app_bot.add_handler(CommandHandler("start", start))
app_bot.add_handler(CommandHandler("schedule", schedule))

print("Бот запущен...")
app_bot.run_polling()
