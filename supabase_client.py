import os
from supabase import create_client, Client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_ANON_KEY = os.environ["SUPABASE_ANON_KEY"]
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

# anon client — only used for the email-OTP auth flow in .sync, since that's
# a normal end-user auth action (sign_in_with_otp / verify_otp).
supabase_anon: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# admin client — service role key bypasses Row Level Security entirely.
# Used for everything else the bot needs to read/write (profiles, guild
# config, discord_links) since the bot itself is never an "authenticated"
# Supabase user.
supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
