import asyncio
from aiogram import Router, types, Bot, F
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest 
from aiogram.types import ChatMemberUpdated
import re # URL tekshirish uchun

from kino.config import admin_id as ADMINS
from base import add_user, get_channels, block_user, unblock_user, get_social_channels 
# Eslatma: utils.py da check_subscription funksiyasi mavjud bo'lishi kerak.
from kino.utils import check_subscription 

register = Router()


# =================== YORDAMCHI FUNKSIYALAR =================== #

# URL to'g'ri kiritilganini tekshirish
def is_valid_url(url: str) -> bool:
    """URL https:// yoki http:// bilan boshlanganini tekshiradi."""
    return url and (url.startswith('http://') or url.startswith('https://'))

## Kanallar ro‘yxati keyboard funksiyasi (URL xatosi himoyasi qo'shildi)
def build_channels_keyboard(bot: Bot):
    builder = InlineKeyboardBuilder()
    
    # 1. Majburiy Telegram Kanallari
    channels = get_channels()  # [(ch_id, ch_link), ...]
    for ch_id, ch_link in channels:
        final_link = ch_link
        
        # URL XATOSI HIMOYA QISMI
        if not is_valid_url(ch_link):
            # Agar bazada link o'rniga ID kiritilgan bo'lsa, uni t.me havolasiga aylantirishga urinish
            # ID dan -100 ni olib tashlab, public link yasaymiz.
            if ch_id.startswith('-100'):
                invite_hash = ch_id.replace('-100', '')
                final_link = f"https://t.me/c/{invite_hash}"
            else:
                # Agar ID emas, lekin link ham emas bo'lsa, xato beradi (Lekin bazada faqat ID va Link bor deb faraz qilamiz)
                continue 
        
        builder.button(text=f"📢 Telegram kanaliga obuna bo‘lish", url=final_link)
        
    # 2. Ijtimoiy Tarmoq Kanallari
    social_channels = get_social_channels()
    for social_id, platform, link in social_channels:
        if is_valid_url(link): # Ijtimoiy tarmoq linki to'g'ri ekanligini tekshirish
            emoji = "📸" if platform == "instagram" else "▶️"
            text = f"{emoji} {platform.capitalize()} ga o‘tish (Majburiy)"
            builder.button(text=text, url=link)
        
    # 3. Tasdiqlash tugmasi
    builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
    
    builder.adjust(1) 
    return builder.as_markup()


# =================== HANDLERLAR =================== #

## /start buyrug‘i uchun handler
@register.message(CommandStart())
async def start_handler(message: types.Message, bot: Bot):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name

    add_user(user_id, username, first_name, last_name)

    # 👑 Admin uchun buyruqlar menyusi 
    if user_id in ADMINS:
        text = (
            "👑 Salom, admin!\n\n"
            "📋 Sizning buyruqlaringiz:\n"
            
            "--- **Kino Boshqaruvi** ---\n"
            "/movies – 🎬 Kinolarni idlarini korish\n"
            "/addmovie – 🎬 Kino qo‘shish\n"
            "/edit_movie – 🖊 Kinoni tahrirlash\n"
            "/remove_movie – 🗑 Kino o‘chirish\n\n"
            
            "--- **Telegram Kanallar** ---\n"
            "/addchannel – ➕ Majburiy kanal qo‘shish\n"
            "/removechannel – 🗑 Majburiy kanal o‘chirish\n\n"
            
            "--- **Ijtimoiy Tarmoqlar** ---\n"
            "/add_social – ➕ Ijtimoiy kanal (Insta/YT) qo‘shish\n"
            "/remove_social – 🗑 Ijtimoiy kanal o‘chirish\n"
            "/channels – 📢 Barcha kanallar ro‘yxati\n\n"
            
            "--- **Bot** ---\n"
            "/stats – 📊 Statistika\n"
        )
        await message.answer(text)
        return

    # Oddiy user uchun majburiy obuna tekshiruvi
    channels = get_channels()
    if channels or get_social_channels(): 
        unsubscribed_channels = await check_subscription(bot, user_id, channels) 
        
        if unsubscribed_channels or get_social_channels(): 
            await message.answer(
                "❌ Botdan foydalanish uchun **barcha** kanallarga obuna bo‘lish **MAJBURIY**.\n\n"
                "Iltimos, yuqoridagi barcha **Telegram** va **Ijtimoiy tarmoq** sahifalariga obuna bo‘lib, so‘ng «✅ Obuna bo‘ldim» tugmasini bosing.",
                reply_markup=build_channels_keyboard(bot),
                parse_mode="Markdown"
            )
            return

    # Hamma obuna to'g'ri bo'lsa
    await message.answer("✅ Xush kelibsiz! Botdan foydalanishingiz mumkin.")


## Callback tugma (Obuna tekshirish) handler 
@register.callback_query(F.data == "check_subs")
async def check_subs_callback(query: types.CallbackQuery, bot: Bot):
    user_id = query.from_user.id
    channels = get_channels()
    
    unsubscribed_channels = await check_subscription(bot, user_id, channels)

    try:
        if not unsubscribed_channels:
            # ✅ Hamma Telegram kanalga obuna bo‘lgan holati
            await query.message.edit_text(
                "✅ Siz barcha shartlarni bajardingiz! Endi botdan foydalanishingiz mumkin.",
                reply_markup=None 
            )
        else:
            # ❌ Telegram kanallaridan biriga obuna bo‘lmagan
            text = "❌ Siz quyidagi Telegram kanallarga obuna bo‘lmadingiz:\n\n"
            builder = InlineKeyboardBuilder()
            
            for idx, (_, ch_link) in enumerate(unsubscribed_channels, start=1):
                text += f"➡️ Kanal {idx}\n"
                
                # Linkni tekshirish va to'g'rilash (build_channels_keyboard ichidagiga o'xshash)
                final_link = ch_link
                if not is_valid_url(ch_link) and len(ch_link) > 5 and ch_link.startswith('-100'):
                    invite_hash = ch_link.replace('-100', '')
                    final_link = f"https://t.me/c/{invite_hash}"
                
                builder.button(text=f"📢 Kanal {idx} ga obuna bo‘lish", url=final_link)
            
            # Ijtimoiy tarmoqlarni ham eslatamiz
            social_channels = get_social_channels()
            if social_channels:
                 text += "\n\nIltimos, yuqoridagi **ijtimoiy tarmoqlarga** ham obuna bo‘lishni unutmang!"
                 for social_id, platform, link in social_channels:
                    if is_valid_url(link):
                        emoji = "📸" if platform == "instagram" else "▶️"
                        builder.button(text=f"{emoji} {platform.capitalize()} ga o‘tish (Majburiy)", url=link)


            builder.button(text="✅ Obuna bo‘ldim", callback_data="check_subs")
            builder.adjust(1)

            await query.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            pass 
        else:
            raise
    
    await query.answer()


## Botni bloklash/qayta yoqishni kuzatish handleri
@register.my_chat_member()
async def track_block(update: ChatMemberUpdated):
    new_status = update.new_chat_member.status
    user = update.from_user

    if new_status == "kicked":  
        block_user(user.id)

    elif new_status == "member":  
        unblock_user(user.id)