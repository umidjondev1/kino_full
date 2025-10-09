from aiogram import Router, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from kino.config import admin_id as ADMINS
from base import get_movie, get_channels


movie_router = Router()

# ✅ Obuna tekshirish funksiyasi
async def check_subscription(bot: Bot, user_id: int) -> bool:
    if user_id in ADMINS:
        return True  # adminlar uchun tekshirish shart emas

    channels = get_channels()
    if not channels:
        return True

    for ch_tuple in channels:
        ch = ch_tuple[0]  # tuple ichidagi elementni olish
        try:
            member = await bot.get_chat_member(ch, user_id)
            if member.status not in ("member", "administrator", "creator"):
                return False
        except:
            return False
    return True


# 🎬 Kino chiqarish (raqam yuborganda)
@movie_router.message(lambda msg: msg.text.isdigit())
async def send_movie_handler(message: Message, bot: Bot):
    user_id = message.from_user.id
    movie_id = int(message.text)

    # ✅ Obuna tekshirish
    if not await check_subscription(bot, user_id):
        builder = InlineKeyboardBuilder()
        for ch_tuple in get_channels():
            ch = ch_tuple[0]
            if ch.startswith("@"):
                link = f"https://t.me/{ch[1:]}"  # @ olib tashlash
                builder.button(text=f"📢 {ch}", url=link)
            else:
                # Agar faqat ID bo‘lsa, link berilmaydi, matn ko‘rinadi
                builder.button(text="📢 Kanalga a’zo bo‘ling", callback_data="check_subs")
        builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
        builder.adjust(1)

        await message.answer(
            "❌ Botdan foydalanish uchun avval kanal(lar)ga a’zo bo‘ling!",
            reply_markup=builder.as_markup()
        )
        return

    # 🎬 Kino chiqaramiz
    movie = get_movie(movie_id)
    if not movie:
        await message.answer("❌ Bunday ID raqamli kino topilmadi!")
        return

    _, title, description, language, image, file, created_at = movie
    caption = f"🎬 <b>{title}</b>\n🌍 Til: {language}\n📝 {description}\n📅 {created_at}"

    if file:
        await message.answer_video(video=file, caption=caption)
    elif image:
        await message.answer_photo(photo=image, caption=caption)
    else:
        await message.answer(caption)


# 🔄 "✅ Obuna bo‘ldim" tugmasini tekshirish
@movie_router.callback_query(lambda c: c.data == "check_subs")
async def check_subs_callback(callback: CallbackQuery, bot: Bot):
    user_id = callback.from_user.id

    if await check_subscription(bot, user_id):
        await callback.message.edit_text("✅ Rahmat! Endi botdan foydalanishingiz mumkin.")
    else:
        builder = InlineKeyboardBuilder()
        for ch_tuple in get_channels():
            ch = ch_tuple[0]
            if ch.startswith("@"):
                link = f"https://t.me/{ch[1:]}"
                builder.button(text=f"📢 {ch}", url=link)
            else:
                builder.button(text="📢 Kanalga a’zo bo‘ling", callback_data="check_subs")
        builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
        builder.adjust(1)

        await callback.message.edit_text(
            "❌ Siz hali barcha kanallarga obuna bo‘lmadingiz!",
            reply_markup=builder.as_markup()
        )
