# ==================================================
# AR CORP SECURITY BOT — MAIN
# ==================================================

import os
import sys
import time
import asyncio
import threading
import traceback

import discord
from discord.ext import commands
from dotenv import load_dotenv

import config
from data_store import store
from database import init_database

try:
    from api import start_api
except Exception as _api_error:  # flask is optional; the bot must still boot
    start_api = None
    print(f"Control API disabled: {_api_error!r}")
    print("Install the dashboard dependency with: pip install -r requirements.txt")


def print_banner():
    print("=" * 50)
    print(f"  {store.get('BOT_NAME', guild_id=None, default='AR CORP SECURITY')}")
    print("=" * 50)


def print_online_banner(bot):
    print("=" * 50)
    print("BOT ONLINE")
    print(f"Name: {bot.user.name}")
    print(f"ID: {bot.user.id}")
    print(f"Servers: {len(bot.guilds)}")
    print(f"Cogs loaded: {len(bot.cogs)}")
    print("AR CORP SECURITY IS ONLINE")
    print("=" * 50)


def get_prefix_for_guild(bot, message):
    if not message.guild:
        return commands.when_mentioned(bot, message)
    mode = store.get("PREFIX_MODE", guild_id=message.guild.id, default="prefix")
    if mode == "none":
        # No-prefix mode: commands can be typed without any prefix.
        return commands.when_mentioned_or("")(bot, message)
    prefix = store.get("PREFIX", guild_id=message.guild.id, default="!")
    return commands.when_mentioned_or(prefix)(bot, message)


print(">>> main.py starting <<<")
print_banner()
print("Loading configuration...")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(dotenv_path=ENV_PATH)

print("Checking token...")
TOKEN = os.getenv("DISCORD_TOKEN")

if TOKEN:
    TOKEN = TOKEN.strip().strip('"').strip("'")

if not TOKEN or TOKEN == "" or TOKEN == "YOUR_TOKEN_HERE":
    print("DISCORD_TOKEN not found in .env")
    sys.exit(1)

if len(TOKEN) < 50:
    print("Discord token is invalid (too short).")
    sys.exit(1)

print(f"Token loaded (length: {len(TOKEN)})")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(
    command_prefix=get_prefix_for_guild,
    intents=intents,
    help_command=None,
    case_insensitive=True,
)


# ==================================================
# EVENTS
# ==================================================
@bot.event
async def on_ready():
    print_online_banner(bot)
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="!help | AR CORP SECURITY",
        )
    )
    # Start API server once
    if start_api is not None and not hasattr(bot, "_api_started"):
        bot._api_started = True
        t = threading.Thread(target=start_api, args=(bot,), daemon=True)
        t.start()


@bot.event
async def on_connect():
    print("Connected to Discord gateway.")


@bot.event
async def on_disconnect():
    print("Disconnected from Discord gateway.")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    print(f"Global command error: {error!r}")


@bot.event
async def on_command(ctx):
    try:
        gid = ctx.guild.id if ctx.guild else 0
        counters = store.get("COMMAND_COUNTERS", guild_id=gid) or {}
        cmd_name = ctx.command.qualified_name
        counters[cmd_name] = counters.get(cmd_name, 0) + 1
        store.set("COMMAND_COUNTERS", counters, guild_id=gid)

        events = store.get("RECENT_EVENTS", guild_id=None) or []
        events.append({
            "timestamp": int(time.time()),
            "type": "command",
            "text": f"{ctx.author} ran !{cmd_name} in {ctx.guild.name if ctx.guild else 'DM'}"
        })
        store.set("RECENT_EVENTS", events[-200:], guild_id=None)
    except Exception:
        pass


@bot.event
async def on_member_join(member):
    try:
        events = store.get("RECENT_EVENTS", guild_id=None) or []
        events.append({
            "timestamp": int(time.time()),
            "type": "join",
            "text": f"{member.name} joined {member.guild.name}"
        })
        store.set("RECENT_EVENTS", events[-200:], guild_id=None)
    except Exception:
        pass


@bot.event
async def on_member_remove(member):
    try:
        events = store.get("RECENT_EVENTS", guild_id=None) or []
        events.append({
            "timestamp": int(time.time()),
            "type": "leave",
            "text": f"{member.name} left {member.guild.name}"
        })
        store.set("RECENT_EVENTS", events[-200:], guild_id=None)
    except Exception:
        pass


# ==================================================
# COG LOADER
# ==================================================
async def load_cogs():
    cog_folder = os.path.join(BASE_DIR, "cogs")

    if not os.path.isdir(cog_folder):
        print(f"cogs folder not found: {cog_folder}")
        return

    for filename in sorted(os.listdir(cog_folder)):
        if filename.endswith(".py") and not filename.startswith("_"):
            cog_name = f"cogs.{filename[:-3]}"
            try:
                await bot.load_extension(cog_name)
                print(f"   Loaded: {cog_name}")
            except Exception as e:
                print(f"   Failed to load {cog_name}: {e!r}")
                traceback.print_exc()


# ==================================================
# MAIN
# ==================================================
async def main():
    init_database()
    print("\nLoading cogs...")
    async with bot:
        await load_cogs()
        print("\nConnecting to Discord...")
        await bot.start(TOKEN)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except discord.LoginFailure:
        print("Discord token is invalid.")
        sys.exit(1)
    except discord.PrivilegedIntentsRequired:
        print("Privileged intents are NOT enabled.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nBot stopped by user (Ctrl+C).")
        sys.exit(0)
    except Exception as e:
        print("Fatal error:")
        print(f"   {e!r}")
        traceback.print_exc()
        sys.exit(1)
