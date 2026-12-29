# ==================================================
# SECURITY CORE - SHARED ANTINUKE SETTINGS
# ==================================================
# One source of truth for every protection module.
# Settings are stored per-guild under the ANTINUKE key
# and edited from the !antinuke panel.
# ==================================================

from data_store import store

DEFAULT_ANTINUKE = {
    "enabled": True,
    "punishment": "ban",
    "threshold": 3,
    "window": 10,
    "auto_revert": True,
    "dm_owner": True,
    "log_channel": 0,

    # ---- moderation actions ----
    "anti_ban": True,
    "anti_unban": True,
    "anti_kick": True,
    "anti_bot_add": True,

    # ---- channels ----
    "anti_channel_create": True,
    "anti_channel_delete": True,
    "anti_channel_update": True,

    # ---- roles ----
    "anti_role_create": True,
    "anti_role_delete": True,
    "anti_role_update": True,
    "anti_member_update": True,

    # ---- emojis / stickers ----
    "anti_emoji_create": True,
    "anti_emoji_delete": True,
    "anti_emoji_update": True,

    # ---- pings ----
    "anti_everyone_ping": True,
    "anti_role_ping": True,
    "role_ping_limit": 2,
    "user_mention_limit": 5,

    # ---- server / integrations / webhooks ----
    "anti_integration": True,
    "anti_guild_update": True,
    "anti_webhook_create": True,
    "anti_webhook_delete": True,
    "anti_webhook_update": True,

    # ---- threads / events / invites / prune ----
    "anti_thread_create": True,
    "anti_thread_delete": True,
    "anti_event_create": True,
    "anti_event_delete": True,
    "anti_prune": True,
    "anti_invite_create": True,

    # ---- chat ----
    "anti_caps": True,
    "anti_caps_percent": 70,
    "anti_caps_min_len": 8,
    "anti_caps_action": "delete",
}

MODULES = [
    ("anti_ban", "Anti Ban", "Unauthorized member bans"),
    ("anti_unban", "Anti Unban", "Unauthorized unbans"),
    ("anti_kick", "Anti Kick", "Unauthorized kicks"),
    ("anti_bot_add", "Anti Bot Add", "Bots added without permission"),
    ("anti_channel_create", "Anti Channel Create", "Mass channel creation"),
    ("anti_channel_delete", "Anti Channel Delete", "Channel deletions"),
    ("anti_channel_update", "Anti Channel Update", "Channel edits / overwrites"),
    ("anti_role_create", "Anti Role Create", "Mass role creation"),
    ("anti_role_delete", "Anti Role Delete", "Role deletions"),
    ("anti_role_update", "Anti Role Update", "Role permission / name edits"),
    ("anti_member_update", "Anti Member Update", "Role / nickname changes"),
    ("anti_emoji_create", "Anti Emoji/Sticker Create", "Emoji and sticker creation"),
    ("anti_emoji_delete", "Anti Emoji/Sticker Delete", "Emoji and sticker deletion"),
    ("anti_emoji_update", "Anti Emoji/Sticker Update", "Emoji and sticker edits"),
    ("anti_everyone_ping", "Anti Everyone/Here Ping", "Mass ping abuse"),
    ("anti_role_ping", "Anti Role Ping", "Role ping abuse"),
    ("anti_integration", "Anti Integration", "Integration add / edit / remove"),
    ("anti_guild_update", "Anti Guild Update", "Server name / icon changes"),
    ("anti_webhook_create", "Anti Webhook Create", "Webhook creation"),
    ("anti_webhook_delete", "Anti Webhook Delete", "Webhook deletion"),
    ("anti_webhook_update", "Anti Webhook Update", "Webhook edits"),
    ("anti_thread_create", "Anti Thread Create", "Thread spam"),
    ("anti_thread_delete", "Anti Thread Delete", "Thread deletions"),
    ("anti_event_create", "Anti Event Create", "Scheduled event spam"),
    ("anti_event_delete", "Anti Event Delete", "Scheduled event deletions"),
    ("anti_prune", "Anti Member Prune", "Mass member prune"),
    ("anti_invite_create", "Anti Invite Create", "Invite spam / raid prep"),
    ("anti_caps", "Anti Caps", "Excessive capital letters"),
]

MODULE_KEYS = [key for key, _label, _hint in MODULES]

