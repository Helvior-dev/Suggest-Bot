# Telegram Suggestion Bot

A Telegram bot that forwards text and supported media suggestions to a configured administrator.

## Features

- Receives text messages, photos, videos, and documents.
- Replies with a notice instead of claiming success for unsupported attachment types.
- Forwards the submission to the administrator with the sender's username and Telegram user ID.
- Preserves supported text formatting in the forwarded message.
- Supports administrator-only `/ban` and `/unban` commands.
- Stores the local ban list in `banned.json`.

## Requirements

- Python 3.8 or newer
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- The numeric Telegram user ID of the administrator

## Setup

Clone the repository and enter its directory:

```bash
git clone https://github.com/Helvior-dev/Suggest-Bot.git
cd Suggest-Bot
```

Create and activate a virtual environment, then install dependencies:

- Windows PowerShell:

  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```

- Linux or macOS:

  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```

Copy `.env.example` to `.env` and set `BOT_TOKEN` and `ADMIN_ID`. Keep `.env` private. It is excluded by `.gitignore`.

Start the bot:

```bash
python main.py
```

## Commands

- `/start` shows the submission prompt.
- `/ban @username` or `/ban user_id` blocks a user from submitting.
- `/unban @username` or `/unban user_id` removes a user from the ban list.

Only the configured `ADMIN_ID` can use `/ban` and `/unban`. The bot sends each submission and the sender's Telegram ID to that administrator. Ban data is stored locally in `banned.json` and is not shared across bot instances.
