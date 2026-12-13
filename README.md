# BETTING STRATEGY Telegram Bot starter

Included: /start menu, channel join button, admin-only /post and /stats, SQLite user activity tracking.

## Setup
1. In Telegram, open the official @BotFather, create a bot with /newbot, and copy its token.
2. Create your BETTING STRATEGY Telegram channel and add your bot as an administrator with permission to post.
3. Get your own numeric Telegram user ID using a trusted ID utility; put it in ADMIN_IDS.
4. Copy `.env.example` to `.env` and fill in the values.
5. Install Python 3.10+ and run:
   `pip install -r requirements.txt`
   `python bot.py`

## Commands
/start, /matches, /admin, /stats, /post Your verified cricket update

## Important
Live scores and automatic fixture feeds are NOT yet connected. They require a cricket-data provider account/API key and a provider-specific adapter. Use a provider whose licence permits your use. This starter does not scrape casino or betting sites.

Never share your BotFather token. Keep `.env` private. The stats count users who have started/interacted with this bot, not all Telegram channel subscribers.
