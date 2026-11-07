"""Offline tests for suggestion delivery and moderation commands."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import main


if os.name == "nt":
    preferred_temp_dir = Path(os.environ.get("LOCALAPPDATA", "")) / "Temp" / "opencode"
else:
    preferred_temp_dir = Path()
TEST_TEMP_DIR = preferred_temp_dir if preferred_temp_dir.is_dir() else Path(tempfile.gettempdir())


class SuggestionBotTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.previous_bans = main.banned_users.copy()
        main.banned_users.clear()

    def tearDown(self):
        main.banned_users.clear()
        main.banned_users.update(self.previous_bans)

    async def test_text_suggestion_is_sent_to_configured_admin(self):
        message = SimpleNamespace(
            from_user=SimpleNamespace(id=321, username="suggestor"),
            text_html="A <b>formatted</b> suggestion",
            reply_text=AsyncMock(),
        )
        update = SimpleNamespace(message=message)
        bot = SimpleNamespace(send_message=AsyncMock())
        context = SimpleNamespace(bot=bot)

        with patch.object(main, "ADMIN_ID", 123):
            await main.handle_message(update, context)

        bot.send_message.assert_awaited_once()
        call = bot.send_message.await_args.kwargs
        self.assertEqual(call["chat_id"], 123)
        self.assertIn("@suggestor", call["text"])
        self.assertIn("321", call["text"])
        self.assertIn("<b>formatted</b>", call["text"])
        message.reply_text.assert_awaited_once()

    async def test_admin_ban_and_unban_are_persisted(self):
        admin_message = SimpleNamespace(reply_text=AsyncMock())
        update = SimpleNamespace(
            effective_user=SimpleNamespace(id=123),
            message=admin_message,
        )
        context = SimpleNamespace(args=["@abusive_user"])

        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as folder, \
             patch.object(main, "ADMIN_ID", 123), \
             patch.object(main, "BANNED_FILE", Path(folder) / "banned.json"):
            await main.ban(update, context)
            self.assertEqual(json.loads(main.BANNED_FILE.read_text(encoding="utf-8")), {
                "abusive_user": True,
            })

            context.args = ["@abusive_user"]
            await main.unban(update, context)
            self.assertEqual(json.loads(main.BANNED_FILE.read_text(encoding="utf-8")), {})

    async def test_unsupported_attachment_is_not_reported_as_sent(self):
        message = SimpleNamespace(
            from_user=SimpleNamespace(id=321, username="suggestor"),
            photo=None,
            video=None,
            document=None,
            audio=SimpleNamespace(file_id="audio-id"),
            caption=None,
            reply_text=AsyncMock(),
        )
        update = SimpleNamespace(message=message)
        context = SimpleNamespace(bot=SimpleNamespace())

        with patch.object(main, "ADMIN_ID", 123):
            await main.handle_media(update, context)

        message.reply_text.assert_awaited_once_with(
            "This media type is not supported. Send a photo, video, or document."
        )


class ConsoleOutputTests(unittest.TestCase):
    def test_missing_token_message_works_with_cp1252_console(self):
        env = os.environ.copy()
        env.pop("BOT_TOKEN", None)
        env["PYTHONIOENCODING"] = "cp1252"
        result = subprocess.run(
            [sys.executable, "-B", str(Path(main.__file__).resolve())],
            text=True,
            encoding="cp1252",
            capture_output=True,
            env=env,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Error: BOT_TOKEN is missing", result.stdout)


if __name__ == "__main__":
    unittest.main()
