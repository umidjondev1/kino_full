import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from heandlers.register import register
from heandlers.movie import movie_router
from heandlers.admin import admin_router
from heandlers.block import router as block
from kino.config import BOT_TOKEN, admin_id 
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from base import init_db




bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

dp.include_router(register),
dp.include_router(admin_router),
dp.include_router(movie_router),








async def main():
    for admin in admin_id:
        try:
            await bot.send_message(chat_id=admin, text="Bot ishga tushdi")
        except Exception as e:
            print(f"Error sending message to {admin}: {e}")
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        init_db()
        asyncio.run(main())
    except:
        print("toxtadi")