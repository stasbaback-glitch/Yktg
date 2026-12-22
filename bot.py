import telebot
import random
TOKEN = '9021371804:AAE1S5c6vh7D4iBLkGTe5M61kb6gdDaXWzo'
bot = telebot.TeleBot(TOKEN)
users_games = {}
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
  characters = ["Спанч Боб", "Патрик", "Сквидвард", "Мистер Крабс", "Планктон", "Сэнди"]
  target_char = random.choice(characters)
  users_games[message.chat.id] = {'target': target_char, 'attempts': 0}
  bot.reply_to(message, "Привет! Добро пожаловать в игру «Угадай кто»! Кто-то из них загадан.")
@bot.message_handler(func=lambda message: True)
def handle_guess(message):
  chat_id = message.chat.id
  if chat_id not in users_games:
    bot.reply_to(message, "Напиши /start, чтобы начать игру.")
    return
    users_games[chat_id]['attempts'] += 1
    guess = message.text.strip().lower()
    target = users_games[chat_id]['target'].lower()
  if guess == target:
    attempts = users_games[chat_id]['attempts']
    bot.reply_to(message, f"Поздравляю! Ты угадал персонажа {users_games[chat_id]['target']} за {attempts} попыток(-и).")
    del users_games[chat_id]
  else:
    bot.reply_to(message, "Не угадал. Попробуй еще раз!")
bot.polling(none_stop=True)
