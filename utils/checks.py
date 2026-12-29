# ==================================================
# CHECKS - SHIELDX PROTECT
# ==================================================

import discord
from discord.ext import commands

from data_store import store


def is_owner():
    async def predicate(ctx):
        gid = ctx.guild.id
        if ctx.author.id == ctx.guild.owner_id:
            return True
        owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
        if owner_id and ctx.author.id == owner_id:
            return True
        if ctx.author.id in (store.get("CO_OWNERS", guild_id=gid) or []):
            return True
        return False
    return commands.check(predicate)


def is_admin():
    """
    Full admin check:
    Server owner, Bot owner, Co-owner, Discord admins
    NOT bot-level admins.
    """
    async def predicate(ctx):
        gid = ctx.guild.id
        if ctx.author.id == ctx.guild.owner_id:
            return True
        owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
        if owner_id and ctx.author.id == owner_id:
            return True
        if ctx.author.id in (store.get("CO_OWNERS", guild_id=gid) or []):
            return True
        perms = ctx.author.guild_permissions
        return perms.administrator or perms.manage_guild
    return commands.check(predicate)


def is_owner_or_admin():
    return is_admin()


def is_mod_member(member) -> bool:
    """Server owner, bot owner, co-owner, bot admin, moderator or Discord admin."""
    guild = member.guild
    gid = guild.id

    if member.id == guild.owner_id:
        return True
    owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
    if owner_id and member.id == owner_id:
        return True
    if member.id in (store.get("CO_OWNERS", guild_id=gid) or []):
        return True
    if member.id in (store.get("ADMIN_USERS", guild_id=gid) or []):
        return True
    if member.id in (store.get("MODERATOR_USERS", guild_id=gid) or []):
        return True
    for role in member.roles:
        if role.id in (store.get("ADMIN_ROLES", guild_id=gid) or []):
            return True
        if role.id in (store.get("MODERATOR_ROLES", guild_id=gid) or []):
            return True
    perms = member.guild_permissions
    return perms.administrator or perms.manage_guild


def is_warner_member(member) -> bool:
    """Warners can only warn and timeout, capped at 4 warnings."""
    if is_mod_member(member):
        return True
    gid = member.guild.id
    if member.id in (store.get("WARNER_USERS", guild_id=gid) or []):
        return True
    for role in member.roles:
        if role.id in (store.get("WARNER_ROLES", guild_id=gid) or []):
            return True
    return False


def is_mod():
    """
    Moderator check: timeout, warn, music.
    Includes: Server owner, Bot owner, Co-owner, Bot admin,
              Moderator, Discord admins.
    """
    async def predicate(ctx):
        return is_mod_member(ctx.author)
    return commands.check(predicate)


def is_warner():
    """Warn permission: staff plus users/roles added with !addwarner."""
    async def predicate(ctx):
        return is_warner_member(ctx.author)
    return commands.check(predicate)


def is_bot_admin():
    """
    Bot-level admin check.
    Includes: Server owner, Bot owner, Co-owner, Bot admin,
              Discord admins.
    """
    async def predicate(ctx):
        gid = ctx.guild.id
        if ctx.author.id == ctx.guild.owner_id:
            return True
        owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
        if owner_id and ctx.author.id == owner_id:
            return True
        if ctx.author.id in (store.get("CO_OWNERS", guild_id=gid) or []):
            return True
        if ctx.author.id in (store.get("ADMIN_USERS", guild_id=gid) or []):
            return True
        for role in ctx.author.roles:
            if role.id in (store.get("ADMIN_ROLES", guild_id=gid) or []):
                return True
        perms = ctx.author.guild_permissions
        return perms.administrator or perms.manage_guild
    return commands.check(predicate)


def is_manager(member) -> bool:
    """Function check for manager/help access."""
    gid = member.guild.id
    if member.id == member.guild.owner_id:
        return True
    owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
    if owner_id and member.id == owner_id:
        return True
    if member.id in (store.get("CO_OWNERS", guild_id=gid) or []):
        return True
    if member.id in (store.get("ADMIN_USERS", guild_id=gid) or []):
        return True
    if member.id in (store.get("MODERATOR_USERS", guild_id=gid) or []):
        return True
    for role in member.roles:
        if role.id in (store.get("ADMIN_ROLES", guild_id=gid) or []):
            return True
        if role.id in (store.get("MODERATOR_ROLES", guild_id=gid) or []):
            return True
    if member.guild_permissions.administrator or member.guild_permissions.manage_guild:
        return True
    return False


def is_bypassed(member) -> bool:
    gid = member.guild.id
    if member.id == member.guild.owner_id:
        return True
    owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
    if owner_id and member.id == owner_id:
        return True
    if member.id in (store.get("CO_OWNERS", guild_id=gid) or []):
        return True
    if member.id in (store.get("WHITELIST_USERS", guild_id=gid) or []):
        return True
    for role in member.roles:
        if role.id in (store.get("WHITELIST_ROLES", guild_id=gid) or []):
            return True
    if member.guild_permissions.administrator:
        return True
    return False


def is_whitelisted(member) -> bool:
    return is_bypassed(member)


def is_strictly_bypassed(member) -> bool:
    gid = member.guild.id
    if member.id == member.guild.owner_id:
        return True
    if member.id in (store.get("WHITELIST_USERS", guild_id=gid) or []):
        return True
    for role in member.roles:
        if role.id in (store.get("WHITELIST_ROLES", guild_id=gid) or []):
            return True
    return False

def is_owner_member(member) -> bool:
    """Server owner, bot owner or co-owner (real owner tier)."""
    guild = member.guild
    gid = guild.id
    if member.id == guild.owner_id:
        return True
    owner_id = store.get("OWNER_ID", guild_id=gid, default=0)
    if owner_id and member.id == owner_id:
        return True
    return member.id in (store.get("CO_OWNERS", guild_id=gid) or [])


def is_whitelisted_for(member, module) -> bool:
    """Admin/global bypass plus a per-module whitelist entry."""
    if is_whitelisted(member):
        return True
    try:
        from utils.security import module_bypass
        return module_bypass(member.guild, member, module)
    except Exception:
        return False
