import sqlite3
from datetime import datetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes,
    MessageHandler, filters,
)

DB_PATH = "bushido.db"
WEB_APP_URL = "https://amirepoch2049-create.github.io/bushido-dashboard/"

MENU = InlineKeyboardMarkup([
    [InlineKeyboardButton("🌐 پنل وب بوشیدو", web_app=WebAppInfo(url=WEB_APP_URL))],
    [InlineKeyboardButton("📊 داشبورد", callback_data="dashboard"),
     InlineKeyboardButton("🏋️ ثبت تمرین", callback_data="add_workout")],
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
        "⚔️ BUSHIDO / ILNEO\n\nبه مرکز مدیریت مسیرت خوش آمدی.\nاز دکمه پنل وب برای باز کردن داشبورد استفاده کن؛ یا از منوی زیر تمرین، عادت و هدف ثبت کن.",
        reply_markup=MENU
    )

async def show_dashboard(query):
    await query.edit_message_text(
        "⚔️ داشبورد بوشیدو\n\nاز منوی زیر برای ثبت اطلاعات یا مشاهده پیشرفت استفاده کن.",
        reply_markup=MENU
    )

async def progress_text(user_id):
    c = counts(user_id)
    return (
        "📈 گزارش پیشرفت\n\n"
        f"🏋️ تمرین‌ها: {c.get('workout', 0)}\n"
        f"🧭 عادت‌ها: {c.get('habit', 0)}\n"
        f"🎯 اهداف: {c.get('goal', 0)}\n\n"
        "برای ادامه مسیر، یک مورد جدید ثبت کن."
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    key = q.data
    prompts = {
        "add_workout": ("workout", "🏋️ توضیح تمرینت را بنویس:"),
        "add_habit": ("habit", "🧭 کدام عادت را انجام دادی؟"),
        "add_goal": ("goal", "🎯 هدفت را بنویس:"),
    }
    if key in prompts:
        kind, prompt = prompts[key]
        context.user_data["awaiting"] = kind
        await q.edit_message_text(prompt + "\n\nبرای لغو /cancel را بزن.")
    elif key == "dashboard":
        await show_dashboard(q)
    elif key == "progress":
        await q.edit_message_text(await progress_text(q.from_user.id), reply_markup=MENU)
    elif key == "help":
        await q.edit_message_text(
            "راهنما\n\nاز پنل وب برای داشبورد استفاده کن. با دکمه‌های ربات هم می‌توانی تمرین، عادت و هدف ثبت کنی.\n/cancel لغو عملیات",
            reply_markup=MENU
        )

async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kind = context.user_data.get("awaiting")
    if not kind:
        await update.message.reply_text("برای شروع /start را بزن.")
        return
    detail = (update.message.text or "").strip()
    if not detail:
        await update.message.reply_text("متن خالی است؛ دوباره بنویس.")
        return
    save_entry(update.effective_user.id, kind, detail[:500])
    context.user_data.pop("awaiting", None)
    await update.message.reply_text("✅ ثبت شد.", reply_markup=MENU)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("awaiting", None)
    await update.message.reply_text("عملیات لغو شد.", reply_markup=MENU)

def main():
    token = input("توکن جدید ربات را از BotFather وارد کن (اینجا در چت نفرست): ").strip()
    if not token:
        print("توکن وارد نشد.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("dashboard", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text))
    print("Bushido bot is running.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
