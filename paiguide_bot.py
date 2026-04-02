
import logging
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Set up logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot token and OpenAI API key
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the command /start is issued."""
    user = update.effective_user
    welcome_message_mm = (
        "မင်္ဂလာပါ 👋! ကျွန်ုပ်သည် သင်၏ AI လမ်းညွှန် Paiguide ဖြစ်ပါသည်။\n"  # Hello! I am your AI guide Paiguide.
        "မည်သည့်အရာတွင်မဆို ကူညီရန် အသင့်ရှိပါသည်။\n"  # I am ready to help with anything.
        "/help ကိုနှိပ်၍ ကျွန်ုပ်လုပ်ဆောင်နိုင်သည်များကို ကြည့်ရှုနိုင်ပါသည်။"
    )  # Click /help to see what I can do.
    await update.message.reply_html(
        rf"Hi {user.mention_html()}!\n{welcome_message_mm}"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message when the command /help is issued."""
    help_message_en = (
        "Hello! I am Paiguide, your friendly AI assistant.\n"
        "I can help you with a variety of tasks, including:\n"
        "- Answering your questions\n"
        "- Providing information on various topics\n"
        "- Offering guidance and advice\n"
        "- Conversing in both English and Myanmar language\n"
        "Just type your question or request, and I will do my best to assist you!"
    )
    help_message_mm = (
        "မင်္ဂလာပါ! ကျွန်ုပ်သည် သင်၏ ဖော်ရွေသော AI လက်ထောက် Paiguide ဖြစ်ပါသည်။\n"
        "ကျွန်ုပ်သည် သင့်အား ကိစ္စအမျိုးမျိုးတွင် ကူညီနိုင်ပါသည်။ ဥပမာအားဖြင့်:\n"
        "- သင့်မေးခွန်းများကို ဖြေကြားခြင်း\n"
        "- အကြောင်းအရာအမျိုးမျိုးနှင့်ပတ်သက်၍ အချက်အလက်များ ပေးခြင်း\n"
        "- လမ်းညွှန်မှုနှင့် အကြံဉာဏ်များ ပေးခြင်း\n"
        "- အင်္ဂလိပ်နှင့် မြန်မာဘာသာစကား နှစ်မျိုးလုံးဖြင့် စကားပြောဆိုခြင်း\n"
        "သင်၏ မေးခွန်း သို့မဟုတ် တောင်းဆိုချက်ကို ရိုက်ထည့်လိုက်ပါ၊ ကျွန်ုပ် အတတ်နိုင်ဆုံး ကူညီပေးပါမည်။"
    )
    await update.message.reply_text(f"{help_message_en}\n\n{help_message_mm}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles general messages and uses OpenAI to generate responses."""
    user_message = update.message.text
    logger.info(f"User message: {user_message}")

    try:
        # Use OpenAI to generate a response
        chat_completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are a friendly and helpful AI assistant named Paiguide. You can communicate in both English and Myanmar (Burmese) language. Provide helpful guidance and advice."},
                {"role": "user", "content": user_message}
            ]
        )
        bot_response = chat_completion.choices[0].message.content
        await update.message.reply_text(bot_response)
    except Exception as e:
        logger.error(f"Error communicating with OpenAI: {e}")
        await update.message.reply_text("Sorry, I'm having trouble connecting to my brain right now. Please try again later!")

def main() -> None:
    """Start the bot."""
    # Create the Application and pass it your bot's token.
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # On different commands - answer in Telegram
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    # On non command i.e. message - handle the message
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
