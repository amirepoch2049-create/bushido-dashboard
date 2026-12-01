# BUSHIDO // ILNEO

A small Persian-language Telegram bot for recording workouts, habits, and goals.

## Run on Android with Pydroid 3

1. Install the package in Pydroid's Pip screen:
   `python-telegram-bot>=21,<23`
2. Download `main.py` from this repository and open it in Pydroid 3.
3. Run the script and enter the bot token when prompted. The token is not stored in this repository or printed by the script.
4. Keep Pydroid open while the bot is running. If the app is stopped, the bot stops responding.
5. The local SQLite database `bushido.db` is created on the phone and stores records on that device only.

## Features

- Inline menu and dashboard
- Record workout notes, habits, and goals
- Basic counts in the progress report
- SQLite local persistence

## Important limitations

- This is a phone-hosted prototype, not an always-on cloud deployment.
- The database is local to the phone; it is not synchronized to Telegram or GitHub.
- Do not commit bot tokens or the generated database file.
- If a bot token has ever been exposed, revoke it with BotFather and use a newly generated token.
