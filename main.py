import asyncio
import logging
import re

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
TOKEN = "8845722399:AAGnCZQGIzv6Qf1YQ7cmASpS_Mr3xJtLC_g"

DELETE_DELAY = 1  # ١ چرکە چاوەڕوانی
FOOTER_TEXT = "\n\n꧁༺ نێردراوە لەلایەن ༻꧂\n𓆩 @save_video_kurd_bot 𓆪"

# ڕێسای دۆزینەوەی لینکی تەلەگرام
TG_LINK_REGEX = re.compile(
    r't\.me/(?:c/)?([a-zA-Z0-9_]+|[\d\-]+)/(\d+)',
    re.IGNORECASE
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# دروستکردنی بۆت بە Pyrogram
app = Client(
    "private_link_extractor_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=TOKEN
)


# وەڵامدانەوەی فەرمانی /start لە چاتی تایبەت لەگەڵ دوگمەکان
@app.on_message(filters.command("start") & filters.private)
async def start_command(client: Client, message: Message):
    start_text = (
        "╭━━━〔 🔒 〕━━━╮\n\n"
        "🤍 بـەخـێـر بـێـیـت بـۆ بـۆتـەکـە 🤍\n\n"
        "ئەم بۆتە تایبەتە بە سیڤ کردنی ڤیدیۆی پرایڤت 🔐🎬\n\n"
        "ئێستا لینکەی ڤیدۆکە بنێرە 📎\n\n"
        "╰━━━〔 🍑 〕━━━╯"
    )

    # دروستکردنی دوگمەکان بۆ گرووپەکان
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("𓆩💬𓆪 گروپی چاتی 1", url="https://t.me/+RR1IUYyJ7kMwMWZi")],
        [InlineKeyboardButton("𓆩💎𓆪 گروپی مەحرەم بازکان2", url="https://t.me/+2hDFmI2iz0VhMjky")]
    ])

    try:
        await message.reply_text(start_text, reply_markup=keyboard)
    except Exception as e:
        logging.error(f"Start command error: {e}")


# کارکردن لەناو گرووپ کاتێک کەسەکە ڕیپڵای ڤیدیۆ دەکات و دەڵێت savebot - بێ سنوور
@app.on_message(filters.text & filters.group & filters.reply)
async def handle_group_savebot(client: Client, message: Message):
    try:
        text = (message.text or "").strip().lower()
        if text != "savebot":
            return

        # سڕینەوەی نامەی savebot لەناو گرووپەکە
        try:
            await message.delete()
        except Exception as e:
            logging.error(f"Error deleting savebot message: {e}")

        replied = message.reply_to_message
        if not replied or not replied.video:
            return

        user_id = message.from_user.id if message.from_user else None
        if not user_id:
            return

        file_id = replied.video.file_id
        caption = (replied.caption or "") + FOOTER_TEXT

        await asyncio.sleep(DELETE_DELAY)

        try:
            await client.send_video(
                chat_id=user_id,
                video=file_id,
                caption=caption
            )
            sent_msg = await client.send_message(
                chat_id=message.chat.id,
                text="✅ ڤیدیۆکەم بۆ ناردیت لە چاتی تایبەت."
            )
            await asyncio.sleep(5)
            try:
                await sent_msg.delete()
            except Exception:
                pass
            logging.info(f"Video sent to user {user_id} from group {message.chat.id}!")

        except Exception as e:
            logging.error(f"Error sending video to user {user_id} from group: {e}")
            try:
                warn_msg = await client.send_message(
                    chat_id=message.chat.id,
                    text="/start بۆتکە بکە ئینجا \n@save_video_kurd_bot"
                )
                await asyncio.sleep(5)
                try:
                    await warn_msg.delete()
                except Exception:
                    pass
            except Exception:
                pass

    except Exception as e:
        logging.exception(f"Group handler error: {e}")


# پشکنینی لینک یان file_id لە چاتی تایبەت (Private Chat) - بێ سنوور
@app.on_message(filters.text & filters.private & ~filters.command("start"))
async def handle_private_video_link(client: Client, message: Message):
    try:
        text = message.text or ""
        user_id = message.chat.id

        # 1. ئەگەر کەسەکە لینک بنێرێت
        match = TG_LINK_REGEX.search(text)
        if match:
            chat_identifier = match.group(1)
            msg_id = int(match.group(2))

            if chat_identifier.isdigit():
                chat_identifier = int(f"-100{chat_identifier}")

            await asyncio.sleep(DELETE_DELAY)

            try:
                target_msg = await client.get_messages(chat_identifier, msg_id)
                if target_msg and target_msg.video:
                    file_id = target_msg.video.file_id
                    caption = (target_msg.caption or "") + FOOTER_TEXT

                    await client.send_video(
                        chat_id=user_id,
                        video=file_id,
                        caption=caption
                    )
                    logging.info(f"Video successfully extracted and sent to user {user_id} via link!")
            except Exception as e:
                logging.error(f"Error fetching message from link: {e}")
                try:
                    await message.reply_text("❌ نەتوانرا ڤیدیۆکە بهێنرێت. دڵنیابەوە لەوەی بۆتەکە ئەدیمنە یان لینکەکە ڕاستە.")
                except:
                    pass
            return

        # 2. ئەگەر کەسەکە ڕاستەوخۆ file_id بنێرێت
        # (لێرەدا دەتوانین پشکنین بۆ درێژی یان شێوازی file_id بکەین یان ڕاستەوخۆ هەوڵی ناردنی بدەین)
        if len(text.strip()) > 15 and not " " in text.strip():
            await asyncio.sleep(DELETE_DELAY)
            try:
                await client.send_video(
                    chat_id=user_id,
                    video=text.strip(),
                    caption="🎬 ئەمەش ئەو ڤیدیۆیەی بە `file_id` داوای کردبوو:" + FOOTER_TEXT
                )
                logging.info(f"Video successfully sent to user {user_id} via direct file_id!")
                return
            except Exception as e:
                logging.error(f"Error sending video via file_id: {e}")

    except Exception as e:
        logging.exception(f"Handler error: {e}")


if __name__ == "__main__":
    print("Private Link Extractor Bot is running...")
    app.run()
            
