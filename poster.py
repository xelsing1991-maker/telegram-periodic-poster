import time
import asyncio
import os
from pathlib import Path
from getpass import getpass
import schedule
import telegram
from telegram.error import TelegramError

# Функция для отправки сообщения в Telegram
def send_telegram_message(token, chat_id, message):
    async def send():
        async with telegram.Bot(token=token) as bot:
            await bot.send_message(chat_id=chat_id, text=message, parse_mode='Markdown')
    try:
        asyncio.run(send())
        print('Сообщение отправлено')
    except TelegramError:
        print('Не удалось отправить сообщение: проверьте токен, чат, права и формат текста')

# Функция для отправки сообщения с заданной периодичностью
def post_message(token, chat_id):
    # Сообщение с эмодзи
    message_path = Path(os.getenv('TELEGRAM_MESSAGE_FILE', 'message.txt'))
    message = message_path.read_text(encoding='utf-8').strip()
    if not message:
        raise ValueError('Файл сообщения пуст')
    send_telegram_message(token, chat_id, message)

# Основная функция для планирования отправок
def schedule_posting(token, chat_id, interval):
    schedule.every(interval).minutes.do(post_message, token=token, chat_id=chat_id)
    print(f"Scheduled to send message every {interval} minutes.")

    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    # Получение параметров от пользователя
    token = getpass("Введите токен вашего Telegram бота: ").strip()
    chat_id = input("Введите ID группы или чата: ")
    interval = int(input("Введите интервал отправки сообщения в минутах: "))

    if interval <= 0:
        raise ValueError('Интервал должен быть больше нуля')

    # Запуск планировщика
    schedule_posting(token, chat_id, interval)
