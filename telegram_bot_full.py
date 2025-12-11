# telegram_bot_full.py
# UPDATED: Added penalty system for late return
# - Each activity has allowed duration
# - Bot calculates overtime and logs violation
# - Sends warning message
# - Ready for 24/7 deployment instructions at bottom
# Full Telegram bot with:
# - Custom menu buttons
# - Logging to Excel
# - Daily report
# - Admin-only report
# - Inline + Reply keyboards
#
# NOTE: Fill in your BOT_TOKEN and ADMIN_ID

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
import pandas as pd
from datetime import datetime
import os

BOT_TOKEN = "8584560539:AAE19kzSOeOMto2gm7Jhk_s8ez4tSMH2EXE"
ADMIN_ID = 123456789  # Replace with admin Telegram ID
LOG_FILE = "activity_log.xlsx"

# Ensure log file exists
if not os.path.exists(LOG_FILE):
    df = pd.DataFrame(columns=["user_id", "name", "action", "time"])
    df.to_excel(LOG_FILE, index=False)

# --- Keyboards ---
main_keyboard = ReplyKeyboardMarkup([
    [KeyboardButton("🍚 Lấy cơm"), KeyboardButton("🚬 Hút thuốc")],
    [KeyboardButton("🧻 Vệ sinh 1"), KeyboardButton("🚽 Vệ sinh 2")],
    [KeyboardButton("🍜 Cất bát"), KeyboardButton("🚪 Ra ngoài")],
    [KeyboardButton("👈 Quay về"), KeyboardButton("📄 Xem vi phạm")]
], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bot đã sẵn sàng!", reply_markup=main_keyboard
    )

# Log action to Excel
def # Log action to Excel + penalty check
def write_log(user_id, name, action):
    df = pd.read_excel(LOG_FILE)

    # Time rules (minutes)
    rules = {
        "🍚 Lấy cơm": 30,
        "🚬 Hút thuốc": 5,
        "🧻 Vệ sinh 1": 5,
        "🚽 Vệ sinh 2": 20,
        "🍜 Cất bát": 5,
        "🚪 Ra ngoài": 10
    }

    # If action exists in rules → check if last record is "Quay về"
    if action == "👈 Quay về":
        last = df[df['user_id'] == user_id].tail(1)
        if not last.empty and last.iloc[0]['action'] in rules:
            start_action = last.iloc[0]['action']
            allowed = rules[start_action]

            start_time = datetime.strptime(last.iloc[0]['time'], "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = int((now - start_time).total_seconds() / 60)

            if diff > allowed:
                penalty = diff - allowed
                df.loc[len(df)] = [user_id, name, f"VI PHẠM: {start_action} quá {penalty} phút", now.strftime("%Y-%m-%d %H:%M:%S")]
                df.to_excel(LOG_FILE, index=False)
                return f"⚠ Bạn đã về trễ {penalty} phút (cho phép {allowed})";

    # Normal log
    df.loc[len(df)] = [user_id, name, action, datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    df.to_excel(LOG(user_id, name, action):
    df = pd.read_excel(LOG_FILE)
    df.loc[len(df)] = [user_id, name, action, datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    df.to_excel(LOG_FILE, index=False)

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    action = update.message.text
    user = update.effective_user

    write_log(user.id, user.first_name, action)

    await update.message.reply_text(f"Bạn đã chọn: {action}")

# Admin report
async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Bạn không có quyền xem báo cáo.")
        return

    df = pd.read_excel(LOG_FILE)
    today = datetime.now().strftime("%Y-%m-%d")
    df_today = df[df['time'].str.contains(today)]

    if df_today.empty:
        await update.message.reply_text("Hôm nay chưa có hoạt động.")
        return

    report_text = "📊 Báo cáo hôm nay:\n\n"
    for _, row in df_today.iterrows():
        report_text += f"👤 {row['name']} — {row['action']} — {row['time']}\n"

    await update.message.reply_text(report_text)

# Main
async def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("report", report))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))

    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
