import os
import sys
import time
import logging
import asyncio
import re
import httpx
from datetime import timezone, timedelta
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# -------------------------------------------------------------------------
# 1. System Configuration & Constants
# -------------------------------------------------------------------------
logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger("TG-OnionBox")

TOKEN = os.environ.get("BOT_TOKEN")
try:
    ADMIN_ID = int(os.environ.get("ADMIN_ID", 0))
except ValueError:
    ADMIN_ID = 0

TOR_PROXY = "socks5h://127.0.0.1:9050"
BJ_TIMEZONE = timezone(timedelta(hours=8))

# Pre-compile Regex for performance and strict matching
RE_UID = re.compile(r"#UID_(\d+)")
RE_MSG = re.compile(r"#MSG_(\d+)")

# -------------------------------------------------------------------------
# 2. Network Security: Tor Verification
# -------------------------------------------------------------------------
async def verify_tor_connection():
    logger.info("Verifying Tor tunnel integrity (DNS over Tor)...")
    for attempt in range(1, 11):
        try:
            async with httpx.AsyncClient(proxy=TOR_PROXY, timeout=10.0) as client:
                res = await client.get("https://check.torproject.org/api/ip")
                res.raise_for_status()
                if res.json().get("IsTor"):
                    logger.info(f"✅ Tunnel verified. Exit Node IP: {res.json().get('IP')}")
                    return True
        except Exception:
            pass
        time.sleep(3)
    return False

# -------------------------------------------------------------------------
# 3. Core Relay Logic (Strict Concurrency & Isolation)
# -------------------------------------------------------------------------
async def handle_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Ignore edits or unsupported updates strictly
    if not update.message: return

    user = update.effective_user
    msg = update.message

    msg_id = msg.message_id
    is_photo = bool(msg.photo)
    payload_text = msg.text or msg.caption or ""

    # Calculate exact UTC+8 time
    timestamp = msg.date.astimezone(BJ_TIMEZONE).strftime('%Y-%m-%d %H:%M:%S')

    # --- SCENARIO A: ADMIN REPLYING ---
    if user.id == ADMIN_ID:
        if msg.reply_to_message:
            original_text = msg.reply_to_message.text or msg.reply_to_message.caption or ""

            match_uid = RE_UID.search(original_text)
            match_msg = RE_MSG.search(original_text)

            if match_uid:
                target_uid = int(match_uid.group(1))
                ref_msg_id = match_msg.group(1) if match_msg else "UNKNOWN"

                # Format Output
                outbound_msg = (
                    f"<b>[ 📤 VERIFIED SYSTEM REPLY ]</b>\n"
                    f"<b>Ref MsgID:</b> <code>#MSG_{ref_msg_id}</code>\n"
                    f"<b>Reply Time:</b> <code>{timestamp}</code>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"{payload_text}"
                )

                try:
                    if is_photo:
                        await context.bot.send_photo(chat_id=target_uid, photo=msg.photo[-1].file_id, caption=outbound_msg, parse_mode=ParseMode.HTML)
                    else:
                        await context.bot.send_message(chat_id=target_uid, text=outbound_msg, parse_mode=ParseMode.HTML)
                    #await msg.reply_text("✅ Logged.", disable_notification=True)
                except Exception as e:
                    await msg.reply_text(f"❌ Delivery Failed: {e}")
            else:
                await msg.reply_text("⚠️ Error: Missing #UID_ tag. Chain of custody broken.")
        else:
            await msg.reply_text("💡 System: You must 'Reply' to a log block to route the message.")

    # --- SCENARIO B: USER SENDING ---
    else:
        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        username = f"@{user.username}" if user.username else "N/A"

        # Format Output
        inbound_msg = (
            f"<b>[ 📥 INBOUND SECURE MESSAGE ]</b>\n"
            f"<b>User:</b> {full_name} ({username})\n"
            f"<b>UID:</b> <code>#UID_{user.id}</code>\n"
            f"<b>MsgID:</b> <code>#MSG_{msg_id}</code>\n"
            f"<b>Time:</b> <code>{timestamp}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"{payload_text}"
        )

        try:
            if is_photo:
                await context.bot.send_photo(chat_id=ADMIN_ID, photo=msg.photo[-1].file_id, caption=inbound_msg, parse_mode=ParseMode.HTML)
            else:
                await context.bot.send_message(chat_id=ADMIN_ID, text=inbound_msg, parse_mode=ParseMode.HTML)
        except Exception as e:
            logger.error(f"Routing Error for UID {user.id}: {e}")

# -------------------------------------------------------------------------
# 4. Initialization
# -------------------------------------------------------------------------
if __name__ == '__main__':
    if not TOKEN or ADMIN_ID == 0:
        sys.exit("CRITICAL: BOT_TOKEN or ADMIN_ID missing.")

    if not asyncio.run(verify_tor_connection()):
        sys.exit("CRITICAL: Tor connection failed. Halting to prevent IP leak.")

    # Added timeouts to handle Tor network latency spikes
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .proxy(TOR_PROXY)
        .get_updates_proxy(TOR_PROXY)
        .connect_timeout(20.0)
        .read_timeout(30.0)
        .build()
    )

    # We consolidate start and normal messages into a single, clean handler flow
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO), handle_update))

    logger.info("TG-OnionBox is running in Evidence-Grade Mode.")
    app.run_polling(drop_pending_updates=True)

