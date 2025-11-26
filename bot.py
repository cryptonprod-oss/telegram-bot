import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram import ReplyKeyboardMarkup, KeyboardButton
from PIL import Image, ImageDraw, ImageFont

# 🎯 Railway дает токен через переменные окружения
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8247302431:AAGF4akjR5d603jnjRZqRpw_RdSRVAKr8Mc')

logging.basicConfig(level=logging.INFO)


class ProfessionalFiller:
    def __init__(self):
        self.template_path = "template.jpg"

    def create_document(self, line1, line2, line3):
        try:
            template = Image.open(self.template_path)
            draw = ImageDraw.Draw(template)

            # 🎯 ШРИФТЫ ДЛЯ RAILWAY (уже установлены в Dockerfile)
            font = None
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
            ]

            for font_path in font_paths:
                try:
                    font = ImageFont.truetype(font_path, 14)
                    print(f"✅ Используется шрифт: {font_path}")
                    break
                except:
                    continue

            if font is None:
                font = ImageFont.load_default()
                print("⚠️ Используется стандартный шрифт")

            text_color = (30, 30, 30)

            # Функция для жирного текста
            def draw_bold_text(x, y, text):
                draw.text((x, y), text, fill=text_color, font=font)
                draw.text((x + 0.7, y), text, fill=text_color, font=font)
                draw.text((x, y + 0.7), text, fill=text_color, font=font)

            draw_bold_text(288, 225, line1)
            draw_bold_text(288, 305, line2)
            draw_bold_text(288, 520, line3)

            return template

        except Exception as e:
            print(f"❌ Ошибка создания документа: {e}")
            return None


template_filler = ProfessionalFiller()


def get_main_keyboard():
    keyboard = [
        [KeyboardButton("📝 Заполнить заявление")],
        [KeyboardButton("ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 Бот для заполнения заявлений\n\nНажми кнопку ниже чтобы начать:",
        reply_markup=get_main_keyboard()
    )


async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "📝 Заполнить заявление":
        await update.message.reply_text(
            "⚡ Отправь ТРИ строки через | :\n\n🔹 Пример:\nИванов Иван Иванович 15.03.1990 | 17.11.2025 14:30 Иванов Иван Иванович | Иванов Иван Иванович 15.03.1990",
            reply_markup=get_main_keyboard()
        )
    elif text == "ℹ️ Помощь":
        await update.message.reply_text("📝 Нажми 'Заполнить заявление' и отправь 3 строки через |",
                                        reply_markup=get_main_keyboard())


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = update.message.text.strip()
        if text in ["📝 Заполнить заявление", "ℹ️ Помощь"]: return

        if '|' in text:
            parts = [part.strip() for part in text.split('|')]
        else:
            parts = [part.strip() for part in text.split('\n') if part.strip()]

        if len(parts) == 3:
            line1, line2, line3 = parts
            await update.message.reply_text("🔄 Создаю документ...")

            print(f"📨 Получен текст: {line1} | {line2} | {line3}")

            result_image = template_filler.create_document(line1, line2, line3)

            if result_image:
                output_path = f"result_{update.message.chat_id}.jpg"
                result_image.save(output_path, quality=95)

                with open(output_path, 'rb') as photo:
                    await update.message.reply_photo(
                        photo,
                        caption=f"✅ Готово!\n1. {line1}\n2. {line2}\n3. {line3}",
                        reply_markup=get_main_keyboard()
                    )

                try:
                    os.remove(output_path)
                except:
                    pass
            else:
                await update.message.reply_text("❌ Ошибка создания документа", reply_markup=get_main_keyboard())
        else:
            await update.message.reply_text("❌ Нужно 3 строки через |", reply_markup=get_main_keyboard())

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        await update.message.reply_text(f"❌ Ошибка: {e}", reply_markup=get_main_keyboard())


def main():
    print("🤖 Бот запускается на Railway...")

    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(MessageHandler(filters.Text(["📝 Заполнить заявление", "ℹ️ Помощь"]), handle_button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    application.run_polling()


if __name__ == "__main__":
    main()