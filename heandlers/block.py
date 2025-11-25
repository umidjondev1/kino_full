import asyncio
import sqlite3
from aiogram import Router, Bot, exceptions

DB_NAME = "database.db"
router = Router()


def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users")
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users


def increase_block_count(user_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users 
        SET is_blocked = is_blocked + 1 
        WHERE user_id = ?
    """, (user_id,))
    conn.commit()
    conn.close()


async def send_broadcast(bot: Bot):
    users = get_all_users()
    for user_id in users:
        try:
            await bot.send_message(user_id, "Assalomu alaykum 👋")
        except (exceptions.BotBlocked,
                exceptions.UserDeactivated,
                exceptions.TelegramForbiddenError,
                exceptions.TelegramAPIError):
            increase_block_count(user_id)

        await asyncio.sleep(0.05)  # antiflood


# 🔄 Cheksiz loop – har 1 soatda xabar yuboradi
async def broadcast_loop(bot: Bot):
    while True:
        await send_broadcast(bot)
        await asyncio.sleep(3600)  # 1 soat kutish
