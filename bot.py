import io
import os
import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is missing!")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
        "Chrome/120.0.0.0 Mobile Safari/537.36"
    )
}

def scrape_chapter_text(url: str) -> tuple[str, str]:
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else "chapter"
    safe_title = "".join(c if c.isalnum() or c in " -_" else "_" for c in title)[:60].strip() or "chapter"

    paragraphs = [
        p.get_text(" ", strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ]
    if not paragraphs:
        raise ValueError(
            "No <p> text found. This page may load chapters dynamically via JS/API."
        )

    content = f"{title}\n{'=' * len(title)}\n\n" + "\n\n".join(paragraphs)
    return safe_title, content

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bot online hai!\nChapter download karne ke liye bhejein:\n/get <wtr-lab-chapter-url>"
    )

async def get_chapter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /get <wtr-lab-url>")
        return

    url = context.args[0].strip()
    if "wtr-lab.com" not in url:
        await update.message.reply_text("Sirf valid wtr-lab.com URL bhejein.")
        return

    status_msg = await update.message.reply_text("Fetching chapter...")
    try:
        filename, text_content = scrape_chapter_text(url)
        file_bytes = io.BytesIO(text_content.encode("utf-8"))
        file_bytes.name = f"{filename}.txt"

        await update.message.reply_document(document=file_bytes, caption=filename)
        await status_msg.delete()
    except Exception as e:
        await status_msg.edit_text(f"Error: {e}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("get", get_chapter))
    app.run_polling()
  
