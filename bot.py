import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telebot import TeleBot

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

bot = TeleBot(TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я загадал персонажа. Попробуй угадать его имя!")

@bot.message_handler(func=lambda message: True)
def handle_guess(message):
    try:
        text = message.text.strip().lower()
        if text.isdigit():
            bot.reply_to(message, "Попробуй угадать имя, а не цифру!")
        else:
            # Логика обработки догадки
            bot.reply_to(message, f"Принято: «{message.text}». Давай дальше!")
    except Exception as e:
        print(f"Ошибка ответа: {e}")

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_web_server, daemon=True)
    server_thread.start()
    
    bot.infinity_polling(timeout=60)
