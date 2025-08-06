import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# === Customize this with your bot token ===
BOT_TOKEN = "8090154497:AAFSY_Klfc3nJQK8xY4Kogcu-vk9zgW3GaE"

# === Motivational Message ===
MOTIVATION = (
    "🩺 Never stop one day, you will be someone's hope, someone's hero. 💙\n\n"
    "💬 *\"Success is not final; failure is not fatal: It is the courage to continue that counts.\"*\n"
    "Winston Churchill 💪🧠"
)

# === Main categories and subfolders ===
SECTIONS = ["BMS 101", "BMS 102", "LCS 103", "PSY 104", "Electives"]
SUBCATEGORIES = {
    "Lectures": "📖 Lectures - Dive into the core content 💡",
    "Practical": "🧪 Practical - Hands-on labs and guides 🧤🧫",
    "Notes": "📝 Notes - Summarized gems for revision 📒",
    "Quiz": "🧠 Quiz - Test your knowledge! 🧠❓",
    "Final": "🧾 Final - Final exam materials and reviews 🩺📄"
}

FILES_DIR = "files"  # Make sure your PDF folders are inside this

# === /start Handler ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(section, callback_data=f"section|{section}")] for section in SECTIONS]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(MOTIVATION, reply_markup=reply_markup, parse_mode="Markdown")

# === Section Selection Handler ===
async def section_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, section = query.data.split("|")
    keyboard = [
        [InlineKeyboardButton(label, callback_data=f"subcategory|{section}|{key}")]
        for key, label in SUBCATEGORIES.items()
    ]
    keyboard.append([InlineKeyboardButton("⬅️ Back to Main Menu", callback_data="back_to_menu")])
    await query.edit_message_text(f"📁 *{section}* — Choose a subcategory:", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# === Subcategory Handler ===
async def subcategory_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, section, subcategory = query.data.split("|")
    folder_path = os.path.join(FILES_DIR, section, subcategory)

    if not os.path.exists(folder_path):
        await query.edit_message_text("⚠️ No files found in this category.")
        return

    files = [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")]
    if not files:
        await query.edit_message_text("⚠️ No PDF files found in this category.")
        return

    keyboard = [
        [InlineKeyboardButton(f"📄 {file}", callback_data=f"file|{section}|{subcategory}|{file}")]
        for file in files
    ]
    keyboard.append([InlineKeyboardButton("⬅️ Back to Sections", callback_data=f"section|{section}")])
    await query.edit_message_text(f"📂 *{section} > {subcategory}*\nSelect a file:", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# === File Sending Handler ===
async def file_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, section, subcategory, filename = query.data.split("|")
    file_path = os.path.join(FILES_DIR, section, subcategory, filename)

    if os.path.exists(file_path):
        await query.message.reply_document(document=open(file_path, "rb"), filename=filename)
    else:
        await query.message.reply_text("❌ File not found.")

# === Back to Main Menu Handler ===
async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton(section, callback_data=f"section|{section}")] for section in SECTIONS]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(MOTIVATION, reply_markup=reply_markup, parse_mode="Markdown")

# === Main Function ===
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(section_handler, pattern=r"^section\|"))
    app.add_handler(CallbackQueryHandler(subcategory_handler, pattern=r"^subcategory\|"))
    app.add_handler(CallbackQueryHandler(file_handler, pattern=r"^file\|"))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern=r"^back_to_menu$"))

    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
