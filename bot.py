import os
import telebot
import time

token = '9021371804:AAErOYLPO9iwe9bqvPGunBGKzO-DqKguY8w'

bot = telebot.TeleBot(token)

@bot.message_handler(func=lambda message: True)
def handle_guess(message):
    try:
        text = message.text.lower().strip()
        if message.text.isdigit():
            bot.reply_to(message, "Кажется, нужно выбрать номер.")
        else:
            bot.reply_to(message, "Принято, записал!")
    except Exception as e:
        print(f"Ошибка: {e}")

while True:
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e:
        print(f"Сбой пуллинга, перезапуск... {e}")
        time.sleep(5)
