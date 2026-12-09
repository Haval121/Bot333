import asyncio
import json
import os
import re
from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.errors import FloodWait
from pyrogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
)

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
BOT_TOKEN = "9245634242:AAG2pzCNGjeiZb7mSxuZq3CS1s5ZTpWWaek"

SOURCE_LINK = "https://t.me/kgdfkkk/4"
INTERVAL_SECONDS = 5 * 60
GROUPS_FILE = "groups.json"
LAST_MESSAGES_FILE = "last_messages.json"


def parse_source_link(link: str) -> tuple[int | str, int]:
    private_match = re.search(r"t\.me/c/(\d+)/(\d+)", link.strip())
    if private_match:
        raw_id, msg_id = private_match.group(1), int(private_match.group(2))
        return int(f"-100{raw_id}"), msg_id

    public_match = re.search(r"t\.me/([^/]+)/(\d+)", link.strip())
    if public_match:
        channel_username, msg_id = public_match.group(1), int(public_match.group(2))
        return channel_username, msg_id

    raise ValueError("لینکەکە دروست نییە")


SOURCE_CHAT_ID, SOURCE_MESSAGE_ID = parse_source_link(SOURCE_LINK)

INLINE_SHARE_TEXT = """꧁𓊈𒆜🤍𒆜𓊉꧂

𓆩🍑𓆪 بۆ 𝟓 کەس یان 𝟓 گروپ بنێرە 👥

25 ڤیدۆی𓆩🎬𓆪کوردی نوێ،10 لینکت 𓆩📎𓆪 لە چات بۆ دێت 𓂃 ࣪˖ ִֶָ💌 ࣪˖ ִֶָ𓂃

┈┈┈┈┈┈┈┈┈┈

                  𓆩🍑𓆪 بــەس کــوردی 🍑

🔗 https://t.me/+RR1IUYyJ7kMwMWZi

┈┈┈┈┈┈┈┈┈┈

𓆩🎬𓆪 گروپی بەس ڤیدۆ 🍑 کوردی 2👇🏻 ↳ 🦠

┈┈┈┈┈┈┈┈┈┈

⚜️ مــەحــرەم بــاز ⚜️

🔗 https://t.me/+2hDFmI2iz0VhMjky

꧁𓊈𒆜🍑🤍𒆜𓊉꧂"""

REPLY_MARKUP = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(
                "نارن 🔐🔞  0/5",
                switch_inline_query="",
            )
        ]
    ]
)

app = Client(
    "auto_sender_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
)


def load_groups() -> set[int]:
    if os.path.exists(GROUPS_FILE):
        try:
            with open(GROUPS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(int(x) for x in data)
        except Exception:
            return set()
    return set()


def save_groups(groups: set[int]) -> None:
    with open(GROUPS_FILE, "w", encoding="utf-8") as f:
        json.dump(list(groups), f)


def load_last_messages() -> dict[int, int]:
    if os.path.exists(LAST_MESSAGES_FILE):
        try:
            with open(LAST_MESSAGES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {int(k): int(v) for k, v in data.items()}
        except Exception:
            return {}
    return {}


def save_last_messages(messages: dict[int, int]) -> None:
    with open(LAST_MESSAGES_FILE, "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in messages.items()}, f)


known_groups: set[int] = load_groups()
last_sent_messages: dict[int, int] = load_last_messages()


def add_group(chat_id: int, chat_type: ChatType | None) -> None:
    if chat_type in (ChatType.GROUP, ChatType.SUPERGROUP):
        if chat_id not in known_groups:
            known_groups.add(chat_id)
            save_groups(known_groups)
            print(f"گروپی نوێ زیاد کرا: {chat_id}")


@app.on_message(filters.regex(r"^/start(?:@\w+)?(?:\s.*)?$"))
async def start_command(client, message):
    await client.send_message(
        message.chat.id,
        "تکایە زیادم کە بۆ گروپکەت 🥹\n@Nergz6_bot",
        reply_to_message_id=message.id,
    )


@app.on_message(filters.group)
async def track_group_message(_, message):
    add_group(message.chat.id, message.chat.type)


@app.on_chat_member_updated()
async def track_group_member(_, update):
    if update.chat:
        add_group(update.chat.id, update.chat.type)


@app.on_inline_query()
async def inline_share_handler(_, inline_query):
    await inline_query.answer(
        results=[
            InlineQueryResultArticle(
                title="نارن 🔐🔞  0/5",
                description="نارن 🔐🔞  0/5",
                input_message_content=InputTextMessageContent(INLINE_SHARE_TEXT),
            )
        ],
        cache_time=1,
        )
                
