import os

PREFIX = "."
OWNER_ID = int(os.environ.get("DISCORD_OWNER_ID", "0"))
TICKET_URL = os.environ.get("TICKET_URL", "https://example.com")

# (command, short description) — used by .commands / /help
COMMAND_LIST = [
    (".help", "How to get help / open a ticket"),
    (".sync", "Link + sync your Discord role with your LookIt premium status"),
    (".config", "Server owner: configure the bot (command channel, premium role, boosts, ping-on-join)"),
    (".premium grant @user", "Grant a synced user premium (premium-granter role only)"),
    (".commands", "Show this list"),
]
