import asyncio
import sqlite3
from datetime import datetime
from getpass import getpass

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes,
    MessageHandler, filters,
)

DB_PATH = "bushido.db"
MENU = InlineKeyboardMarkup([
    [InlineKeyboardButton("🏯 داشبورد", callback_data="dashboard"),
     InlineKeyboardButton("🥋 ثبت تمرین", callback_data="add_workout")],
    [InlineKeyboardButton("🧭 ثبت عادت", callback_data="add_habit")],
    [InlineKeyboardButton("🎯 ثبت هدف", callback_data="add_goal")],
    [InlineKeyboardButton("📈 پیشرفت", callback_data="progress"),
     InlineKeyboardButton("❔ راهنما", callback_data="help")],
])

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""")
    return con

def save_entry(user_id, kind, detail):
    with db() as con:
        con.execute(
            "INSERT INTO entries(user_id,kind,detail,created_at) VALUES(?,?,?,?)",
            (user_id, kind, detail, datetime.now().isoformat(timespec="minutes"))
        )

def counts(user_id):
    with db() as con:
        rows = con.execute(
            "SELECT kind, COUNT(*) FROM entries WHERE user_id=? GROUP BY kind",
            (user_id,)
        ).fetchall()
    return dict(rows)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("awaiting", None)
    await update.message.reply_text(
        "⚔️ BUSHIDO // ILNEO\n\nبه پنل شخصی بوشیدو خوش آمدی.\n«انضباط، مسیر را روشن می‌کند.»\n\nیک بخش را انتخاب کن:",
        reply_markup=MENU
    )

async def show_dashboard(query):
    await query.edit_message_text(
        "🏯 داشبورد بوشیدو\n\nاز منو برای ثبت تمرین، عادت یا هدف استفاده کن.",
        reply_markup=MENU
    )

async def progress_text(user_id):
    c = counts(user_id)
    return (
        "📈 گزارش ثبت‌شده\n\n"
        f"🥋 تمرین‌ها: {c.get('workout', 0)}\n"
        f"🧭 عادت‌ها: {c.get('habit', 0)}\n"
        f"🎯 هدف‌ها: {c.get('goal', 0)}\n\n"
        "این اعداد تعداد موارد ثبت‌شده‌اند، نه ارزیابی کیفیت یا میزان انجام."
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    key = q.data
    prompts = {
        "add_workout": ("workout", "🥋 تمرین را بنویس. مثال: پرس سینه ۳ ست × ۱۰ تکرار"),
        "add_habit": ("habit", "🧭 عادت یا کار انجام‌شده را بنویس. مثال: ۲۰ دقیقه مطالعه"),
        "add_goal": ("goal", "🎯 هدف خود را کوتاه بنویس."),
    }
    if key in prompts:
        kind, prompt = prompts[key]
        context.user_data["awaiting"] = kind
        await q.edit_message_text(prompt + "\n\nبرای لغو /cancel را بفرست.")
    elif key == "dashboard":
        await show_dashboard(q)
    elif key == "progress":
        await q.edit_message_text(await progress_text(q.from_user.id), reply_markup=MENU)
    elif key == "help":
        await q.edit_message_text(
            "❔ راهنما\n\nاز دکمه‌ها برای ثبت اطلاعات استفاده کن. "
            "اطلاعات در فایل محلی bushido.db روی همان دستگاه ذخیره می‌شود.\n"
            "برای بازگشت به داشبورد /start را بفرست.",
            reply_markup=MENU
        )

async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kind = context.user_data.get("awaiting")
    if not kind:
        await update.message.reply_text("برای شروع /start را بفرست.")
        return
    detail = (update.message.text or "").strip()
    if not detail:
        await update.message.reply_text("متن خالی است؛ دوباره بنویس یا /cancel را بفرست.")
        return
    save_entry(update.effective_user.id, kind, detail[:500])
    context.user_data.pop("awaiting", None)
    await update.message.reply_text("✅ ثبت شد.", reply_markup=MENU)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("awaiting", None)
    await update.message.reply_text("لغو شد. برای بازگشت /start را بفرست.", reply_markup=MENU)

def main():
    token = getpass("توکن جدید ربات را از BotFather وارد کن (روی صفحه نمایش داده نمی‌شود): ").strip()
    if not token:
        print("توکن وارد نشد.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("dashboard", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text))
    print("Bushido bot is running. Stop with Ctrl+C.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
