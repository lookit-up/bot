import asyncio
import discord
from discord.ext import commands

import db


class Events(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ------------------------------------------------------- ping on join

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        config = await db.get_guild_config(member.guild.id)
        if not config or not config.get("poj_enabled"):
            return

        channel_ids = config.get("poj_channel_ids") or []
        pinged_channels = []

        for cid in channel_ids:
            channel = member.guild.get_channel(int(cid))
            if not channel:
                continue
            try:
                msg = await channel.send(member.mention)
            except discord.Forbidden:
                continue
            pinged_channels.append(channel)
            asyncio.create_task(self._delete_after(msg, 3))

        if pinged_channels:
            mentions = "\n".join(f"• {c.mention}" for c in pinged_channels)
            try:
                await member.send(
                    f"Welcome to **{member.guild.name}**! You were pinged on join in:\n{mentions}"
                )
            except discord.Forbidden:
                pass

    async def _delete_after(self, message: discord.Message, seconds: int):
        await asyncio.sleep(seconds)
        try:
            await message.delete()
        except (discord.Forbidden, discord.NotFound):
            pass

    # ------------------------------------------------------------- boosts

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        if before.premium_since is None and after.premium_since is not None:
            config = await db.get_guild_config(after.guild.id)
            if not config or not config.get("boost_channel_id") or not config.get("boost_message"):
                return
            channel = after.guild.get_channel(int(config["boost_channel_id"]))
            if not channel:
                return

            text = config["boost_message"].replace("{user}", after.mention)
            embed = discord.Embed(description=text, color=discord.Color.magenta())
            embed.set_author(name=str(after), icon_url=after.display_avatar.url)
            try:
                await channel.send(embed=embed)
            except discord.Forbidden:
                pass


async def setup(bot: commands.Bot):
    await bot.add_cog(Events(bot))
