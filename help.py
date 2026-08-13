import discord
from discord import app_commands
from discord.ext import commands

from constants import TICKET_URL, COMMAND_LIST


class HelpLayout(discord.ui.LayoutView):
    """The 'how to request help' v2 embed with an Open Ticket link button."""

    def __init__(self):
        super().__init__(timeout=None)
        container = discord.ui.Container(
            discord.ui.TextDisplay(
                "## Need help?\n"
                "We handle support through **tickets**, not DMs to staff or "
                "posting in general channels — that's the fastest way for "
                "the team to actually see and answer you.\n\n"
                "Click the button below to open a ticket and someone will "
                "be with you shortly."
            ),
            discord.ui.Separator(visible=True),
            discord.ui.ActionRow(
                discord.ui.Button(
                    label="Open a Ticket",
                    style=discord.ButtonStyle.link,
                    url=TICKET_URL,
                )
            ),
            accent_color=discord.Color.blurple(),
        )
        self.add_item(container)


class CommandsLayout(discord.ui.LayoutView):
    """The full command list v2 embed."""

    def __init__(self):
        super().__init__(timeout=None)
        lines = "\n".join(f"`{cmd}` — {desc}" for cmd, desc in COMMAND_LIST)
        container = discord.ui.Container(
            discord.ui.TextDisplay(f"## LookIt Bot — Commands\n{lines}"),
            accent_color=discord.Color.gold(),
        )
        self.add_item(container)


class Help(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def _deliver_privately(self, ctx: commands.Context, view: discord.ui.LayoutView):
        # Delete the invoking message so the request itself isn't left
        # sitting in the channel.
        try:
            await ctx.message.delete()
        except (discord.Forbidden, discord.NotFound):
            pass

        try:
            await ctx.author.send(view=view)
        except discord.Forbidden:
            warn = await ctx.channel.send(
                f"{ctx.author.mention} I couldn't DM you — enable DMs from "
                "server members and try again.",
                delete_after=6,
            )

    @commands.command(name="help")
    async def help_cmd(self, ctx: commands.Context):
        await self._deliver_privately(ctx, HelpLayout())

    @commands.command(name="commands")
    async def commands_cmd(self, ctx: commands.Context):
        await self._deliver_privately(ctx, CommandsLayout())

    @app_commands.command(name="help", description="How to get help / open a support ticket")
    async def help_slash(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=HelpLayout(), ephemeral=True)


async def setup(bot: commands.Bot):
    # app_commands.command-decorated methods on a Cog are registered to the
    # tree automatically when the cog is added — no manual tree.add_command.
    await bot.add_cog(Help(bot))
