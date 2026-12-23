import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telebot import TeleBot

TOKEN = "9021371804:AAEr0YLP09iwe9bqvPGunBGkz0-DqKguY8w"
PORT = int(os.environ.get("PORT", 8080))

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_web_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    server.serve_forever()

bot = TeleBot(TOKEN)

@bot.message_handler(func=lambda message: True)
def handle_guess(message):
    try:
        if message.text.isdigit():
            bot.reply_to(message, "Кажется, нужно выбрать номер.")
        else:
            bot.reply_to(message, "Принято, записал!")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_web_server, daemon=True)
    server_thread.start()
    
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"Сбой пуллинга: {e}")
