import telebot
import random

# Инициализация бота с использованием вашего токена
TOKEN = '9021371804:AAE1S5c6vh7D4iBLKGTe5M61kbGdDaXWzo''
bot = telebot.TeleBot(TOKEN)

# Словарь для хранения загаданных персонажей для каждого пользователя
users_games = {}

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Добро пожаловать в игру «Угадай кто». Я загадал известного персонажа. Попробуй угадать!")
    characters = ["Гарри Поттер", "Шерлок Холмс", "Человек-паук", "Бэтмен", "Дарт Вейдер"]
    users_games[message.chat.id] = {
        'target': random.choice(characters),
        'attempts': 0
    }
    bot.send_message(message.chat.id, "Я загадал персонажа. Напиши свое предположение!")

@bot.message_handler(func=lambda message: True)
def handle_guess(message):
    chat_id = message.chat.id
    if chat_id not in users_games:
        bot.reply_to(message, "Начни новую игру с помощью команды /start")
        return

    game = users_games[chat_id]
    game['attempts'] += 1
    guess = message.text.strip()

    if guess.lower() == game['target'].lower():
        bot.reply_to(message, f"Поздравляю! Ты угадал персонажа «{game['target']}» за {game['attempts']} попыток! 🎉\nНачни новую игру с помощью /start")
        del users_games[chat_id]
    else:
        bot.reply_to(message, f"Нет, это не {guess}. Попробуй еще раз! (Попытка №{game['attempts']})")

if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()

