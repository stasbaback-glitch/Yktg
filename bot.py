importasyncio
import json
import os
import random
import string
import uuid
from aiohttp import web, WSMsgType
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

rooms = {}

BOT_TOKEN = os.getenv("BOT_TOKEN", "9021371804:AAHZcom3GzcKTi7w4ZQYN6LxHZQyQNibbFA")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://yktg.onrender.com")
PORT = int(os.getenv("PORT", "8080"))

CHARACTERS = [
    {"id": 1, "name": "Алексей", "emoji": "👨"},
    {"id": 2, "name": "Мария", "emoji": "👩"},
    {"id": 3, "name": "Дмитрий", "emoji": "🧔"},
    {"id": 4, "name": "Елена", "emoji": "👱"},
    {"id": 5, "name": "Сергей", "emoji": "👨‍🦱"},
    {"id": 6, "name": "Анна", "emoji": "👩‍🦰"},
    {"id": 7, "name": "Игорь", "emoji": "👴"},
    {"id": 8, "name": "Ольга", "emoji": "👵"},
    {"id": 9, "name": "Виктор", "emoji": "🤵"},
    {"id": 10, "name": "Наталья", "emoji": "👩‍⚕️"},
    {"id": 11, "name": "Андрей", "emoji": "👨‍🍳"},
    {"id": 12, "name": "Татьяна", "emoji": "👩‍🏫"},
]

def gen_room_code():
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

async def broadcast(room_id: str, payload: dict):
    if room_id not in rooms:
        return
    return_val = json.dumps(payload, ensure_ascii=False)
    for ws in list(rooms[room_id]["players"].keys()):
        if not ws.closed:
            await ws.send_str(return_val)

async def handle_ws(request: web.Request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    async for msg in ws:
        if msg.type == WSMsgType.TEXT:
            try:
                data = json.loads(msg.data)
                action = data.get("action")
                
                if action == "create_room":
                    room_id = gen_room_code()
                    rooms[room_id] = {"players": {}, "status": "waiting"}
                    rooms[room_id]["players"][ws] = {"name": "", "role": ""}
                    await ws.send_json({"type": "room_created", "room_id": room_id})
                elif action == "join_room":
                    room_id = data.get("room_id")
                    if room_id in rooms:
                        rooms[room_id]["players"][ws] = {"name": "", "role": ""}
                        rooms[room_id]["status"] = "ready"
                        await ws.send_json({"type": "joined_room", "room_id": room_id})
                    else:
                        await ws.send_json({"type": "error", "message": "Room not found"})
                elif action == "answer":
                    room_id = data.get("room_id")
                    answer_value = data.get("value")
                    if room_id in rooms:
                        for player_ws in rooms[room_id]["players"].keys():
                            if player_ws != ws:
                                try:
                                    await player_ws.send_json({
                                    "type": "answer",
                                    "room_id": room_id,
                                    "value": answer_value,
                                }) 
                                    except Exception as e:
                print(f"Error:{"value": answer_value,
            
            except Exception as e:
                print(f"Error: {e}")
                
    for room_id, room in list(rooms.items()):
        if ws in room["players"]:
            room["players"].pop(ws)
            if not room["players"]:
                del rooms[room_id]
    return ws

async def index(request: web.Request):
    return web.FileResponse("static/index.html")

async def health(request: web.Request):
    return web.Response(text="OK")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Играть в «Угадай кто»",
            web_app=WebAppInfo(url=WEBAPP_URL),
        )
    ]])
    await message.answer(
        "Добро пожаловать в «Угадай кто» для двух игроков!\n"
        "Нажмите кнопку ниже, чтобы открыть игру, создать комнату и отправить код другу.",
        reply_markup=kb,
    )

async def main():
    app = web.Application()
    app.router.add_static('/static', 'static')
    app.router.get("/", index)
    app.router.get("/ws", handle_ws)
    app.router.get("/health", health)
    
    asyncio.create_task(dp.start_polling(bot))
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', PORT)
    await site.start()
    
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
