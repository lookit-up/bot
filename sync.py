import re
import discord
from discord.ext import commands

import db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Sync(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def _apply_role(self, ctx: commands.Context, is_premium: bool):
        """If invoked in a guild with a premium role configured, add/remove it."""
        if not ctx.guild:
            return None
        config = await db.get_guild_config(ctx.guild.id)
        if not config or not config.get("premium_role_id"):
            return None
        role = ctx.guild.get_role(int(config["premium_role_id"]))
        if not role:
            return None
        member = ctx.guild.get_member(ctx.author.id) or await ctx.guild.fetch_member(ctx.author.id)
        try:
            if is_premium and role not in member.roles:
                await member.add_roles(role, reason="LookIt sync: premium active")
            elif not is_premium and role in member.roles:
                await member.remove_roles(role, reason="LookIt sync: premium inactive")
        except discord.Forbidden:
            await ctx.send(
                f"{ctx.author.mention} I found your account but don't have permission "
                f"to manage the {role.mention} role — ask a server admin to check my role position.",
                delete_after=10,
            )
        return role

    async def _dm_flow(self, ctx: commands.Context):
        try:
            dm = await ctx.author.create_dm()
            await dm.send(
                "**Let's sync your LookIt account.**\n"
                "What's the email you signed up to LookIt with?"
            )
        except discord.Forbidden:
            await ctx.send(
                f"{ctx.author.mention} I can't DM you — enable DMs from server "
                "members and run `.sync` again.",
                delete_after=8,
            )
            return

        def in_dm(m: discord.Message):
            return m.author.id == ctx.author.id and isinstance(m.channel, discord.DMChannel)

        try:
            email_msg = await self.bot.wait_for("message", check=in_dm, timeout=300)
        except Exception:
            await dm.send("Timed out waiting for your email. Run `.sync` again when you're ready.")
            return

        email = email_msg.content.strip().lower()
        if not EMAIL_RE.match(email):
            await dm.send("That doesn't look like a valid email. Run `.sync` again to retry.")
            return

        await dm.send("Sending a verification code to that email — check your inbox (and spam folder).")
        await db.send_email_otp(email)
        await dm.send("Reply here with the 6-digit code from the email.")

        try:
            code_msg = await self.bot.wait_for("message", check=in_dm, timeout=300)
        except Exception:
            await dm.send("Timed out waiting for the code. Run `.sync` again when you're ready.")
            return

        code = code_msg.content.strip()
        try:
            user = await db.verify_email_otp(email, code)
        except Exception:
            await dm.send(
                "That code didn't verify — it may be wrong or expired. Run `.sync` again to retry."
            )
            return

        if not user:
            await dm.send("Verification failed. Run `.sync` again to retry.")
            return

        await db.upsert_link(ctx.author.id, user.id, email)
        await dm.send("✅ Your Discord account is now linked to your LookIt account.")

        profile = await db.get_profile(user.id)
        is_premium = bool(profile and profile.get("premium"))
        role = await self._apply_role(ctx, is_premium)
        if role:
            await dm.send(
                f"Premium is **{'active' if is_premium else 'not active'}** — "
                f"the {role.name} role has been {'added' if is_premium else 'removed'} in {ctx.guild.name}."
            )
        elif is_premium:
            await dm.send("Premium is **active** on your account.")

    @commands.command(name="sync")
    async def sync_cmd(self, ctx: commands.Context):
        link = await db.get_link_by_discord_id(ctx.author.id)

        if not link:
            await self._dm_flow(ctx)
            return

        profile = await db.get_profile(link["supabase_user_id"])
        is_premium = bool(profile and profile.get("premium"))
        role = await self._apply_role(ctx, is_premium)

        if ctx.guild and role:
            await ctx.send(
                f"{ctx.author.mention} synced — premium is "
                f"**{'active' if is_premium else 'not active'}**.",
                delete_after=10,
            )
        else:
            await ctx.send(
                f"{ctx.author.mention} synced — premium is "
                f"**{'active' if is_premium else 'not active'}**.",
                delete_after=10,
            )


async def setup(bot: commands.Bot):
    await bot.add_cog(Sync(bot))