PUNISHMENTS = ("ban", "kick", "timeout", "derank")

INSTANT_MODULES = {
    "anti_bot_add", "anti_webhook_create", "anti_webhook_delete", "anti_webhook_update",
    "anti_integration", "anti_prune",
}


def get_settings(guild_id):
    """Return a validated copy of this guild's antinuke settings."""
    raw = store.get("ANTINUKE", guild_id=guild_id) or {}
    if not isinstance(raw, dict):
        raw = {}

    settings = dict(DEFAULT_ANTINUKE)
    for key, default in DEFAULT_ANTINUKE.items():
        if key not in raw:
            continue
        value = raw[key]
        try:
            if isinstance(default, bool):
                value = bool(value)
            elif isinstance(default, int):
                value = int(value)
            elif isinstance(default, str):
                value = str(value)
        except (TypeError, ValueError):
            value = default
        settings[key] = value

    settings["threshold"] = max(1, min(20, settings["threshold"]))
    settings["window"] = max(5, min(300, settings["window"]))
    settings["role_ping_limit"] = max(1, min(10, settings["role_ping_limit"]))
    settings["user_mention_limit"] = max(2, min(20, settings["user_mention_limit"]))
    settings["anti_caps_percent"] = max(50, min(100, settings["anti_caps_percent"]))
    settings["anti_caps_min_len"] = max(4, min(100, settings["anti_caps_min_len"]))

    if settings["punishment"] not in PUNISHMENTS:
        settings["punishment"] = "ban"
    if settings["anti_caps_action"] not in ("delete", "timeout"):
        settings["anti_caps_action"] = "delete"

    return settings


def save_settings(guild_id, settings):
    clean = dict(DEFAULT_ANTINUKE)
    for key, default in DEFAULT_ANTINUKE.items():
        value = settings.get(key, default)
        clean[key] = value
    store.set("ANTINUKE", clean, guild_id=guild_id)
    return clean


def update_setting(guild_id, key, value):
    settings = get_settings(guild_id)
    settings[key] = value
    save_settings(guild_id, settings)
    return settings


def module_enabled(guild_id, key):
    settings = get_settings(guild_id)
    return bool(settings["enabled"] and settings.get(key))


def is_trusted(guild, user, bot=None):
    """Owner / bot owner / co-owner / whitelisted users and roles bypass antinuke."""
    if user is None:
        return True
    if guild is None:
        return True

    user_id = getattr(user, "id", user)
    if user_id == guild.owner_id:
        return True

    me = getattr(guild, "me", None)
    if me is not None and user_id == me.id:
        return True
    if bot is not None and getattr(bot, "user", None) is not None and user_id == bot.user.id:
        return True

    if user_id == store.get("OWNER_ID", guild_id=guild.id, default=0):
        return True
    if user_id in (store.get("CO_OWNERS", guild_id=guild.id) or []):
        return True
    if user_id in (store.get("WHITELIST_USERS", guild_id=guild.id) or []):
        return True

    roles = getattr(user, "roles", None)
    if roles:
        whitelisted_roles = store.get("WHITELIST_ROLES", guild_id=guild.id) or []
        for role in roles:
            if role.id in whitelisted_roles:
                return True

    return False


# ==================================================
# PER-MODULE WHITELIST
# ==================================================
# Every module has its own whitelist. Being whitelisted
# never grants access to antinuke settings - only the
# real owner can disable protection.
# ==================================================

WHITELIST_MODULES = [
    ("all", "All Modules", "Bypass every protection"),
    ("antinuke", "Antinuke (all)", "All antinuke modules"),
    ("antilink", "Anti-Link", "Link filtering"),
    ("antiinvite", "Anti-Invite", "Discord invites"),
    ("anticaps", "Anti-Caps", "Capital letter filter"),
    ("antispam", "Anti-Spam", "Spam detection"),
    ("antimention", "Anti-Mention", "Mass user mentions"),
    ("antiraid", "Anti-Raid", "Join quarantine"),
    ("anti_everyone_ping", "Anti Everyone/Here", "Mass pings"),
    ("anti_role_ping", "Anti Role Ping", "Role ping spam"),
]

