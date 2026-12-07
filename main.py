import os
import sys
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from knit_planning_engine import generate_telegram_report, analyze_knit_planning
from generate_pdf import generate_pdf_report

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.environ.get("EXCEL_PATH", os.path.join(BASE_DIR, "knit_planning_dpr.xlsx"))
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "👋 *Welcome Senior Planning Manager!*\n\n"
        "আমি আপনার নিট প্ল্যানিং ও শপ-ফ্লোর মনিটরিং অ্যাসিস্ট্যান্ট (২৪/৭ রেন্ডার ক্লাউডে লাইভ)।\n\n"
        "📌 *Available Commands:*\n"
        "• `/alert` - ক্রিটিকাল রেড এলার্ট ও অ্যাকশন সাজেশন\n"
        "• `/summary` - পুরো ফ্যাক্টরির লাইন এফিসিয়েন্সি ও সামারি\n"
        "• `/line <line_no>` - নির্দিষ্ট লাইনের বিস্তারিত স্ট্যাটাস (e.g. `/line 02`)\n"
        "• `/pdf` - এক্সিকিউটিভ ডিপিআর পিডিএফ রিপোর্ট ডাউনলোড করুন\n"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

async def alert_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ প্ল্যানিং ডেটা স্ক্যান করা হচ্ছে...", parse_mode="Markdown")
    try:
        report = generate_telegram_report(EXCEL_PATH)
        await update.message.reply_text(report, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ ত্রুটি: {str(e)}")

async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reds, warns, greens = analyze_knit_planning(EXCEL_PATH)
    total_lines = len(reds) + len(warns) + len(greens)
    
    summary_text = (
        f"📊 *FACTORY SUMMARY STATUS*\n\n"
        f"• Total Active Lines: *{total_lines}*\n"
        f"• 🔴 Critical Lines: *{len(reds)}*\n"
        f"• 🟡 At-Risk / Lagging: *{len(warns)}*\n"
        f"• 🟢 Smooth / On-Track: *{len(greens)}*\n\n"
        f"বিস্তারিত দেখতে `/alert` দিন অথবা পিডিএফ পেতে `/pdf` দিন।"
    )
    await update.message.reply_text(summary_text, parse_mode="Markdown")

async def line_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("দয়া করে লাইনের নম্বর লিখুন। যেমন: `/line 02`", parse_mode="Markdown")
        return
        
    query = context.args[0].lower().replace("line", "").replace("-", "").strip()
    reds, warns, greens = analyze_knit_planning(EXCEL_PATH)
    
    all_items = reds + warns + greens
    matched = None
    for item in all_items:
        line_num = item["line"].lower().replace("line", "").replace("-", "").strip()
        if query == line_num:
            matched = item
            break
            
    if not matched:
        await update.message.reply_text(f"Line '{context.args[0]}' খুঁজে পাওয়া যায়নি।", parse_mode="Markdown")
        return

    text = f"🧵 *STATUS OF {matched['line']}*\n"
    text += f"Buyer: *{matched['buyer']}* | Style: *{matched['style']}*\n"
    text += f"Actual Output: *{matched['actual']} pcs* (Target: {matched.get('planned', 'N/A')})\n"
    text += f"Efficiency: *{matched['efficiency']}%*\n"
    if "bottleneck" in matched:
        text += f"⚠️ Bottleneck: _{matched['bottleneck']}_\n"
        text += f"💡 Action: {matched['action']}\n"
    else:
        text += "Status: 🟢 Running smoothly.\n"
        
    await update.message.reply_text(text, parse_mode="Markdown")

async def pdf_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📄 এক্সিকিউটিভ পিডিএফ রিপোর্ট তৈরি করা হচ্ছে...", parse_mode="Markdown")
    pdf_out = os.path.join(BASE_DIR, "Daily_Knit_Planning_Report.pdf")
    try:
        generate_pdf_report(EXCEL_PATH, pdf_out)
        with open(pdf_out, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename="Daily_Knit_Planning_Report.pdf",
                caption="🏭 আজকের নিট প্ল্যানিং ও রেড এলার্ট এক্সিকিউটিভ রিপোর্ট।"
            )
    except Exception as e:
        await update.message.reply_text(f"❌ পিডিএফ জেনারেশনে ত্রুটি: {str(e)}")

def main():
    if not TELEGRAM_BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN environment variable not set.")
        sys.exit(1)

    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("alert", alert_command))
    app.add_handler(CommandHandler("summary", summary_command))
    app.add_handler(CommandHandler("line", line_command))
    app.add_handler(CommandHandler("pdf", pdf_command))
    
    print("Bot is polling with PDF generator enabled...")
    app.run_polling()

if __name__ == "__main__":
    main()
