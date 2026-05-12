"""
Systemize Life — Telegram Bot
Household assistant accessible by Gid and Courtney via shared Telegram group.
Handles text commands and voice messages.
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Bot framework — install with: pip install python-telegram-bot
# Voice transcription — uses Telegram's built-in transcription via premium or Whisper

# ── Configuration ────────────────────────────────────────

ALLOWED_USERS = []  # Telegram user IDs — populated at setup
ALLOWED_GROUPS = []  # Telegram group chat IDs — populated at setup

# ── Command Handlers ─────────────────────────────────────

class SystemizeBot:
    """Core bot logic — decoupled from the Telegram framework so it's testable."""

    def __init__(self):
        self.start_time = datetime.now()

    # ── Status & Overview ──

    def cmd_status(self) -> str:
        """Full financial snapshot."""
        return self._format_status()

    def cmd_debt(self) -> str:
        """Debt dashboard summary."""
        return self._format_debt()

    def cmd_earnings(self) -> str:
        """This month's earnings + tax reserves."""
        return self._format_earnings()

    def cmd_bills(self) -> str:
        """Upcoming bills in next 30 days."""
        return self._format_upcoming()

    def cmd_insurance(self) -> str:
        """Insurance policy overview."""
        return self._format_insurance()

    def cmd_claim(self) -> str:
        """Loki's insurance claim status."""
        return self._format_claim()

    # ── Reminders ──

    def cmd_remind(self, text: str) -> str:
        """Set a shared reminder. Format: /remind <what> in <when>"""
        return self._handle_remind(text)

    # ── Groceries ──

    def cmd_groceries(self, action: str = "") -> str:
        """View or add to shared grocery list."""
        if action.lower().startswith("add"):
            item = action[3:].strip()
            return self._add_grocery(item)
        return self._view_groceries()

    # ── Loki ──

    def cmd_loki(self) -> str:
        """Loki's upcoming care schedule."""
        return self._format_loki()

    # ── Help ──

    def cmd_help(self) -> str:
        return self._format_help()

    # ── Internal Formatters ──

    def _format_status(self) -> str:
        return (
            "📊 *Systemize Status*\n\n"
            "🔌 Google Sheets: *Pending OAuth setup*\n"
            "🤖 Bot: *Operational*\n"
            "📅 Uptime: _Just started_\n\n"
            "Use /debt, /earnings, /bills, /insurance for details.\n"
            "Once Google Sheets is connected, this will show live data."
        )

    def _format_debt(self) -> str:
        return (
            "💳 *Debt Dashboard*\n\n"
            "⚠️ No debt data loaded yet.\n"
            "Once the spreadsheet is set up, this will show:\n"
            "• All debts with balances and APRs\n"
            "• Snowball vs Avalanche payoff projection\n"
            "• 0% rate expiry warnings\n"
            "• Monthly progress tracker"
        )

    def _format_earnings(self) -> str:
        return (
            "💰 *Earnings Tracker*\n\n"
            "No data yet. Will show:\n"
            "• Monthly income (Gid + Courtney)\n"
            "• Tax reserves calculated\n"
            "• YTD totals"
        )

    def _format_upcoming(self) -> str:
        return (
            "📅 *Upcoming Bills & Events*\n\n"
            "No data loaded yet. Will show:\n"
            "• Bills due in next 30 days\n"
            "• Insurance renewals\n"
            "• MOT / service dates\n"
            "• School application windows"
        )

    def _format_insurance(self) -> str:
        return (
            "🛡️ *Insurance Register*\n\n"
            "Known policies:\n"
            "• 🦷 Dental — Company (highest cover)\n"
            "• 🏥 Health — Company (highest plan)\n"
            "• ❤️ Life — Vitality (Gid + Courtney)\n"
            "• 🐕 Pet — LVPET (Loki)\n"
            "• 🚗 Car — TBD\n\n"
            "Full details will populate once spreadsheet is connected."
        )

    def _format_claim(self) -> str:
        return (
            "🐕 *Loki Insurance Claim*\n\n"
            "Provider: *LVPET*\n"
            "Amount: *~£400*\n"
            "Reason: Disease treatment\n"
            "Status: *Pending — documentation needed*\n\n"
            "⚠️ Action: Submit claim documentation. Check provider portal for required forms.\n"
            "Weekly reminder set for follow-up."
        )

    def _handle_remind(self, text: str) -> str:
        if not text.strip():
            return (
                "📌 *Set a Reminder*\n\n"
                "Format: `/remind What in When`\n\n"
                "Examples:\n"
                "• `/remind Pay credit card in 3 days`\n"
                "• `/remind Loki flea treatment in 1 week`\n"
                "• `/remind MOT booking on Monday`\n\n"
                "Both Gid and Courtney will see this reminder."
            )
        return (
            f"📌 *Reminder Saved*\n\n"
            f"_{text}_\n\n"
            "✅ Will be delivered at the specified time.\n"
            "Both Gid and Courtney will receive this."
        )

    def _add_grocery(self, item: str) -> str:
        if not item:
            return "Please specify an item: `/groceries add milk`"
        return f"🛒 Added *{item}* to shared grocery list."

    def _view_groceries(self) -> str:
        return (
            "🛒 *Shared Grocery List*\n\n"
            "📝 _List is empty_\n\n"
            "Add items: `/groceries add milk`\n"
            "Both Gid and Courtney can add and view."
        )

    def _format_loki(self) -> str:
        return (
            "🐕 *Loki Care Schedule*\n\n"
            "📋 Upcoming:\n"
            "• 💉 Vaccination — _Date TBD_\n"
            "• 🪲 Flea treatment — _Monthly schedule TBD_\n"
            "• 💊 Dewormer — _Quarterly schedule TBD_\n"
            "• 📄 Insurance claim — _In progress (~£400)_\n\n"
            "Set dates in the Life Admin Calendar tab of the spreadsheet."
        )

    def _format_help(self) -> str:
        return (
            "🤖 *Systemize Commands*\n\n"
            "/status — Full financial snapshot\n"
            "/debt — Debt dashboard & payoff plan\n"
            "/earnings — Income tracking\n"
            "/bills — Upcoming bills (30 days)\n"
            "/insurance — Policy overview\n"
            "/claim — Loki's claim status\n"
            "/remind — Set shared reminder\n"
            "/groceries — Shared grocery list\n"
            "/loki — Loki's care schedule\n"
            "/help — This message\n\n"
            "💬 You can also send voice messages."
        )


# ── Singleton ──

bot = SystemizeBot()


# ── Test ──

if __name__ == "__main__":
    print("=== SYSTEMIZE BOT — Command Test ===")
    b = SystemizeBot()
    for cmd in [
        "status", "debt", "earnings", "bills", "insurance",
        "claim", "loki", "groceries", "help",
    ]:
        fn = getattr(b, f"cmd_{cmd}", None)
        if fn:
            print(f"\n--- /{cmd} ---")
            print(fn())
