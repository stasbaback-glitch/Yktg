import asyncio, json, os, random, string
from urllib.parse import quote
from aiohttp import web, WSMsgType
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject
from aiogram.types import (
    Message, CallbackQuery, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
)

TOKEN = os.environ["BOT_TOKEN"]
PAGE_URL = "https://stasbaback-glitch.github.io/Yktg/"
SERVER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "localhost")
PORT = int(os.environ.get("PORT", 8080))

# Все игры тут. Новая игра: добавь строку и положи страницу в репозиторий.
GAMES = {
    "who": {"title": "Угадай, кто?", "page": "index.html"},
    "croc": {"title": "Крокодил", "page": "crocodile.html"},
    "ttt": {"title": "Крестики-нолики", "page": "tictactoe.html"},
}

bot = Bot(TOKEN)
dp = Dispatcher()

rooms = {}

menu = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Играть")]],
    resize_keyboard=True,
    is_persistent=True,
)

def games_menu():
    rows = [
        [InlineKeyboardButton(text=g["title"], callback_data=f"new:{key}")]
        for key, g in GAMES.items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)

def game_button(code, uid, game):
    page = GAMES[game]["page"]
    url = f"{PAGE_URL}{page}?room={code}&uid={uid}&server={SERVER_HOST}"
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Играть", web_app=WebAppInfo(url=url))
    ]])

async def show_menu(m: Message):
    await m.answer("Во что играем?", reply_markup=games_menu())

async def create_game(user_id: int, m: Message, game: str):
    code = "".join(random.choices(string.ascii_uppercase, k=4))
    rooms[code] = {"game": game, "players": [user_id], "sockets": {}}
    me = await bot.get_me()
    title = GAMES[game]["title"]
    link = f"https://t.me/{me.username}?start=join_{code}"
    share = "https://t.me/share/url?url=" + quote(link) + "&text=" + quote(f"Сыграем в «{title}»?")
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Позвать друга", url=share)
    ]])
    await m.answer(f"Игра «{title}» создана! Отправь другу ссылку:\n" + link, reply_markup=kb)

async def join_room(m: Message, code: str):
    room = rooms.get(code)
    if not room or len(room["players"]) >= 2 or m.from_user.id in room["players"]:
        return await m.answer("Такой игры нет, или она уже занята.", reply_markup=menu)
    room["players"].append(m.from_user.id)
    await m.answer("Заходим в игру!", reply_markup=menu)
    title = GAMES[room["game"]]["title"]
    for uid in room["players"]:
        await bot.send_message(
            uid, f"Оба на месте! «{title}». Жми кнопку.",
            reply_markup=game_button(code, uid, room["game"]),
        )

@dp.message(Command("start"))
async def start(m: Message, command: CommandObject):
    arg = command.args or ""
    if arg.startswith("join_"):
        return await join_room(m, arg[5:].upper())
    await m.answer("Привет! Жми «Играть» внизу.", reply_markup=menu)

@dp.message(Command("play"))
async def play(m: Message):
    await show_menu(m)

@dp.message(F.text == "Играть")
async def play_button(m: Message):
    await show_menu(m)

@dp.callback_query(F.data.startswith("new:"))
async def new_game(call: CallbackQuery):
    key = call.data.split(":", 1)[1]
    await call.answer()
    if key not in GAMES:
        return
    await create_game(call.from_user.id, call.message, key)

@dp.message(Command("join"))
async def join(m: Message, command: CommandObject):
    await join_room(m, (command.args or "").strip().upper())

async def ws_handler(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    code = request.query.get("room", "")
    uid = int(request.query.get("uid", 0))
    room = rooms.get(code)
    if not room or uid not in room["players"]:
        await ws.close()
        return ws
    room["sockets"][uid] = ws
    if len(room["sockets"]) == 2:
        for s in room["sockets"].values():
            await s.send_str(json.dumps({"type": "ready"}))
    async for msg in ws:
        if msg.type == WSMsgType.TEXT:
            for other_id, other_ws in room["sockets"].items():
                if other_id != uid:
                    await other_ws.send_str(msg.data)
    room["sockets"].pop(uid, None)
    return ws

async def index(request):
    return web.Response(text="ok")

async def main():
    app = web.Application()
    app.add_routes([web.get("/", index), web.get("/ws", ws_handler)])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()
    await dp.start_polling(bot)

asyncio.run(main())
