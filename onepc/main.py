import asyncio
import logging

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import MenuButtonWebApp, WebAppInfo, Message

import database as db
from config import BOT_TOKEN, WEB_URL, WEB_HOST, WEB_PORT, ADMINS
from handlers import admin_add, orders, start
from server import create_app

logging.basicConfig(level=logging.INFO)


async def main():
    if not BOT_TOKEN:
        raise SystemExit(".env ichida BOT_TOKEN yo'q!")
    await db.init_db()
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    me = await bot.get_me()

    runner = web.AppRunner(create_app(bot, me.username))
    await runner.setup()
    await web.TCPSite(runner, WEB_HOST, WEB_PORT).start()
    logging.info("🌐 Web server: http://localhost:%s", WEB_PORT)

    if WEB_URL.startswith("https://"):
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="❄ OnePC", web_app=WebAppInfo(url=f"{WEB_URL}/app")))
    else:
        logging.warning("WEB_URL HTTPS emas, mini app ishlamaydi.")

    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(admin_add.router, orders.router, start.router)


    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("🤖 Bot ishga tushdi: @%s | adminlar: %s", me.username, ADMINS)

    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()
        await db.close_db()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())