WHITELIST_ALIASES = {
    "all": "all",
    "*": "all",
    "global": "all",
    "everything": "all",
    "antinuke": "antinuke",
    "anti-nuke": "antinuke",
    "nuke": "antinuke",
    "antilink": "antilink",
    "anti-link": "antilink",
    "link": "antilink",
    "links": "antilink",
    "antiinvite": "antiinvite",
    "anti-invite": "antiinvite",
    "invite": "antiinvite",
    "invites": "antiinvite",
    "anticaps": "anticaps",
    "anti-caps": "anticaps",
    "caps": "anticaps",
    "antispam": "antispam",
    "anti-spam": "antispam",
    "spam": "antispam",
    "antimention": "antimention",
    "anti-mention": "antimention",
    "mention": "antimention",
    "mentions": "antimention",
    "antiraid": "antiraid",
    "anti-raid": "antiraid",
    "raid": "antiraid",
    "everyone": "anti_everyone_ping",
    "here": "anti_everyone_ping",
    "roleping": "anti_role_ping",
    "role-ping": "anti_role_ping",
}

WHITELIST_MODULE_LABELS = {key: label for key, label, _hint in WHITELIST_MODULES}
for _key, _label, _hint in MODULES:
    WHITELIST_MODULE_LABELS.setdefault(_key, _label)


def normalize_whitelist_module(name):
    """Turn user input into a whitelist module key, or None."""
    if not name:
        return None
    key = str(name).lower().strip().replace(" ", "_")
    if key in WHITELIST_ALIASES:
        return WHITELIST_ALIASES[key]
    if key in MODULE_KEYS:
        return key
    if key in WHITELIST_MODULE_LABELS:
        return key
    return None


def whitelist_module_label(module):
    return WHITELIST_MODULE_LABELS.get(module, str(module).replace("_", " ").title())


def get_module_whitelist(guild_id):
    """Return {module: {'users': [...], 'roles': [...]}} for one guild."""
    raw = store.get("MODULE_WHITELIST", guild_id=guild_id) or {}
    if not isinstance(raw, dict):
        return {}

    clean = {}
    for module, entry in raw.items():
        if not isinstance(entry, dict):
            continue

        users = []
        for value in entry.get("users") or []:
            try:
                users.append(int(value))
            except (TypeError, ValueError):
                continue

        roles = []
        for value in entry.get("roles") or []:
            try:
                roles.append(int(value))
            except (TypeError, ValueError):
                continue

        if users or roles:
            clean[str(module)] = {"users": users, "roles": roles}
    return clean


def set_module_whitelist(guild_id, module, target_id, kind, add=True):
    """Add or remove one user/role from a module whitelist."""
    data = get_module_whitelist(guild_id)
    entry = data.setdefault(module, {"users": [], "roles": []})
    bucket = entry["users" if kind == "user" else "roles"]
    target_id = int(target_id)

    if add:
        if target_id in bucket:
            return False
        bucket.append(target_id)
    else:
        if target_id not in bucket:
            return False
        bucket.remove(target_id)

    if not entry["users"] and not entry["roles"]:
        data.pop(module, None)
    store.set("MODULE_WHITELIST", data, guild_id=guild_id)
    return True


def clear_module_whitelist(guild_id, module):
    data = get_module_whitelist(guild_id)
    if module not in data:
        return False
    data.pop(module, None)
    store.set("MODULE_WHITELIST", data, guild_id=guild_id)
    return True


def whitelisted_modules(guild, user):
    """Every module this member bypasses ('all' means everything)."""
    if guild is None or user is None:
        return {"all"}

    modules = set()
    if is_trusted(guild, user):
        modules.add("all")

    user_id = getattr(user, "id", user)
    role_ids = {role.id for role in (getattr(user, "roles", None) or [])}
    for module, entry in get_module_whitelist(guild.id).items():
        if user_id in entry["users"]:
            modules.add(module)
        elif role_ids and role_ids.intersection(entry["roles"]):
            modules.add(module)
    return modules


def module_bypass(guild, user, module, bot=None):
    """True when this member is trusted for one specific module."""
    if is_trusted(guild, user, bot):
        return True
    if guild is None or user is None:
        return True

    modules = whitelisted_modules(guild, user)
    if "all" in modules or module in modules:
        return True
    if module in MODULE_KEYS and "antinuke" in modules:
        return True
    if module in ("anti_everyone_ping", "anti_role_ping") and "antimention" in modules:
        return True
    return False
