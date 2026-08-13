import os
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv

import db
from constants import PREFIX
from keep_alive import keep_alive

load_dotenv()  # no-op on Replit if you're using Secrets instead of a .env file

intents = discord.Intents.default()
intents.members = True          # required: member join/update events, role sync
intents.message_content = True  # required: prefix commands

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

COGS = ["cogs.help", "cogs.sync", "cogs.config", "cogs.premium", "cogs.owner", "cogs.events"]

# Commands that should always work regardless of the configured command
# channel — admins need a way to reconfigure/unstick the channel restriction.
EXEMPT_ROOT_COMMANDS = {"config"}


@bot.check
async def restrict_to_command_channel(ctx: commands.Context):
    if not ctx.guild:
        return True
    root = ctx.command.root_parent.name if ctx.command.root_parent else ctx.command.name
    if root in EXEMPT_ROOT_COMMANDS:
        return True

    config = await db.get_guild_config(ctx.guild.id)
    channel_id = config.get("command_channel_id") if config else None
    if not channel_id:
        return True
    if ctx.channel.id == int(channel_id):
        return True

    try:
        await ctx.message.delete()
    except (discord.Forbidden, discord.NotFound):
        pass
    channel_mention = f"<#{channel_id}>"
    try:
        await ctx.author.send(f"Please use commands in {channel_mention} in **{ctx.guild.name}**.")
    except discord.Forbidden:
        pass
    return False


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} ({bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s).")
    except Exception as e:
        print(f"Slash command sync failed: {e}")


async def main():
    async with bot:
        for cog in COGS:
            await bot.load_extension(cog)
        await bot.start(os.environ["DISCORD_TOKEN"])


if __name__ == "__main__":
    keep_alive()
    asyncio.run(main())
