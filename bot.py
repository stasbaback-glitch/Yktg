import os
import random
import string
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN", "9021371804:AAFzWJuV8ByDNcH_8m5t0Y2rvHyZd3oHiH8")
PORT = int(os.getenv("PORT", "8080"))

bot = telebot.TeleBot(TOKEN)

# In-memory storage: room_code -> room state
rooms = {}

# user_id -> room_code
user_rooms = {}


def generate_room_code(length=5):
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))


def get_main_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🎮 Создать комнату", callback_data="create_room"),
        types.InlineKeyboardButton("🚪 Присоединиться", callback_data="join_room"),
        types.InlineKeyboardButton("📜 Правила игры", callback_data="show_rules"),
    )
    return markup


def get_room_keyboard(room_code, is_host=False):
    markup = types.InlineKeyboardMarkup(row_width=1)
    if is_host:
        markup.add(
            types.InlineKeyboardButton("▶️ Начать раунд", callback_data=f"start_round:{room_code}")
        )
    markup.add(
        types.InlineKeyboardButton("📨 Пригласить друзей", callback_data=f"invite_friends:{room_code}"),
        types.InlineKeyboardButton("🏠 Главное меню", callback_data="back_to_menu"),
    )
    return markup


def get_back_keyboard():
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "⬅️ Назад в меню", callback_data="back_to_menu"
        )
    )
    return markup


class HealthCheckHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.send_header(
            "Content-Type", "text/plain; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        return


def run_http_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthCheckHandler)
    server.serve_forever()


@bot.message_handler(commands=["start", "menu"])
def send_welcome(message):
    bot.send_message(
        message.chat.id,
        "Главное меню:",
        reply_markup=get_main_keyboard(),
    )


@bot.message_handler(commands=["join"])
def cmd_join(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(
            message, "Использование: /join КОД_КОМНАТЫ"
        )
        return
    join_room_by_code(
        message.chat.id,
        message.from_user,
        parts[1].strip().upper(),
    )


def join_room_by_code(chat_id, user, code):
    room = rooms.get(code)
    if not room:
        bot.send_message(chat_id, f"Комната {code} не найдена.")
        return
    room["players"][user.id] = user.first_name or "Игрок"
    user_rooms[user.id] = code
    is_host = room["host_id"] == user.id
    bot.send_message(
        chat_id,
        f"Вы в комнате {code}. Игроков: {len(room['players'])}.",
        reply_markup=get_room_keyboard(
            code, is_host=is_host
        ),
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    user = call.from_user
    data = call.data

    if data == "create_room":
        code = generate_room_code()
        while code in rooms:
            code = generate_room_code()
        rooms[code] = {
            "host_id": user.id,
            "players": {
                user.id: user.first_name or "Игрок"
            },
            "status": "waiting",
            "secret_word": None,
            "waiting_for_word": False,
        }
        user_rooms[user.id] = code
        bot.answer_callback_query(call.id, "Комната создана!")
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=(f"Комната создана!\n" f"Код комнаты: {code}\n" f"Игроков: 1"),
            reply_markup=get_room_keyboard(
                code, is_host=True
            ),
        )

    elif data == "join_room":
        bot.answer_callback_query(call.id)
        bot.send_message(
            chat_id,
            "Отправьте команду /join КОД_КОМНАТЫ, чтобы войти.",
        )

    elif data.startswith("start_round:"):
        code = data.split(":", 1)[1]
        room = rooms.get(code)
        if not room:
            bot.answer_callback_query(
                call.id, "Комната не найдена."
            )
            return
        if room["host_id"] != user.id:
            bot.answer_callback_query(
                call.id, "Только ведущий может начать раунд."
            )
            return
        room["status"] = "setting_word"
        room["waiting_for_word"] = True
        room["secret_word"] = None
        bot.answer_callback_query(call.id, "Раунд запущен!")
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Игровой раунд запущен! Ведущий, напишите загаданного персонажа в чат.",
            reply_markup=None,
        )

    elif data.startswith("invite_friends:"):
        code = data.split(":", 1)[1]
        bot.answer_callback_query(
            call.id, "Код комнаты скопирован в сообщение!"
        )
        bot.send_message(
            chat_id,
            f"Отправь этот код друзьям, чтобы они присоединились:\n/join {code}",
        )

    elif data == "show_rules":
        bot.answer_callback_query(call.id)
        rules_text = (
            "Правила игры:\n"
            "1. Один игрок загадывает персонажа.\n"
            "2. Остальные задают наводящие вопросы и присылают варианты.\n"
            "3. Побеждает тот, кто угадает первым."
        )
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=rules_text,
            reply_markup=get_back_keyboard(),
        )

    elif data == "back_to_menu":
        bot.answer_callback_query(call.id)
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Главное меню:",
            reply_markup=get_main_keyboard(),
        )


@bot.message_handler(func=lambda message: True)
def handle_guesses(message):
    user = message.from_user
    text = (message.text or "").strip()
    if not text:
        return

    code = user_rooms.get(user.id)
    room = rooms.get(code) if code else None

    if not room:
        bot.reply_to(
            message,
            "Сначала создайте комнату или присоединитесь через /start.",
        )
        return

    # Host sets the secret character
    if room["waiting_for_word"] and user.id == room["host_id"]:
        room["secret_word"] = text.lower()
        room["waiting_for_word"] = False
        room["status"] = "playing"
        bot.reply_to(
            message,
            "Персонаж загадан! Игроки могут отправлять свои варианты.",
        )
        return

    # Players send guesses
    if room["status"] == "playing" and room["secret_word"]:
        if text.lower() == room["secret_word"]:
            winner = user.first_name or "Игрок"
            room["status"] = "waiting"
            room["secret_word"] = None
            bot.reply_to(
                message,
                f"🎉 {winner} угадал(а) персонажа! Раунд окончен.",
                reply_markup=get_room_keyboard(
                    code, is_host=(user.id == room["host_id"])
                ),
            )
        else:
            bot.reply_to(
                message,
                f"Вариант «{text}» неверный. Попробуйте ещё раз!",
            )
    else:
        bot.reply_to(
            message,
            f"Вариант «{text}» принят. Ожидаем начала раунда.",
        )


if __name__ == "__main__":
    server_thread = threading.Thread(
        target=run_http_server, daemon=True
    )
    server_thread.start()
    bot.infinity_polling(timeout=30, long_polling_timeout=30)
