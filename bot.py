import asyncio
import json
import os
import random
import string
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

BOT_TOKEN = os.getenv("BOT_TOKEN", "9021371804:AAHzcOm3GzkCTi7w4ZQYN6LxHZYQjNibbFA")

WEBAPP_URL = os.getenv("WEBAPP_URL", "https://yktg.onrender.com") # нужен HTTPS
PORT = int(os.getenv("PORT", "8080"))

CHARACTERS = [
    {"id": 1, "name": "Алексей", "emoji": "👨🦱"},
    {"id": 2, "name": "Мария", "emoji": "👩🦰"},
    {"id": 3, "name": "Дмитрий", "emoji": "🧔"},
    {"id": 4, "name": "Елена", "emoji": "👱‍♀️"},
    {
        "id": 5, "name": "Сергей", "emoji": "👨🦳"},
    {"id": 6, "name": "Анна", "emoji": "👩🦱"},
    {
        "id": 7, "name": "Игорь", "emoji": "🧑‍🎓"},
    {
        "id": 8, "name": "Ольга", "emoji": "👩💼"},
    {
        "id": 9, "name": "Виктор", "emoji": "👨🍳"},
    {
        "id": 10, "name": "Наталья", "emoji": "👩🎨"},
    {
        "id": 11, "name": "Андрей", "emoji": "🧑🚀"},
    {
        "id": 12, "name": "Татьяна", "emoji": "👩⚕️"},
]

rooms: dict[str, dict] = {}
def gen_room_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=5))

async def broadcast(room_id: str, payload: dict):
    room = rooms.get(room_id)
    if not room:
        return
    data = json.dumps(payload, ensure_ascii=False)
    for ws in list(room["players"].keys()):
        if not ws.closed:
            await ws.send_str(data)

async def handle_ws(request: web.Request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    current_room = None
    
    async for msg in ws:
        
            if msg.type != web.WSMsgType.TEXT:
                continue
            data = json.loads(msg.data)
            action = data.get("action")
        
            if action == "create":
                room_id = gen_room_code()
                rooms[room_id] = {
                    "players": {ws: {"name": data.get("name", "Игрок 1"), "secret": None}},
                    "order": [ws],
                    "turn": 0,
                    "started": False,
                }
                current_room = room_id
                await ws.send_str(json.dumps({
                    "type": "joined",
                    "room": room_id,
                    "playerIndex": 0,
                    "characters": CHARACTERS,
                }, ensure_ascii=False))

            elif action == "join":
                room_id = data.get("room", "").strip().upper()
                room = rooms.get(room_id)
                if not room or len(room["players"]) >= 2:
                    await ws.send_str(json.dumps({"type": "error", "message": "Комната не найдена или заполнена"}, ensure_ascii=False))
                    continue
                room["players"][ws] = {"name": data.get("name", "Игрок 2"), "secret": None}
                room["order"].append(ws)
                current_room = room_id
                await ws.send_str(json.dumps({
                    "type": "joined",
                    "room": room_id,
                    "playerIndex": 1,
                    "characters": CHARACTERS,
                }, ensure_ascii=False))
                await broadcast(room_id, {"type": "ready", "message": "Оба игрока подключились! Выберите своего секретного персонажа."})
            elif action == "answer":
                answer_value = data.get("value")
                if current_room:
                     await broadcast(current_room, {
                         "type": "turn_update",
                         "answer": answer_value,
                         "turn": "player1" if data.get("role") == "player2" else "player2"
                     })
                
            elif action == "select_secret" and current_room:
                room = rooms[current_room]
                room["players"][ws]["secret"] = int(data["characterId"])
                await ws.send_str(json.dumps({"type": "secret_ok", "characterId": int(data["characterId"])}))
                if len(room["players"]) == 2 and all(p["secret"] is not None for p in room["players"].values()):
                    room["started"] = True
                    await broadcast(current_room, {"type": "start", "turn": room["turn"]})

            elif action == "chat" and current_room:
                room = rooms[current_room]
                sender = room["players"][ws]["name"]
                await broadcast(current_room, {"type": "chat", "sender": sender, "text": data.get("text", "")})

            elif action == "end_turn" and current_room:
                room = rooms[current_room]
                room["turn"] = 1 - room["turn"]
                await broadcast(current_room, {"type": "turn", "turn": room["turn"]})

            elif action == "guess" and current_room:
                room = rooms[current_room]
                guess_id = int(data["characterId"])
                opponent_ws = next((p_ws for p_ws in room["players"] if p_ws is not ws), None)
                if not opponent_ws:
                    continue
                opponent_secret = room["players"][opponent_ws]["secret"]
                winner_name = room["players"][ws]["name"] if guess_id == opponent_secret else room["players"][opponent_ws]["name"]
                correct = guess_id == opponent_secret
                await broadcast(current_room, {
                    "type": "game_over",
                    "winner": winner_name,
                    "correct": correct,
                    "guessedId": guess_id,
                    "opponentSecret": opponent_secret,
                })

    if current_room and current_room in rooms:
        room = rooms[current_room]
        room["players"].pop(ws, None)
        if ws in room["order"]:
            room["order"].remove(ws)
        if not room["players"]:
            rooms.pop(current_room, None)
        else:
            await broadcast(current_room, {"type": "opponent_left"})
            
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
            text="🎮 Играть в «Угадай кто»",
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
    app.router.add_get("/", index)
    app.router.add_get("/ws", handle_ws)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"Web App server running on http://0.0.0.0:{PORT}")
    
    asyncio.create_task(dp.start_polling(bot))
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
