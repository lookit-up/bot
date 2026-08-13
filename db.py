"""
supabase-py is a blocking (sync) client. Every function here wraps its calls
in asyncio.to_thread so they never block the bot's event loop.
"""

import asyncio
from supabase_client import supabase_admin, supabase_anon

# ---------------------------------------------------------------- guild config

async def get_guild_config(guild_id: int) -> dict | None:
    def _run():
        res = (
            supabase_admin.table("guild_config")
            .select("*")
            .eq("guild_id", str(guild_id))
            .maybe_single()
            .execute()
        )
        return res.data if res else None
    return await asyncio.to_thread(_run)


async def upsert_guild_config(guild_id: int, **fields) -> dict:
    def _run():
        payload = {"guild_id": str(guild_id), **fields}
        res = supabase_admin.table("guild_config").upsert(payload, on_conflict="guild_id").execute()
        return res.data
    return await asyncio.to_thread(_run)


# --------------------------------------------------------------- discord links

async def get_link_by_discord_id(discord_id: int) -> dict | None:
    def _run():
        res = (
            supabase_admin.table("discord_links")
            .select("*")
            .eq("discord_id", str(discord_id))
            .maybe_single()
            .execute()
        )
        return res.data if res else None
    return await asyncio.to_thread(_run)


async def upsert_link(discord_id: int, supabase_user_id: str, email: str) -> dict:
    def _run():
        payload = {
            "discord_id": str(discord_id),
            "supabase_user_id": supabase_user_id,
            "email": email,
        }
        res = supabase_admin.table("discord_links").upsert(payload, on_conflict="discord_id").execute()
        return res.data
    return await asyncio.to_thread(_run)


# -------------------------------------------------------------------- profiles

async def get_profile(user_id: str) -> dict | None:
    def _run():
        res = (
            supabase_admin.table("profiles")
            .select("*")
            .eq("id", user_id)
            .maybe_single()
            .execute()
        )
        return res.data if res else None
    return await asyncio.to_thread(_run)


async def set_premium(user_id: str, value: bool) -> None:
    def _run():
        supabase_admin.table("profiles").update({"premium": value}).eq("id", user_id).execute()
    await asyncio.to_thread(_run)


# ------------------------------------------------------------- auth OTP flow

async def send_email_otp(email: str) -> None:
    def _run():
        # create_user=False: only sends a code if that email already has an
        # account. If it doesn't, Supabase silently no-ops rather than
        # creating a brand-new account from a Discord DM.
        supabase_anon.auth.sign_in_with_otp({
            "email": email,
            "options": {"should_create_user": False},
        })
    await asyncio.to_thread(_run)


async def verify_email_otp(email: str, code: str):
    """Returns the authenticated user object on success, raises on failure."""
    def _run():
        res = supabase_anon.auth.verify_otp({
            "email": email,
            "token": code,
            "type": "email",
        })
        return res.user
    return await asyncio.to_thread(_run)
