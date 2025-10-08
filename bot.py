import os
import requests
from openpyxl import load_workbook
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from flask import Flask

# ----------------------------
# Flask для Render (чтобы сервис не спал)
# ----------------------------
app = Flask(__name__)

@app.route('/')
def home():
    return "Бот группы СТ-251 работает!"

# ----------------------------
# Telegram Bot
# ----------------------------
TOKEN = os.environ["TELEGRAM_TOKEN"]  # Токен из Environment Variables
bot_app = ApplicationBuilder().token(TOKEN).build()

# Ссылка на Excel-файл
SCHEDULE_URL = "https://docs.yandex.ru/docs/view?url=ya-disk-public%3A%2F%2FG2u6am%2BaPfLVjN4bBQx5se4CgvhZz7fJrbYFk8rQhVrCHXWHDKYdDWALjqMHzZ%2Bwq%2FJ6bpmRyOJonT3VoXnDag%3D%3D&name=Расписание.xlsx"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот группы СТ-251. Используй /schedule чтобы получить расписание."
    )

async def schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Получаю расписание...")
    try:
        # Скачиваем Excel-файл корректно
        response = requests.get(SCHEDULE_URL, stream=True)
        with open("schedule.xlsx", "wb") as f:
            f.write(response.content)

        wb = load_workbook("schedule.xlsx")
        sheet = wb.active

        # Собираем текст расписания
        text = ""
        for row in sheet.iter_rows(min_row=2, values_only=True):
            text += " | ".join([str(cell) for cell in row if cell is not None]) + "\n"

        await update.message.reply_text(text if text else "Расписание пустое.")
    except Exception as e:
        await update.message.reply_text(f"Ошибка при получении расписания: {e}")

# Регистрируем команды
bot_app.add_handler(CommandHandler("start", start))
bot_app.add_handler(CommandHandler("schedule", schedule))

# ----------------------------
# Запуск бота и Flask
# ----------------------------
import threading

def run_bot():
    bot_app.run_polling()

# Запускаем Telegram бота в отдельном потоке
threading.Thread(target=run_bot).start()

# Запускаем Flask для Render
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
