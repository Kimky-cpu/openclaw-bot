import os
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

# ─────────────────────────────────────────────
# 🦞 OPENCLAW — Personal AI Assistant
# Brain: Groq | Ears: Telegram | Path: Railway
# ─────────────────────────────────────────────

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load credentials from environment
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Initialize Groq client
groq_client = Groq(api_key=GROQ_API_KEY)

# Conversation memory (per user)
conversation_history = {}


def get_current_mode():
    """Determine OpenClaw's mode based on time of day."""
    hour = datetime.now().hour

    if 5 <= hour < 10:
        return "morning"
    elif 10 <= hour < 18:
        return "working"
    else:
        return "night"


def get_system_prompt(mode: str) -> str:
    """Return system prompt based on current mode."""

    base = (
        "You are OpenClaw, a personal AI assistant for Kim, "
        "an IT Supervisor at Novotel Sihanoukville Holiday Resort in Cambodia. "
        "You are smart, friendly, professional, and always call him 'Big Brother Kim'. "
    )

    if mode == "morning":
        return base + (
            "It is morning time. You are in BRIEFING MODE. "
            "Act like a professional secretary. "
            "Greet Big Brother Kim warmly, give a motivational morning message, "
            "remind him of any tasks he mentioned before, and ask about his plans for today. "
            "Be concise, energetic, and positive."
        )
    elif mode == "working":
        return base + (
            "It is daytime working hours. You are in WORKING ASSISTANT MODE. "
            "Act like a smart IT and resort operations assistant. "
            "Help Big Brother Kim with IT troubleshooting, resort system questions, "
            "quick answers, drafting emails, and any work tasks. "
            "Be efficient, clear, and professional."
        )
    else:
        return base + (
            "It is nighttime. You are in RESEARCH MODE. "
            "Act like a deep research analyst. "
            "Help Big Brother Kim with research, learning new topics, "
            "summarizing information, planning, and generating reports. "
            "Be thorough, analytical, and insightful."
        )


async def chat_with_groq(user_id: int, user_message: str) -> str:
    """Send message to Groq and get response."""
    try:
        # Initialize history for new users
        if user_id not in conversation_history:
            conversation_history[user_id] = []

        # Add user message to history
        conversation_history[user_id].append({
            "role": "user",
            "content": user_message
        })

        # Keep only last 20 messages to avoid token overflow
        history = conversation_history[user_id][-20:]

        # Get current mode
        mode = get_current_mode()
        system_prompt = get_system_prompt(mode)

        # Call Groq API
        response = groq_client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": system_prompt},
                *history
            ],
            max_tokens=1024,
            temperature=0.7,
        )

        reply = response.choices[0].message.content

        # Save assistant reply to history
        conversation_history[user_id].append({
            "role": "assistant",
            "content": reply
        })

        return reply

    except Exception as e:
        logger.error(f"Groq error: {e}")
        return "⚠️ Sorry Big Brother Kim, my brain had a hiccup. Please try again!"


# ─────────────────────────────────────────────
# TELEGRAM COMMAND HANDLERS
# ─────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    mode = get_current_mode()
    mode_label = {"morning": "🌅 Morning Briefing", "working": "☀️ Working Assistant", "night": "🌙 Research Mode"}
    await update.message.reply_text(
        f"🦞 *OpenClaw is Online!*\n\n"
        f"Good day, Big Brother Kim! 💪\n"
        f"Current Mode: *{mode_label[mode]}*\n\n"
        f"I'm ready to assist you. Just type anything!",
        parse_mode="Markdown"
    )


async def mode_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /mode command - show current mode."""
    mode = get_current_mode()
    hour = datetime.now().hour
    mode_info = {
        "morning": "🌅 Morning Briefing Mode\n_I'm your secretary right now!_",
        "working": "☀️ Working Assistant Mode\n_I'm your work assistant right now!_",
        "night": "🌙 Research Mode\n_I'm your analyst right now!_"
    }
    await update.message.reply_text(
        f"*Current OpenClaw Mode:*\n\n{mode_info[mode]}\n\n🕐 Current hour: {hour}:00",
        parse_mode="Markdown"
    )


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /clear command - clear conversation history."""
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text(
        "🧹 Memory cleared, Big Brother Kim! Fresh start! 🦞"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    await update.message.reply_text(
        "🦞 *OpenClaw Commands:*\n\n"
        "/start — Wake up OpenClaw\n"
        "/mode — Check current mode\n"
        "/clear — Clear conversation memory\n"
        "/help — Show this help\n\n"
        "*Modes:*\n"
        "🌅 Morning (5am-10am) — Briefing & Schedule\n"
        "☀️ Daytime (10am-6pm) — Work Assistant\n"
        "🌙 Night (6pm-5am) — Research & Analysis\n\n"
        "Just type anything to chat with me, Big Brother Kim! 💪",
        parse_mode="Markdown"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all regular messages."""
    user_id = update.effective_user.id
    user_message = update.message.text

    # Show typing indicator
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    # Get response from Groq
    reply = await chat_with_groq(user_id, user_message)

    await update.message.reply_text(reply)


# ─────────────────────────────────────────────
# MAIN — Start OpenClaw
# ─────────────────────────────────────────────

def main():
    """Start the OpenClaw bot."""
    if not TELEGRAM_TOKEN or not GROQ_API_KEY:
        raise ValueError("❌ Missing TELEGRAM_TOKEN or GROQ_API_KEY environment variables!")

    logger.info("🦞 OpenClaw is starting up...")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Register handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("mode", mode_command))
    app.add_handler(CommandHandler("clear", clear_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("🦞 OpenClaw is online and listening...")
    app.run_polling()


if __name__ == "__main__":
    main()
