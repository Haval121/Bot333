import re
from pyrogram import Client, filters
from pyrogram.enums import MessageEntityType
from pyrogram.types import Message

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
BOT_TOKEN = "9285144246:AAFPmV1oXixVGh-EDIFEOYxKAp4I_jkUKHI"
ALLOWED_TME_PATTERN = re.compile(
    r"^(?:https?://)?(?:www\.)?t\.me/(?:\+[A-Za-z0-9_-]+|[A-Za-z0-9_]+/?)(?:[?#]\S*)?$",
    re.IGNORECASE,
)

ANY_LINK_PATTERN = re.compile(
    r"(?:https?://\S+|www\.\S+|t\.me/\S+|@\w+)",
    re.IGNORECASE,
)

BLOCKED_PHRASES = (
    "here",
    "great videos for 18+",
    "try watching",
)

app = Client(
    "link_filter_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
)


def is_allowed_tme_link(url: str) -> bool:
    cleaned = url.strip().rstrip(".,!?)];'\"")
    return bool(ALLOWED_TME_PATTERN.match(cleaned))


def has_disallowed_link(message: Message) -> bool:
    content = message.text or message.caption or ""
    lower_content = content.lower()

    if any(phrase in lower_content for phrase in BLOCKED_PHRASES):
        return True

    for match in ANY_LINK_PATTERN.finditer(content):
        token = match.group(0).strip().rstrip(".,!?)];'\"")
        if re.match(r"^(?:https?://)?(?:www\.)?t\.me/", token, re.IGNORECASE):
            if not is_allowed_tme_link(token):
                return True
        else:
            return True

    entities = (message.entities or []) + (message.caption_entities or [])
    for entity in entities:
        if entity.type == MessageEntityType.TEXT_LINK and entity.url:
            if not is_allowed_tme_link(entity.url):
                return True
        elif entity.type == MessageEntityType.URL:
            url_text = content[entity.offset : entity.offset + entity.length]
            if not is_allowed_tme_link(url_text):
                return True
        elif entity.type == MessageEntityType.MENTION:
            return True

    if message.reply_markup and getattr(message.reply_markup, "inline_keyboard", None):
        for row in message.reply_markup.inline_keyboard:
            for button in row:
                btn_url = getattr(button, "url", None)
                if btn_url:
                    if not is_allowed_tme_link(btn_url):
                        return True
                elif getattr(button, "callback_data", None):
                    return True

    return False


@app.on_message(filters.private & filters.command("start"))
async def start_command(client: Client, message: Message):
    await message.reply_text(
        "بەخێر بێیت! بمکە بە ئەدمین لە گروپەکەت؛ هەموو لینکێک دەسڕمەوە جگە لە لینکەکانی t.me/+ (پرایڤەت) و t.me/ (پەبلیک)، و ڕێگریش لە جۆینبوونی بۆت دەکەم."
    )


@app.on_message(filters.group & filters.new_chat_members)
async def block_bots(client: Client, message: Message):
    for member in message.new_chat_members:
        if getattr(member, "is_bot", False):
            try:
                await client.ban_chat_member(message.chat.id, member.id)
            except Exception:
                pass


@app.on_message(filters.group)
async def filter_links(client: Client, message: Message):
    if has_disallowed_link(message):
        try:
            await message.delete()
        except Exception:
            pass


if __name__ == "__main__":
    app.run()
    
