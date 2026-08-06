# Telegram Suggestion / Feedback Bot 🤖

A clean, asynchronous Telegram feedback bot built with `python-telegram-bot` v20+ to receive news, suggestions, photos, videos, and documents from users and forward them to channel administrators.

## 🚀 Features
- **User Submission Handling**: Accepts text messages, images, videos, and file attachments from users.
- **Admin Forwarding**: Automatically forwards received content to the specified administrator (`ADMIN_ID`) along with user metadata (`@username` and `User ID`).
- **HTML Formatting**: Preserves HTML rich-text formatting (bold, italic, links).
- **Persistent Ban System**: Administrators can ban/unban abusive users using `/ban @username` or `/unban @username`. Banned users are saved locally to `banned.json`.
- **Environment Security**: Uses `.env` configuration files to keep Bot Tokens and Admin IDs secure.

## 🛠️ Installation & Setup

1. **Navigate to project directory**:
   ```bash
   cd "Suggest bot"
   ```

2. **Create & activate virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Set your `BOT_TOKEN` (from @BotFather) and `ADMIN_ID` (your numeric Telegram User ID).

5. **Run**:
   ```bash
   python main.py
   ```

## 🛠️ Admin Commands
- `/ban @username` or `/ban user_id` — Bans a user from submitting suggestions.
- `/unban @username` or `/unban user_id` — Removes a user from the ban list.
