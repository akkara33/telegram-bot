import os
import requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ.get("TOKEN")
API_KEY = os.environ.get("API_KEY")

# /start komutu handler'ı
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Merhaba. Ben senin ilk Telegram botunum.\n"
        "/help yazarak komutları görebilirsin.\n"
        "/menu yazarak seçenekleri görebilirsin."
    )

# /help komutu handler'ı
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Komutlar:\n"
        "/start - Botu başlatır\n"
        "/help - Yardım gösterir\n"
        "/hava <şehir> - Hava durumu gösterir\n"
        "/menu - Seçenek menüsünü açar"
    )

# /menu komutu handler'ı - butonlu menü
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["Hava Durumu", "Motivasyon"],
        ["Pomodoro", "Yardım"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(
        "Bir seçenek seçin:",
        reply_markup=reply_markup
    )

# /hava komutu handler'ı - gerçek API ile
async def hava(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Kullanım: /hava Ankara")
        return

    sehir = " ".join(context.args)
    url = f"https://api.openweathermap.org/data/2.5/weather?q={sehir}&appid={API_KEY}&units=metric&lang=tr"

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        if response.status_code != 200:
            await update.message.reply_text("Şehir bulunamadı veya veri alınamadı.")
            return

        sicaklik = data["main"]["temp"]
        durum = data["weather"][0]["description"]

        await update.message.reply_text(
            f"{sehir} için hava durumu:\n"
            f"Sıcaklık: {sicaklik}°C\n"
            f"Durum: {durum}"
        )
    except Exception:
        await update.message.reply_text("Bir hata oluştu. Lütfen tekrar deneyin.")

# Buton ve metin mesajı handler'ı
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "Hava Durumu":
        await update.message.reply_text("Hava durumu için: /hava <şehir adı>\nÖrnek: /hava Ankara")
    elif text == "Motivasyon":
        await update.message.reply_text("Bugün harika bir gün! Başarılar 💪")
    elif text == "Pomodoro":
        await update.message.reply_text("Pomodoro: 25 dakika çalış, 5 dakika mola ver. Hadi başla! ⏱")
    elif text == "Yardım":
        await update.message.reply_text(
            "Komutlar:\n"
            "/start - Botu başlatır\n"
            "/help - Yardım gösterir\n"
            "/hava <şehir> - Hava durumu gösterir\n"
            "/menu - Seçenek menüsünü açar"
        )
    else:
        await update.message.reply_text(f"Yazdığın mesaj: {text}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("hava", hava))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    print("Bot çalışıyor...")
    app.run_polling()

if __name__ == "__main__":
    main()
