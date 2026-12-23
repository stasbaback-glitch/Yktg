import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from telebot import types

TOKEN = "9021371804:AAFzWJuV8ByDNcH_8m5t0Y2rvHyZd3oHiH8"
PORT = int(os.environ.get("PORT", 8080))

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_web_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    server.serve_forever()

bot = telebot.TeleBot(TOKEN)

# Генерация главного меню с кнопками
def get_main_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    item_start = types.InlineKeyboardButton("Начать игру", callback_data="start_game")
    item_friends = types.InlineKeyboardButton("Пригласить друзей", callback_data="invite_friends")
    item_rules = types.InlineKeyboardButton("Правила", callback_data="show_rules")
    markup.add(item_start, item_friends, item_rules)
    return markup

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    text = (
        "Привет! Это бот «Угадай кто».\n\nВыбирай действие в меню ниже."
    )
    bot.send_message(message.chat.id, text, reply_markup=get_main_keyboard())

@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id
    
    if call.data == "start_game":
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Игровой раунд запущен! Пиши свои догадки в чат или используй кнопки ответов.",
            reply_markup=None
        )
    elif call.data == "invite_friends":
        bot.answer_callback_query(call.id, "Ссылка для друзей скопирована!")
        bot.send_message(chat_id, "Отправь эту ссылку друзьям, чтобы они подключились: https://t.me/" + bot.get_me().username)
    elif call.data == "show_rules":
        bot.answer_callback_query(call.id)
        rules_text = (
            "Правила игры:\n"
            "1. Один игрок загадывает персонажа.\n"
            "2. Остальные задают наводящие вопросы.\n"
            "3. Побеждает тот, кто угадает первым!"
        )
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("В главное меню", callback_data="back_to_menu"))
        bot.edit_message_text(chat_id=chat_id, message_id=call.message.message_id, text=rules_text, reply_markup=markup)
        
    elif call.data == "back_to_menu":
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Главное меню:",
            reply_markup=get_main_keyboard()
        )

# Обработка ответов игроков в чате
@bot.message_handler(func=lambda message: True)
def handle_guesses(message):
    # Логика обработки версий персонажей
    bot.reply_to(message, f"Вариант «{message.text}» принят в игру!")

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_web_server, daemon=True)
    server_thread.start()
    
    bot.infinity_polling(timeout=60)
