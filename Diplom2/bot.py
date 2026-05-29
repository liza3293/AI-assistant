import asyncio
import logging
import os
import tempfile
import json
from pathlib import Path

from telegram import Update, Document, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ContextTypes, CallbackQueryHandler
)

from pdf_reader import extract_relevant_sections
from extractor import extractor, specs_to_input_spec, ExtractedSpecs
from generator import generate_all_sections

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8706659324:AAFGH2fFyFOQlp-nQmt-GzVoy8KlVUV6CwU"

# Зберігаємо дані для кожного користувача (поки не надійде новий PDF)
user_data_store = {}

async def process_pdf(pdf_path: str):
    protocol_text = extract_relevant_sections(pdf_path)
    if not protocol_text.strip():
        return None, "Не вдалося витягти текст із PDF."

    result = await extractor.run(
        f"Extract all CRF forms from this clinical protocol:\n\n{protocol_text[:12000]}"
    )
    extracted: ExtractedSpecs = result.output
    specs = specs_to_input_spec(extracted)
    all_sections = await generate_all_sections(specs)

    fd, json_path = tempfile.mkstemp(suffix=".json", prefix="crf_")
    os.close(fd)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_sections, f, indent=2, ensure_ascii=False)
    return all_sections, json_path

async def generate_html_from_json(all_sections: dict, template_path: str = "form_template.html") -> str:
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()
    json_str = json.dumps(all_sections, ensure_ascii=False)
    html_content = html_template.replace("__FORMS_DATA_PLACEHOLDER__", json_str)
    fd, html_path = tempfile.mkstemp(suffix=".html", prefix="crf_view_")
    os.close(fd)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return html_path

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привіт! Я AI-генератор CRF-форм для eClinical.\n\n"
        "Надішліть мені PDF-файл з протоколом клінічного дослідження, "
        "і я створю специфікацію форм.\n\n"
        "Використовуйте /help для довідки."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📄 **Інструкція:**\n"
        "1. Надішліть PDF-файл (протокол дослідження).\n"
        "2. Зачекайте 10–30 секунд.\n"
        "3. Натисніть кнопку з бажаним форматом (JSON або HTML).\n"
        "4. Файл буде надіслано.\n\n"
        "Підтримуються форми: демографія, критерії, лабораторія, вітальні показники, ECG, небажані явища тощо.",
        parse_mode="Markdown"
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    if document.mime_type != "application/pdf":
        await update.message.reply_text("❌ Будь ласка, надішліть саме PDF-файл.")
        return

    status_msg = await update.message.reply_text("🔄 Отримав PDF. Починаю аналіз... (це може зайняти до хвилини)")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        pdf_path = tmp.name

    try:
        file = await document.get_file()
        await file.download_to_drive(pdf_path)
        logger.info(f"PDF збережено: {pdf_path}")

        all_sections, json_path = await process_pdf(pdf_path)
        if all_sections is None:
            await status_msg.edit_text(json_path)
            return

        user_id = update.effective_user.id

        # Якщо для цього користувача вже були дані – видаляємо старі тимчасові файли
        if user_id in user_data_store:
            old_json = user_data_store[user_id].get("json_path")
            if old_json and os.path.exists(old_json):
                os.unlink(old_json)
            # старий HTML не зберігаємо, він генерується кожного разу

        user_data_store[user_id] = {
            "all_sections": all_sections,
            "json_path": json_path
        }

        keyboard = [
            [InlineKeyboardButton("📄 JSON файл", callback_data="format_json")],
            [InlineKeyboardButton("🌐 HTML сторінка", callback_data="format_html")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await status_msg.edit_text(
            "✅ Готово! Оберіть формат:",
            reply_markup=reply_markup
        )
    except Exception as e:
        logger.exception("Помилка в handle_document")
        await status_msg.edit_text(f"❌ Помилка: {str(e)}")
    finally:
        if os.path.exists(pdf_path):
            os.unlink(pdf_path)

async def format_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    data = user_data_store.get(user_id)
    if not data:
        await query.message.reply_text("❌ Дані не знайдено. Спробуйте надіслати PDF ще раз.")
        return

    format_choice = query.data
    all_sections = data["all_sections"]
    json_path = data["json_path"]

    try:
        if format_choice == "format_json":
            with open(json_path, "rb") as f:
                await query.message.reply_document(
                    document=f,
                    filename="generated_forms.json",
                    caption="📄 JSON-специфікація згенерованих форм."
                )
        else:
            html_path = await generate_html_from_json(all_sections)
            with open(html_path, "rb") as f:
                await query.message.reply_document(
                    document=f,
                    filename="crf_forms.html",
                    caption="🌐 Відкрийте цей HTML-файл у браузері, щоб переглянути форми."
                )
            os.unlink(html_path)
    except Exception as e:
        await query.message.reply_text(f"❌ Помилка при надсиланні: {str(e)}")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception:", exc_info=context.error)
    if update and update.effective_message:
        await update.effective_message.reply_text("Сталася внутрішня помилка. Спробуйте пізніше.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(CallbackQueryHandler(format_callback, pattern="^(format_json|format_html)$"))
    app.add_error_handler(error_handler)

    print("🤘 Бот запущено. Очікую повідомлення...")
    app.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    main()