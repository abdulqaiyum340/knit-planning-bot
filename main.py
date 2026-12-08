import os
import sys
import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Render Port Binding Server
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Knit Planning Bot is running!")

    def log_message(self, format, *args):
        return

def start_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

threading.Thread(target=start_health_server, daemon=True).start()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "স্বাগতম! TMS Knit Planning & DPR Automation Bot প্রস্তুত।\n\n"
        "ব্যবহারযোগ্য কমান্ডসমূহ:\n"
        "• /summary - সামগ্রিক প্ল্যানিং সারসংক্ষেপ\n"
        "• /redalerts - ক্রিটিক্যাল ডেলিভারি ও শর্টেজ তালিকা\n"
        "• /report - পিডিএফ ও এক্সেল রিপোর্ট ডাউনলোড\n"
        "• /help - বিস্তারিত নির্দেশিকা\n\n"
        "ডেইলি প্রোডাকশন ডেটা আপডেট করতে সরাসরি এক্সেল (.xlsx) ফাইল সেন্ড করতে পারেন।"
    )
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "সহায়তা নির্দেশিকা:\n\n"
        "1. এক্সেল ফাইল আপলোড করলে স্বয়ংক্রিয়ভাবে অডিট সম্পন্ন হবে।\n"
        "2. /summary দিয়ে বর্তমান রানিং অর্ডার ও ডিপিআর স্টেটাস দেখা যাবে।\n"
        "3. /redalerts কমান্ড দিয়ে ৭ দিনের মধ্যে ডেলিভারি বা উৎপাদন ঘাটতি দেখা যাবে।"
    )
    await update.message.reply_text(help_text)

async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("বর্তমান শিডিউল ও প্ল্যানিং ডেটা সংকলন করা হচ্ছে...")

async def redalerts_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("সতর্কতা: ক্রিটিক্যাল অর্ডার ও মেশিন ব্রেকডাউন অডিট সম্পন্ন হচ্ছে...")

async def report_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("রিপোর্ট জেনারেট হচ্ছে, অনুগ্রহ করে কিছুক্ষণ অপেক্ষা করুন...")

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    if document.file_name.endswith(('.xlsx', '.xls')):
        await update.message.reply_text(f"ফাইল '{document.file_name}' সফলভাবে গৃহীত হয়েছে। প্রসেসিং শুরু হচ্ছে...")
    else:
        await update.message.reply_text("অনুগ্রহ করে একটি বৈধ এক্সেল ফাইল (.xlsx) আপলোড করুন।")

def main():
    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN এনভায়রনমেন্ট ভেরিয়েবল পাওয়া যায়নি!")
        sys.exit(1)

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("summary", summary_command))
    app.add_handler(CommandHandler("redalerts", redalerts_command))
    app.add_handler(CommandHandler("report", report_command))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    logger.info("Bot is polling with Render health check server enabled...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
