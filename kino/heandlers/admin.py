from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from kino.config import admin_id as ADMINS
from base import (
    add_movie, get_channels, add_channel, remove_channel, get_stats,
    update_movie, remove_movie, get_movie, get_all_movies,
    add_social_channel, get_social_channels, remove_social_channel 
)

admin_router = Router()

# ================= KINO QO‘SHISH FSM ================= #
class AddMovie(StatesGroup):
    title = State()
    description = State()
    language = State()
    image = State()
    file = State()

@admin_router.message(Command("addmovie"))
async def cmd_add_movie(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    await message.answer("🎬 Yangi kino qoshish\n\n➡️ Kino nomini yuboring:")
    await state.set_state(AddMovie.title)

@admin_router.message(AddMovie.title)
async def add_movie_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("📝 Kino tavsifini yuboring:")
    await state.set_state(AddMovie.description)

@admin_router.message(AddMovie.description)
async def add_movie_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("🌐 Kino tilini yuboring (masalan: Uzbek, English, Russian):")
    await state.set_state(AddMovie.language)

@admin_router.message(AddMovie.language)
async def add_movie_language(message: Message, state: FSMContext):
    await state.update_data(language=message.text)
    await message.answer("🖼 Kino uchun rasm yuboring:")
    await state.set_state(AddMovie.image)

@admin_router.message(AddMovie.image, F.photo)
async def add_movie_image(message: Message, state: FSMContext):
    await state.update_data(image=message.photo[-1].file_id)
    await message.answer("📂 Endi kino faylini yuboring (video yoki document):")
    await state.set_state(AddMovie.file)

@admin_router.message(AddMovie.file, F.document | F.video)
async def add_movie_file(message: Message, state: FSMContext):
    file_id = message.document.file_id if message.document else message.video.file_id
    await state.update_data(file=file_id)
    data = await state.get_data()
    add_movie(
        title=data["title"],
        description=data["description"],
        language=data["language"],
        image=data["image"],
        file=data["file"]
    )
    await message.answer(f"✅ Kino muvaffaqiyatli qo‘shildi!\n🎬 {data['title']}")
    await state.clear()


# ================= KINO O‘CHIRISH FSM ================= #
class RemoveMovie(StatesGroup):
    waiting_for_id = State()

@admin_router.message(Command("remove_movie"))
async def cmd_remove_movie(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    await message.answer("🗑 Iltimos, o‘chirish uchun kino ID’sini yuboring:")
    await state.set_state(RemoveMovie.waiting_for_id)

@admin_router.message(RemoveMovie.waiting_for_id)
async def receive_movie_id_for_remove(message: Message, state: FSMContext):
    try:
        movie_id = int(message.text)
    except ValueError:
        return await message.answer("❌ Iltimos, faqat raqam yuboring!")
    if remove_movie(movie_id):
        await message.answer(f"✅ Kino ID {movie_id} muvaffaqiyatli o‘chirildi!")
    else:
        await message.answer("❌ Bunday kino topilmadi!")
    await state.clear()


# ================= KINO TAHRIRLASH FSM ================= #
class EditMovie(StatesGroup):
    waiting_for_id = State()
    title = State()
    description = State()
    language = State()
    image = State()
    file = State()

@admin_router.message(Command("edit_movie"))
async def cmd_edit_movie(message:Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    await message.answer("✏️ Iltimos, tahrirlash uchun kino ID’sini yuboring:")
    await state.set_state(EditMovie.waiting_for_id)

@admin_router.message(EditMovie.waiting_for_id)
async def receive_movie_id_for_edit(message: Message, state: FSMContext):
    try:
        movie_id = int(message.text)
    except ValueError:
        return await message.answer("❌ Iltimos, faqat raqam yuboring!")

    movie = get_movie(movie_id)
    if not movie:
        return await message.answer("❌ Bunday kino topilmadi!")

    await state.update_data(movie_id=movie_id)
    await message.answer(
        f"🎬 Nom: {movie[1]}\n📝 Tavsif: {movie[2]}\n🌍 Til: {movie[3]}\n\n"
        "Yangi nomni yuboring (yoki o‘tkazib yuborish uchun `/skip`):"
    )
    await state.set_state(EditMovie.title)

@admin_router.message(EditMovie.title)
async def edit_movie_title(message: Message, state: FSMContext):
    if message.text != "/skip":
        await state.update_data(title=message.text)
    await message.answer("📝 Yangi tavsifni yuboring (yoki `/skip`):")
    await state.set_state(EditMovie.description)

@admin_router.message(EditMovie.description)
async def edit_movie_description(message: Message, state: FSMContext):
    if message.text != "/skip":
        await state.update_data(description=message.text)
    await message.answer("🌐 Yangi tilni yuboring (yoki `/skip`):")
    await state.set_state(EditMovie.language)

@admin_router.message(EditMovie.language)
async def edit_movie_language(message: Message, state: FSMContext):
    if message.text != "/skip":
        await state.update_data(language=message.text)
    await message.answer("🖼 Yangi rasm yuboring (yoki `/skip`):")
    await state.set_state(EditMovie.image)

@admin_router.message(EditMovie.image, F.photo)
async def edit_movie_image(message: Message, state: FSMContext):
    await state.update_data(image=message.photo[-1].file_id)
    await message.answer("📂 Yangi fayl yuboring (yoki `/skip`):")
    await state.set_state(EditMovie.file)

@admin_router.message(EditMovie.image, F.text == "/skip")
async def skip_image(message: Message, state: FSMContext):
    await message.answer("📂 Rasm o‘zgartirilmadi. Endi fayl yuboring (yoki `/skip`):")
    await state.set_state(EditMovie.file)

@admin_router.message(EditMovie.file, F.document | F.video | F.text == "/skip")
async def edit_movie_file(message: Message, state: FSMContext):
    data = await state.get_data()
    
    new_file_id = None
    if message.text != "/skip" and (message.document or message.video):
        new_file_id = message.document.file_id if message.document else message.video.file_id
    
    update_movie(
        movie_id=data["movie_id"],
        title=data.get("title"), 
        description=data.get("description"),
        language=data.get("language"),
        image=data.get("image"),
        file=new_file_id 
    )
    await message.answer("✅ Kino muvaffaqiyatli tahrirlandi!")
    await state.clear()


# ================= TELEGRAM KANAL QO‘SHISH FSM ================= #
class AddChannel(StatesGroup):
    channel_id = State()
    channel_link = State()

@admin_router.message(Command("addchannel"))
async def cmd_add_channel(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    await message.answer(
        "📢 Yangi kanal qo‘shish\n\n"
        "➡️ Birinchi qadam: Kanal ID yuboring (Majburiy, masalan: `-1001234567890`):"
    )
    await state.set_state(AddChannel.channel_id)

@admin_router.message(AddChannel.channel_id)
async def add_channel_id(message: Message, state: FSMContext):
    await state.update_data(channel_id=message.text.strip())
    await message.answer(
        "🔗 Ikkinchi qadam: Kanalga taklif linkini yuboring (Majburiy, masalan: `https://t.me/kanal_nomi` yoki **https://** bilan boshlanuvchi taklif linki):"
    )
    await state.set_state(AddChannel.channel_link)

@admin_router.message(AddChannel.channel_link)
async def add_channel_link(message: Message, state: FSMContext):
    data = await state.get_data()
    channel_id = data["channel_id"]
    channel_link = message.text.strip()
    
    # Kiritilgan linkni tekshirish
    if not (channel_link.startswith('http://') or channel_link.startswith('https://')):
        return await message.answer("❌ Iltimos, to‘liq **http://** yoki **https://** bilan boshlanadigan link yuboring. ID kiritish mumkin emas!")

    add_channel(channel_id, channel_link)
    await message.answer(f"✅ Kanal qo‘shildi!\n📢 ID: `{channel_id}`\n🔗 Link: {channel_link}")
    await state.clear()


# ================= TELEGRAM KANAL O‘CHIRISH ================= #
@admin_router.message(Command("removechannel"))
async def cmd_remove_channel(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    channels = get_channels()
    if not channels:
        return await message.answer("📭 Hozircha hech qanday kanal qo‘shilmagan.")

    builder = InlineKeyboardBuilder()
    text = "🗑 O‘chirish uchun kanalni tanlang:\n\n"
    for idx, (ch_id, ch_link) in enumerate(channels, start=1):
        text += f"{idx}. {ch_link}\n"
        builder.button(text=f"🗑 Kanal {idx}", callback_data=f"remove_ch:{ch_id}")

    builder.adjust(1)
    await message.answer(text, reply_markup=builder.as_markup())

@admin_router.callback_query(F.data.startswith("remove_ch:"))
async def confirm_remove_channel(query: CallbackQuery):
    if query.from_user.id not in ADMINS:
        return await query.answer("⛔ Siz admin emassiz!", show_alert=True)
    ch_id = query.data.split(":", 1)[1]
    remove_channel(ch_id)
    await query.message.edit_text(f"🗑 Kanal muvaffaqiyatli o‘chirildi!\nID: {ch_id}")
    await query.answer("Kanal o‘chirildi ✅")


# ================= IJTIMOIY KANALLAR QO‘SHISH FSM ================= #
class AddSocialChannel(StatesGroup):
    platform = State() 
    link = State()

@admin_router.message(Command("add_social"))
async def cmd_add_social(message: Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📸 Instagram", callback_data="social_platform:instagram")
    builder.button(text="▶️ YouTube", callback_data="social_platform:youtube")
    
    await message.answer("📢 Qaysi ijtimoiy tarmoq kanalini qo‘shmoqchisiz?", reply_markup=builder.as_markup())
    await state.set_state(AddSocialChannel.platform)

@admin_router.callback_query(F.data.startswith("social_platform:"), AddSocialChannel.platform)
async def social_platform_selected(query: CallbackQuery, state: FSMContext):
    platform = query.data.split(":")[1]
    await state.update_data(platform=platform)
    platform_name = platform.capitalize()
    
    await query.message.edit_text(
        f"🔗 **{platform_name}** kanal linkini yuboring (Majburiy: **https://** bilan boshlanishi shart):",
        parse_mode="Markdown"
    )
    await state.set_state(AddSocialChannel.link)

@admin_router.message(AddSocialChannel.link)
async def social_link_received(message: Message, state: FSMContext):
    data = await state.get_data()
    platform = data['platform']
    link = message.text.strip()
    platform_name = platform.capitalize()

    if not (link.startswith('http://') or link.startswith('https://')):
        return await message.answer("❌ Iltimos, to‘liq **http://** yoki **https://** bilan boshlanadigan link yuboring!")

    add_social_channel(platform, link) 
    
    await message.answer(f"✅ **{platform_name}** kanali muvaffaqiyatli qo‘shildi!\n🔗 Link: {link}", parse_mode="Markdown")
    await state.clear()

# ================= IJTIMOIY KANALLARNI O‘CHIRISH ================= #
@admin_router.message(Command("remove_social"))
async def cmd_remove_social(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")
    
    social_channels = get_social_channels()

    if not social_channels:
        return await message.answer("📭 Hozircha hech qanday ijtimoiy kanal qo‘shilmagan.")

    builder = InlineKeyboardBuilder()
    text = "🗑 O‘chirish uchun ijtimoiy kanalni tanlang:\n\n"
    
    for idx, (ch_id, platform, link) in enumerate(social_channels, start=1):
        emoji = "📸" if platform == "instagram" else "▶️"
        text += f"{idx}. {emoji} {platform.capitalize()}: {link}\n"
        builder.button(text=f"🗑 {emoji} Kanal {ch_id}", callback_data=f"remove_social_id:{ch_id}")

    builder.adjust(1)
    await message.answer(text, reply_markup=builder.as_markup())

@admin_router.callback_query(F.data.startswith("remove_social_id:"))
async def confirm_remove_social_channel(query: CallbackQuery):
    if query.from_user.id not in ADMINS:
        return await query.answer("⛔ Siz admin emassiz!", show_alert=True)

    social_id = int(query.data.split(":")[1])
    remove_social_channel(social_id)
    
    await query.message.edit_text(f"🗑 Ijtimoiy kanal muvaffaqiyatli o‘chirildi!\nID: {social_id}")
    await query.answer("Kanal o‘chirildi ✅")


# ================= Boshqa Buyruqlar ================= #
@admin_router.message(Command("channels"))
async def cmd_channels(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    channels = get_channels()
    social_channels = get_social_channels()
    
    text = "📢 **Kanallar ro‘yxati:**\n\n"
    
    if channels:
        text += "--- **Majburiy Obuna (Telegram)** ---\n"
        for i, ch in enumerate(channels, 1):
            text += f"{i}. ID: `{ch[0]}` | 🔗 {ch[1]}\n"
    else:
        text += "Majburiy obuna kanallari yo'q.\n"
        
    if social_channels:
        text += "\n--- **Ijtimoiy Tarmoqlar** ---\n"
        for i, ch in enumerate(social_channels, 1):
            emoji = "📸" if ch[1] == "instagram" else "▶️"
            text += f"{i}. {emoji} {ch[1].capitalize()}: {ch[2]} (ID: **{ch[0]}**)\n"
    else:
        text += "\nIjtimoiy tarmoq kanallari yo'q."

    await message.answer(text, parse_mode="Markdown")

@admin_router.message(Command("stats"))
async def cmd_stats(message: Message):
    if message.from_user.id not in ADMINS:
        return await message.answer("⛔ Siz admin emassiz!")

    stats = get_stats()
    
    await message.answer(
        f"📊 **Statistika:**\n\n"
        f"👤 Foydalanuvchilar: **{stats['total_users']}**\n"
        f"⛔ Bloklangan: **{stats['blocked_users']}**\n"
        f"🎬 Kinolar: **{stats['total_movies']}**\n\n"
        f"📢 Telegram Kanallar: **{stats['total_channels']}**\n"
        f"🌐 Ijtimoiy Kanallar: **{stats['total_social_channels']}**",
        parse_mode="Markdown"
    )

@admin_router.message(Command("movies"))
async def movie(message:Message):
    movies = get_all_movies()
    movies_list = "\n".join([f"🎬 {m[1]} (ID: **{m[0]}**)" for m in movies]) if movies else "❌ Kino topilmadi"
    await message.answer(f"**Barcha Kinolar Ro'yxati:**\n\n{movies_list}", parse_mode="Markdown")