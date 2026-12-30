import asyncio
import os
import re
import yt_dlp
from aiogram import Bot, Dispatcher, F
from aiogram.types import FSInputFile, Message

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8720233995:AAHjTDJXJHWbOhme4-lJdLiNdmmQXXWQS3g")
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

WEB_URL_RE = re.compile(r"https?://[^\s]+")

dp = Dispatcher()


def download_web_video(url: str, out_dir: str) -> tuple[str | None, str]:
    ydl_opts = {
        "outtmpl": os.path.join(out_dir, "%(title).80s-%(id)s.%(ext)s"),
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "concurrent_fragment_downloads": 8,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
            ),
            "Referer": url,
        },
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = (info.get("title") or "").strip() if isinstance(info, dict) else ""
        filepath = ydl.prepare_filename(info) if isinstance(info, dict) else None

        if filepath and not os.path.exists(filepath):
            base, _ = os.path.splitext(filepath)
            for ext in (".mp4", ".mkv", ".webm", ".mov"):
                if os.path.exists(base + ext):
                    filepath = base + ext
                    break

        if filepath and os.path.exists(filepath):
            return filepath, title
        return None, title


@dp.message(F.text)
async def handle_text(message: Message):
    text = (message.text or "").strip()
    match = WEB_URL_RE.search(text)
    if not match:
        return

    url = match.group(0).rstrip(".,!?)")
    status_msg = await message.reply("🌐 خەریکم ڤیدیۆکە دادەبەزێنم...")

    file_path = None
    try:
        file_path, title = await asyncio.to_thread(download_web_video, url, DOWNLOAD_DIR)
        if not file_path or not os.path.exists(file_path):
            await status_msg.edit_text("❌ نەتوانرا ڤیدیۆ لەم لینکەوە دابەزێنرێت.")
            return

        await status_msg.edit_text("📤 خەریکم ڤیدیۆکە دەنێرم...")
        video_file = FSInputFile(file_path)
        await message.reply_video(
            video=video_file,
            caption=(title or url)[:1024],
            supports_streaming=True,
        )
        await status_msg.edit_text("✅ بە سەرکەوتوویی نێردرا.")
    except Exception as exc:
        await status_msg.edit_text(f"⚠️ هەڵەیەک ڕوویدا: `{exc}`")
    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)


async def main():
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    
