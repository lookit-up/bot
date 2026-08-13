import os
import aiohttp
import discord
from discord.ext import commands


class Owner(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def _fetch_bytes(self, url: str) -> bytes | None:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return None
                return await resp.read()

    @commands.command(name="avatar")
    @commands.is_owner()
    async def avatar_cmd(self, ctx: commands.Context, image_url: str):
        data = await self._fetch_bytes(image_url)
        if not data:
            await ctx.send("Couldn't download that image.")
            return
        try:
            await self.bot.user.edit(avatar=data)
            await ctx.send("✅ Avatar updated.")
        except discord.HTTPException as e:
            await ctx.send(f"Failed to update avatar: {e}")

    @commands.command(name="banner")
    @commands.is_owner()
    async def banner_cmd(self, ctx: commands.Context, image_url: str):
        data = await self._fetch_bytes(image_url)
        if not data:
            await ctx.send("Couldn't download that image.")
            return
        try:
            await self.bot.user.edit(banner=data)
            await ctx.send("✅ Banner updated.")
        except discord.HTTPException as e:
            await ctx.send(f"Failed to update banner: {e}")

    @commands.command(name="bio")
    @commands.is_owner()
    async def bio_cmd(self, ctx: commands.Context, *, text: str):
        # discord.py has no wrapper for editing the application's "About Me"
        # description, so this hits the REST API directly.
        token = os.environ["DISCORD_TOKEN"]
        headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
        async with aiohttp.ClientSession() as session:
            async with session.patch(
                "https://discord.com/api/v10/applications/@me",
                headers=headers,
                json={"description": text},
            ) as resp:
                if resp.status == 200:
                    await ctx.send("✅ Bio updated.")
                else:
                    body = await resp.text()
                    await ctx.send(f"Failed to update bio ({resp.status}): {body[:500]}")


async def setup(bot: commands.Bot):
    await bot.add_cog(Owner(bot))
