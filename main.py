import os
import json
import logging
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update, InputMediaPhoto, InputMediaVideo
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

BANNED_FILE = Path("banned.json")

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def load_banned_users() -> dict:
    if BANNED_FILE.exists():
        try:
            with open(BANNED_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load banned users: {e}")
    return {}


def save_banned_users(banned_users: dict) -> None:
    try:
        with open(BANNED_FILE, "w", encoding="utf-8") as f:
            json.dump(banned_users, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save banned users: {e}")


banned_users = load_banned_users()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Welcome! Send me your news, suggestion, or media file, and I will forward it to the channel administration."
    )


async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("You are not authorized to use this command.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /ban @username or /ban user_id")
        return

    target = context.args[0].lstrip("@")
    banned_users[target] = True
    save_banned_users(banned_users)
    await update.message.reply_text(f"User {target} has been banned.")


async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("You are not authorized to use this command.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /unban @username or /unban user_id")
        return

    target = context.args[0].lstrip("@")
    if target in banned_users:
        del banned_users[target]
        save_banned_users(banned_users)
        await update.message.reply_text(f"User {target} has been unbanned.")
    else:
        await update.message.reply_text(f"User {target} is not in the ban list.")


def is_user_banned(user) -> bool:
    if user.username and user.username in banned_users:
        return True
    if str(user.id) in banned_users:
        return True
    return False


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.message.from_user
    if is_user_banned(user):
        await update.message.reply_text("You are banned from submitting suggestions.")
        return

    if not ADMIN_ID:
        logger.warning("ADMIN_ID is not configured in .env file.")
        await update.message.reply_text("Bot admin is currently unconfigured.")
        return

    username_str = f"@{user.username}" if user.username else f"User ID: {user.id}"
    user_message = update.message.text_html

    admin_message = (
        f"📩 <b>New Suggestion</b> from {username_str} (ID: <code>{user.id}</code>):\n\n"
        f"{user_message}"
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID, text=admin_message, parse_mode="HTML"
        )
        await update.message.reply_text("Your suggestion has been sent to administration.")
    except Exception as e:
        logger.error(f"Error forwarding message to admin: {e}")
        await update.message.reply_text("An error occurred while sending your message.")


async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.message.from_user
    if is_user_banned(user):
        await update.message.reply_text("You are banned from submitting suggestions.")
        return

    if not ADMIN_ID:
        logger.warning("ADMIN_ID is not configured in .env file.")
        await update.message.reply_text("Bot admin is currently unconfigured.")
        return

    username_str = f"@{user.username}" if user.username else f"User ID: {user.id}"
    caption = update.message.caption_html if update.message.caption else ""
    full_caption = f"📩 <b>Media Suggestion</b> from {username_str} (ID: <code>{user.id}</code>):\n\n{caption}"

    try:
        if update.message.photo:
            best_photo = update.message.photo[-1]
            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=best_photo.file_id,
                caption=full_caption,
                parse_mode="HTML",
            )
        elif update.message.video:
            await context.bot.send_video(
                chat_id=ADMIN_ID,
                video=update.message.video.file_id,
                caption=full_caption,
                parse_mode="HTML",
            )
        elif update.message.document:
            await context.bot.send_document(
                chat_id=ADMIN_ID,
                document=update.message.document.file_id,
                caption=full_caption,
                parse_mode="HTML",
            )
        else:
            await update.message.reply_text(
                "This media type is not supported. Send a photo, video, or document."
            )
            return

        await update.message.reply_text("Your media suggestion has been sent to administration.")
    except Exception as e:
        logger.error(f"Error forwarding media to admin: {e}")
        await update.message.reply_text("An error occurred while sending your media.")


async def main() -> None:
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN is missing from .env file.")
        return

    application = ApplicationBuilder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("ban", ban))
    application.add_handler(CommandHandler("unban", unban))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    application.add_handler(
        MessageHandler(filters.PHOTO | filters.VIDEO | filters.ATTACHMENT, handle_media)
    )

    print("Telegram Suggestion Bot starting...")
    await application.initialize()
    await application.start()
    await application.updater.start_polling()

    try:
        await asyncio.Event().wait()
    except (asyncio.CancelledError, KeyboardInterrupt):
        print("\nStopping bot...")
    finally:
        if application.updater.running:
            await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped manually.")
