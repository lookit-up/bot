import discord
from discord.ext import commands

import db


def is_admin():
    async def predicate(ctx: commands.Context):
        return bool(ctx.guild) and (
            ctx.author.guild_permissions.manage_guild or ctx.author.id == ctx.guild.owner_id
        )
    return commands.check(predicate)


class Config(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ---------------------------------------------------------------- .config

    @commands.group(name="config", invoke_without_command=True)
    @is_admin()
    async def config(self, ctx: commands.Context):
        await ctx.send(
            "**Config options:**\n"
            "`.config command channel #channel`\n"
            "`.config premium role @role`\n"
            "`.config premium granter @role`\n"
            "`.config boost #channel <message with {user}>`\n"
            "`.config poj <enable|disable> #channel1 [#channel2] [#channel3] [#channel4] [#channel5]`"
        )

    @config.error
    async def config_error(self, ctx, error):
        if isinstance(error, commands.CheckFailure):
            await ctx.send("You need **Manage Server** to use `.config`.", delete_after=6)

    # ---------------------------------------------------------- command channel

    @config.group(name="command", invoke_without_command=True)
    @is_admin()
    async def config_command(self, ctx: commands.Context):
        await ctx.send("Usage: `.config command channel #channel`")

    @config_command.command(name="channel")
    @is_admin()
    async def config_command_channel(self, ctx: commands.Context, channel: discord.TextChannel):
        await db.upsert_guild_config(ctx.guild.id, command_channel_id=str(channel.id))
        await ctx.send(f"✅ Commands are now restricted to {channel.mention}.")

    # -------------------------------------------------------------- premium

    @config.group(name="premium", invoke_without_command=True)
    @is_admin()
    async def config_premium(self, ctx: commands.Context):
        await ctx.send("Usage: `.config premium role @role` / `.config premium granter @role`")

    @config_premium.command(name="role")
    @is_admin()
    async def config_premium_role(self, ctx: commands.Context, role: discord.Role):
        await db.upsert_guild_config(ctx.guild.id, premium_role_id=str(role.id))
        await ctx.send(f"✅ Premium role set to {role.mention}. `.sync` will grant/remove this.")

    @config_premium.command(name="granter")
    @is_admin()
    async def config_premium_granter(self, ctx: commands.Context, role: discord.Role):
        await db.upsert_guild_config(ctx.guild.id, premium_granter_role_id=str(role.id))
        await ctx.send(f"✅ {role.mention} can now use `.premium grant`.")

    # ---------------------------------------------------------------- boost

    @config.command(name="boost")
    @is_admin()
    async def config_boost(self, ctx: commands.Context, channel: discord.TextChannel, *, message: str):
        await db.upsert_guild_config(
            ctx.guild.id, boost_channel_id=str(channel.id), boost_message=message
        )
        await ctx.send(
            f"✅ Boost announcements will post in {channel.mention}.\n"
            f"Preview: {message.replace('{user}', ctx.author.mention)}"
        )

    # ------------------------------------------------------------------ poj

    @config.command(name="poj")
    @is_admin()
    async def config_poj(
        self,
        ctx: commands.Context,
        state: str,
        channel1: discord.TextChannel = None,
        channel2: discord.TextChannel = None,
        channel3: discord.TextChannel = None,
        channel4: discord.TextChannel = None,
        channel5: discord.TextChannel = None,
    ):
        state = state.lower()
        if state not in ("enable", "disable"):
            await ctx.send("Usage: `.config poj <enable|disable> #channel1 ... up to 5 channels`")
            return

        if state == "disable":
            await db.upsert_guild_config(ctx.guild.id, poj_enabled=False)
            await ctx.send("✅ Ping-on-join disabled.")
            return

        channels = [c for c in (channel1, channel2, channel3, channel4, channel5) if c is not None]
        if not channels:
            await ctx.send("Give at least one channel: `.config poj enable #channel1`")
            return

        await db.upsert_guild_config(
            ctx.guild.id,
            poj_enabled=True,
            poj_channel_ids=[str(c.id) for c in channels],
        )
        chans = ", ".join(c.mention for c in channels)
        await ctx.send(f"✅ Ping-on-join enabled in: {chans}")


async def setup(bot: commands.Bot):
    await bot.add_cog(Config(bot))
