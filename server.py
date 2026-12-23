import asyncio, json, os, random, string
from aiohttp import web, WSMsgType
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.environ["BOT_TOKEN"]
PAGE_URL = "https://stasbaback-glitch.github.io/Yktg/"
SERVER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "localhost")
PORT = int(os.environ.get("PORT", 8080))

bot = Bot(TOKEN)
dp = Dispatcher()

rooms = {}

def game_button(code, uid):
    url = f"{PAGE_URL}?room={code}&uid={uid}&server={SERVER_HOST}"
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Играть", web_app=WebAppInfo(url=url))
    ]])

@dp.message(Command("start"))
async def start(m: Message):
    await m.answer("Привет! Напиши /play, чтобы создать игру, или /join КОД, чтобы войти.")

@dp.message(Command("play"))
async def play(m: Message):
    code = "".join(random.choices(string.ascii_uppercase, k=4))
    rooms[code] = {"players": [m.from_user.id], "sockets": {}}
    await m.answer(f"Комната {code}. Пусть друг напишет: /join {code}")

@dp.message(Command("join"))
async def join(m: Message, command: CommandObject):
    code = (command.args or "").strip().upper()
    room = rooms.get(code)
    if not room or len(room["players"]) >= 2 or m.from_user.id in room["players"]:
        return await m.answer("Такой комнаты нет, или она занята.")
    room["players"].append(m.from_user.id)
    for uid in room["players"]:
        await bot.send_message(uid, "Оба на месте! Жми кнопку.", reply_markup=game_button(code, uid))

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
