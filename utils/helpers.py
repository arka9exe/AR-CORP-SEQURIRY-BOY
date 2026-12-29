# ==================================================
# HELPERS - SHIELDX PROTECT
# ==================================================

import re
import discord
import config
from data_store import store


LINK_REGEX = re.compile(r"(https?://[^\s]+|www\.[^\s]+|discord\.gg/[^\s]+|discord\.com/invite/[^\s]+)", re.IGNORECASE)
INVITE_REGEX = re.compile(r"(discord\.gg/[^\s]+|discord\.com/invite/[^\s]+)", re.IGNORECASE)
YOUTUBE_REGEX = re.compile(r"(youtube\.com|youtu\.be|youtube-nocookie\.com)", re.IGNORECASE)


def contains_link(t): return bool(LINK_REGEX.search(t))
def contains_invite(t): return bool(INVITE_REGEX.search(t))
def contains_youtube(t): return bool(YOUTUBE_REGEX.search(t))


def is_domain_allowed(text):
    urls = LINK_REGEX.findall(text)
    if not urls:
        return True
    allowed = ["github.com", "google.com"]
    for url in urls:
        if not any(d in url.lower() for d in allowed):
            return False
    return True


def is_command_message(bot, message):
    """True when a message is aimed at this bot's command handler.

    Works with normal prefixes, mention prefixes and no-prefix mode,
    so chat protections do not punish people for running commands.
    """
    if message is None or not message.guild or not message.content:
        return False

    content = message.content
    gid = message.guild.id
    prefix = store.get("PREFIX", guild_id=gid, default="!")

    if prefix and content.startswith(prefix):
        return True
    try:
        if bot.user and bot.user.mentioned_in(message):
            return True
    except Exception:
        pass

    mode = store.get("PREFIX_MODE", guild_id=gid, default="prefix")
    if mode == "none":
        first = content.split(maxsplit=1)[0].lower() if content.split() else ""
        if not first:
            return False
        for command in bot.commands:
            if command.name == first or first in command.aliases:
                return True
    return False


def warn_progress(count, limit=4):
    count = max(0, min(int(count), int(limit)))
    return "\u25b0" * count + "\u25b1" * (limit - count)


def make_embed(title, description="", color=None):
    return discord.Embed(
        title=title,
        description=description if description else None,
        color=color or config.BOT_COLOR,
    )


def premium_embed(title, description="", color=None, footer=None, thumbnail=None, image=None, fields=None):
    embed = discord.Embed(
        title=title,
        description=description if description else None,
        color=color or config.BOT_COLOR,
    )
    if footer: embed.set_footer(text=footer)
    if thumbnail: embed.set_thumbnail(url=thumbnail)
    if image: embed.set_image(url=image)
    if fields:
        for name, value, inline in fields:
            embed.add_field(name=name, value=value, inline=inline)
    return embed


def ok_embed(title, description=""):
    return discord.Embed(title=title, description=description if description else None, color=0x2ECC71)


def error_embed(title, description=""):
    return discord.Embed(title=title, description=description if description else None, color=0xE74C3C)


def warn_embed(title, description=""):
    return discord.Embed(title=title, description=description if description else None, color=0xF39C12)


def info_embed(title, description=""):
    return discord.Embed(title=title, description=description if description else None, color=config.BOT_COLOR)


async def send_log(bot, guild, embed):
    cid = store.get("LOG_CHANNEL_ID", guild_id=guild.id, default=0)
    if not cid: return
    ch = guild.get_channel(cid)
    if ch:
        try: await ch.send(embed=embed)
        except Exception: pass


async def send_security_log(bot, guild, embed):
    cid = store.get("SECURITY_LOG_CHANNEL_ID", guild_id=guild.id, default=0)
    if not cid: return
    ch = guild.get_channel(cid)
    if ch:
        try: await ch.send(embed=embed)
        except Exception: pass


async def send_bot_request_log(bot, guild, embed):
    cid = store.get("BOT_REQUEST_LOG_CHANNEL_ID", guild_id=guild.id, default=0)
    if not cid: return
    ch = guild.get_channel(cid)
    if ch:
        try: await ch.send(embed=embed)
        except Exception: pass


async def dm_user(member, embed, gif_url=None):
    try:
        if gif_url: embed.set_image(url=gif_url)
        await member.send(embed=embed)
        return True
    except Exception:
        return False


def make_punish_embed(action, guild_name, user, reason, duration=None, gif_url=None):
    lines = [
        f"User: {user.mention}",
        f"ID: {user.id}",
        f"Server: {guild_name}",
    ]
    if duration:
        lines.append(f"Duration: {duration}")
    lines.append(f"Reason: {reason}")
    embed = discord.Embed(
        title=action.upper(),
        description="\n".join(lines) + "\n\nIf you think this was a mistake, contact the server owner.",
        color=0xE74C3C,
    )
    if gif_url: embed.set_image(url=gif_url)
    embed.set_footer(text="SHIELDX PROTECT | Security System")
    return embed