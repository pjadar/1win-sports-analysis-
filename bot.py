import os, sqlite3, logging
from datetime import datetime, timezone
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN=os.getenv("BOT_TOKEN","")
ADMINS={int(x) for x in os.getenv("ADMIN_IDS","").split(",") if x.strip()}
CHANNEL=os.getenv("CHANNEL_USERNAME","")
DB=os.getenv("DB_PATH","bot.db")
logging.basicConfig(level=logging.INFO)

def conn():
    c=sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, first_seen TEXT, last_seen TEXT, username TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, admin_id INTEGER, body TEXT, created_at TEXT)")
    return c

def seen(u):
    now=datetime.now(timezone.utc).isoformat()
    with conn() as c:
        c.execute("""INSERT INTO users VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET last_seen=excluded.last_seen, username=excluded.username""",(u.id,now,now,u.username or ""))

def menu():
    rows=[[InlineKeyboardButton("🏏 Today's Matches",callback_data="matches"),InlineKeyboardButton("📊 Analysis",callback_data="analysis")],
          [InlineKeyboardButton("🔥 Player Stats",callback_data="players"),InlineKeyboardButton("📰 Updates",callback_data="updates")]]
    if CHANNEL: rows.append([InlineKeyboardButton("📢 Join Channel",url="https://t.me/"+CHANNEL.lstrip("@"))])
    return InlineKeyboardMarkup(rows)

async def start(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    seen(update.effective_user)
    await update.message.reply_text("🏏 Welcome to BETTING STRATEGY!\nIndependent cricket previews, statistics and updates. Choose below.\n\nSports information only; no betting services or guaranteed predictions.",reply_markup=menu())

async def click(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer(); seen(q.from_user)
    messages={"matches":"🏏 Match feed\nAutomatic live scores require a cricket-data API provider. Until configured, admins can publish verified updates with /post.",
    "analysis":"📊 Team form, venue context, player statistics and match previews.",
    "players":"🔥 Player statistics feed will appear after a cricket-data provider is connected.",
    "updates":"📰 Follow the channel for verified cricket updates and match reviews."}
    await q.message.reply_text(messages.get(q.data,"Choose an option."),reply_markup=menu())

async def stats(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    seen(update.effective_user)
    if update.effective_user.id not in ADMINS: return await update.message.reply_text("Admin only.")
    with conn() as c:
        total=c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        daily=c.execute("SELECT COUNT(*) FROM users WHERE date(last_seen)=date('now')").fetchone()[0]
        monthly=c.execute("SELECT COUNT(*) FROM users WHERE last_seen>=datetime('now','-30 days')").fetchone()[0]
    await update.message.reply_text(f"📈 Bot statistics\nRegistered users: {total}\nActive today (UTC): {daily}\nActive in last 30 days: {monthly}")

async def post(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    seen(update.effective_user)
    if update.effective_user.id not in ADMINS: return await update.message.reply_text("Admin only.")
    body=" ".join(ctx.args).strip()
    if not body: return await update.message.reply_text("Usage: /post Your verified cricket update")
    with conn() as c: c.execute("INSERT INTO posts(admin_id,body,created_at) VALUES(?,?,?)",(update.effective_user.id,body,datetime.now(timezone.utc).isoformat()))
    if CHANNEL:
        await ctx.bot.send_message(chat_id=CHANNEL,text=body)
        await update.message.reply_text("Published to channel.")
    else: await update.message.reply_text("Saved. Configure CHANNEL_USERNAME to publish.")

async def admin(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    seen(update.effective_user)
    if update.effective_user.id not in ADMINS: return await update.message.reply_text("Admin only.")
    await update.message.reply_text("Admin commands:\n/stats - usage statistics\n/post text - publish channel update\n/matches - match feed status")

async def matches(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    seen(update.effective_user)
    await update.message.reply_text("Automatic fixtures/scores need a cricket-data API key and provider adapter. Admins can publish verified match updates using /post.")

def main():
    if not TOKEN: raise SystemExit("Set BOT_TOKEN in .env first.")
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start)); app.add_handler(CommandHandler("stats",stats))
    app.add_handler(CommandHandler("post",post)); app.add_handler(CommandHandler("admin",admin))
    app.add_handler(CommandHandler("matches",matches)); app.add_handler(CallbackQueryHandler(click))
    app.run_polling()

if __name__=="__main__": main()
