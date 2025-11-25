# utils.py faylida
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

async def check_subscription(bot, user_id, channels=None):
    # ... (Yuqori qism o'zgarmasdan qoladi)
    unsubscribed = []
    
    for ch_id, ch_link in channels:
        try:
            member = await bot.get_chat_member(ch_id, user_id)
            if member.status not in ["member", "administrator", "creator"]:
                unsubscribed.append((ch_id, ch_link))
        
        except TelegramForbiddenError:
            # 1. Bot bu kanalga admin emas
            # 2. Bot bu kanaldan chetlashtirilgan (kicked)
            print(f"❌ TEKSHIRUV XATOSI: Bot kanalga admin emas yoki bloklangan. Kanal ID: {ch_id}")
            unsubscribed.append((ch_id, ch_link))
        
        except TelegramBadRequest:
            # Kanal IDsi noto'g'ri formatda yoki mavjud emas (ch_id: '@kanalnoma' kabi)
            print(f"❌ TEKSHIRUV XATOSI: Noto'g'ri Kanal ID formati yoki mavjud emas. ID: {ch_id}")
            unsubscribed.append((ch_id, ch_link))
            
        except Exception as e:
            # Boshqa kutilmagan xatolar
            print(f"❌ TEKSHIRUVDA KUTILMAGAN XATO: {e}. Kanal ID: {ch_id}")
            unsubscribed.append((ch_id, ch_link))

    return unsubscribed