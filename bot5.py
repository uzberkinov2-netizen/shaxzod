import asyncio
import os
import aiohttp
from aiohttp import web

# ================= SOZLAMALAR =================
BOT_TOKEN = "9001378081:AAEhjLprfdlr4dY8jky6K6Ar2xgVjynaqww"
WEBAPP_URL = "https://shlokoblok.netlify.app/"
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"


async def tg_call(session: aiohttp.ClientSession, method: str, payload: dict):
    url = f"{API_BASE}/{method}"
    try:
        async with session.post(url, json=payload, timeout=15) as resp:
            return await resp.json()
    except Exception as e:
        print(f"TG API xato ({method}):", e)
        return None


async def setup_menu_button(session: aiohttp.ClientSession):
    await tg_call(session, "setChatMenuButton", {
        "menu_button": {
            "type": "web_app",
            "text": "Ochish",
            "web_app": {"url": WEBAPP_URL},
        }
    })


async def send_start_message(session: aiohttp.ClientSession, chat_id: int):
    keyboard = {
        "inline_keyboard": [
            [
                {
                    "text": "Ochish",
                    "web_app": {"url": WEBAPP_URL},
                }
            ]
        ]
    }
    await tg_call(session, "sendMessage", {
        "chat_id": chat_id,
        "text": "Ilovani ochish uchun <b>Ochish</b> tugmasini bosing.",
        "parse_mode": "HTML",
        "reply_markup": keyboard,
    })


async def bot_polling_loop():
    offset = 0
    print("Bot ishga tushdi...")
    async with aiohttp.ClientSession() as session:
        await setup_menu_button(session)
        while True:
            res = await tg_call(session, "getUpdates", {
                "offset": offset,
                "timeout": 25,
                "allowed_updates": ["message"],
            })
            if res and res.get("ok"):
                for upd in res.get("result", []):
                    offset = upd["update_id"] + 1
                    msg = upd.get("message") or {}
                    text = (msg.get("text") or "").strip()
                    chat_id = msg.get("chat", {}).get("id")
                    if chat_id and text == "/start":
                        await send_start_message(session, chat_id)
            else:
                await asyncio.sleep(2)


async def health_handler(request):
    return web.Response(text="OK")


async def main():
    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/health", health_handler)

    port = int(os.environ.get("PORT", 10000))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    await bot_polling_loop()


if __name__ == "__main__":
    asyncio.run(main())
