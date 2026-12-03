from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "BUSHIDO آماده توسعه از پایه است."
    )


def main() -> None:
    token = input("توکن ربات تلگرام را وارد کنید: ").strip()
    if not token:
        print("توکن وارد نشده است.")
        return

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    print("BUSHIDO bot is running.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
