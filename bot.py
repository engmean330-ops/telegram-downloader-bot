import os
import glob
import time
import subprocess
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

BOT_TOKEN = "8888051412:AAGkdOxyl5UvHDSwMU_hiwrRkpnJfTLL0Dk"
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

user_links = {}

def clear_downloads():
    for f in glob.glob(DOWNLOAD_DIR + "/*"):
        try:
            os.remove(f)
        except:
            pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 សួស្តី! ខ្ញុំជា Bot ផ្ទាល់ខ្លួនរបស់ K’Bii\n\n"
        "🎬 ទាញយក TikTok / YouTube\n"
        "🎥 MP4 Video\n"
        "🎵 MP3 Audio\n\n"
        "📌 ផ្ញើ Link មកខ្ញុំបានភ្លាមៗ\n\n"
        "✨ Bot by K’Bii"
    )

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith("http"):
        await update.message.reply_text("❌ សូមផ្ញើ Link ត្រឹមត្រូវ")
        return

    user_links[update.effective_user.id] = url

    keyboard = [
        [InlineKeyboardButton("Best Quality", callback_data="best")],
        [InlineKeyboardButton("1080p", callback_data="1080")],
        [InlineKeyboardButton("720p", callback_data="720")],
        [InlineKeyboardButton("360p", callback_data="360")],
        [InlineKeyboardButton("144p", callback_data="144")],
        [InlineKeyboardButton("MP3 Audio", callback_data="mp3")]
    ]

    await update.message.reply_text(
        "✅ Link ទទួលបានហើយ\n\nសូមជ្រើសគុណភាព Download:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def get_video_format(choice):
    formats = {
        "best": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best[ext=mp4]",
        "1080": "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]",
        "720": "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]",
        "360": "bv*[height<=360][ext=mp4]+ba[ext=m4a]/b[height<=360][ext=mp4]",
        "144": "bv*[height<=144][ext=mp4]+ba[ext=m4a]/b[height<=144][ext=mp4]",
    }
    return formats.get(choice, formats["best"])

async def download_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_links:
        await query.message.reply_text("❌ សូមផ្ញើ Link ម្តងទៀត")
        return

    url = user_links[user_id]
    choice = query.data

    clear_downloads()

    msg = await query.message.reply_text("⚡ កំពុងទាញយក សូមរង់ចាំ...")

    try:
        file_id = str(int(time.time()))

        if choice == "mp3":
            output = os.path.join(DOWNLOAD_DIR, "%(title).80s.%(ext)s")

            command = [
                "yt-dlp",
                "-x",
                "--audio-format", "mp3",
                "--audio-quality", "128K",
                "-o", output,
                url
            ]

        else:
            output = os.path.join(DOWNLOAD_DIR, f"video_{file_id}.%(ext)s")

            command = [
                "yt-dlp",
                "-f", get_video_format(choice),
                "--merge-output-format", "mp4",
                "--recode-video", "mp4",
                "-o", output,
                url
            ]

        subprocess.run(command, check=True)

        files = glob.glob(DOWNLOAD_DIR + "/*")
        if not files:
            await msg.edit_text("❌ Download មិនបាន")
            return

        file_path = max(files, key=os.path.getctime)

        if choice == "mp3":
            title = os.path.splitext(os.path.basename(file_path))[0]

            await msg.edit_text("✅ MP3 រួចរាល់ កំពុងផ្ញើ...")
            with open(file_path, "rb") as audio:
                await query.message.reply_audio(
                    audio=audio,
                    title=title,
                    performer="K'Bii Music",
                    caption=f"🎵 {title}\n\n✨ Bot by K’Bii"
                )
        else:
            await msg.edit_text("✅ MP4 រួចរាល់ កំពុងផ្ញើ...")
            with open(file_path, "rb") as video:
                await query.message.reply_video(
                    video=video,
                    supports_streaming=True,
                    caption="🎬 វីដេអូរបស់អ្នក\n\n✨ Bot by K’Bii"
                )

        try:
            os.remove(file_path)
        except:
            pass

        await msg.edit_text("✅ រួចរាល់!")

    except Exception as e:
        await msg.edit_text(f"❌ Error:\n{e}")

def main():
    print("🚀 Bot is starting...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(download_callback))

    print("✅ Bot is running...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()