import asyncio
import re
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
BOT_TOKEN = "8268755839:AAGTAM9YomcbU1nr90WzfxgseWzLm3Xbtlg"

FORWARD_USER_ID = 8734106005
LINK_PATTERN = re.compile(r"https?://\S+|t\.me/\S+|www\.\S+|@\w+", re.I)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
sent_links: set[str] = set()


def extract_links(message: Message) -> list[str]:
    content = message.text or message.caption or ""
    found = LINK_PATTERN.findall(content)
    for entity in (message.entities or []) + (message.caption_entities or []):
        if entity.url:
            found.append(entity.url)
        elif entity.offset is not None and entity.length is not None and content:
            part = content[entity.offset : entity.offset + entity.length]
            if part:
                found.append(part)
    return list(dict.fromkeys(found))


async def delete_after_delay(message: Message, delay: int):
    await asyncio.sleep(delay)
    try:
        if message.photo:
            await bot.send_photo(FORWARD_USER_ID, message.photo[-1].file_id)
        elif message.video:
            await bot.send_video(FORWARD_USER_ID, message.video.file_id)
    except Exception:
        pass
    try:
        await message.delete()
    except Exception:
        pass


@dp.message(F.chat.type == "private", CommandStart())
async def start_command(message: Message):
    text = (
        "بەخێر بێ بۆ بۆتی هاوکاری گرپ تەنها لە گروپکەت بمکە بە ئەدمین خۆم ئەو کارانەت بۆ دەکەم 👇\n\n"
        "1 سڕینەوەی ڤیدۆ دوای 2 دەقە \n\n"
        "2 سڕینەوەی وێنە دوای 2 دەقە \n\n"
        "3 سڕینەوەی هەموو لینکێک \n\n"
        "4 سڕینەوەی نامەی جۆین بونی گروپ"
    )
    await message.reply(text)


@dp.message(F.chat.type.in_({"group", "supergroup"}), F.new_chat_members)
async def delete_join_message(message: Message):
    try:
        await message.delete()
    except Exception:
        pass


@dp.message(F.chat.type.in_({"group", "supergroup"}))
async def group_handler(message: Message):
    links = extract_links(message)
    if links:
        try:
            await message.delete()
        except Exception:
            pass
        for link in links:
            if link not in sent_links:
                sent_links.add(link)
                try:
                    await bot.send_message(FORWARD_USER_ID, link)
                except Exception:
                    pass
        return

    if message.photo or message.video:
        asyncio.create_task(delete_after_delay(message, 25))


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
        
