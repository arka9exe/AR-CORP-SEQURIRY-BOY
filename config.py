# ==================================================
# CONFIG - SHIELDX PROTECT
# ==================================================

from data_store import store

BOT_COLOR = 0x9B59B6

DEFAULTS = {
    "BOT_NAME": "SHIELDX PROTECT",
    "PREFIX": "!",
    "PREFIX_MODE": "prefix",
    "WARN_TIMEOUT_MINUTES": 30,
    "WARN_LIMIT": 4,
    "VERIFY_WEB_PORT": 8080,
    "VERIFY_BASE_URL": "",
    "VERIFY_TOKEN_TTL": 600,
    "RAID_JOIN_LIMIT": 8,
    "RAID_WINDOW": 30,
    "RAID_TIMEOUT_MINUTES": 10,
    "RAID_DURATION_MINUTES": 5,
    "RAID_ACCOUNT_AGE_DAYS": 7,
    "RAID_SUSPICIOUS_JOINS": 4,
    "RAID_ACTION": "timeout",
    "RAID_AUTO_LOCKDOWN": True,
    "RAID_RAISE_VERIFICATION": True,
    "RAID_ACTIVE_UNTIL": 0,
    "OWNER_ID": 0,
    "CO_OWNERS": [],
    "WELCOME_CHANNEL_ID": 0,
    "GOODBYE_CHANNEL_ID": 0,
    "LOG_CHANNEL_ID": 0,
    "SECURITY_LOG_CHANNEL_ID": 0,
    "SECURITY_LOGS": True,
    "BOT_REQUEST_LOG_CHANNEL_ID": 0,
    "VERIFICATION_CHANNEL_ID": 0,
    "TICKET_CATEGORY_ID": 0,
    "TICKET_LOG_CHANNEL_ID": 0,
    "TICKET_SUPPORT_ROLE_ID": 0,
    "VERIFIED_ROLE_ID": 0,
    "UNVERIFIED_ROLE_ID": 0,
    "VERIFIED_TAG": "",
    "INTRO_NAME": "",
    "NICK_PREFIX": "",
    "MODERATOR_USERS": [],
    "MODERATOR_ROLES": [],
    "WHITELIST_USERS": [],
    "WHITELIST_ROLES": [],
    "WHITELIST_BOTS": [],
    "BOT_ADDER_ROLES": [],
    "AUTO_REACT_USERS": {},
    "AUTO_REACT_WORDS": {},
    "HONEYPOT_CHANNELS": {},
    "BLACKLIST_WORDS": [],
    "GIF_WELCOME": "https://media.tenor.com/9RQWrO5nNW0AAAAC/welcome-anime.gif",
    "GIF_GOODBYE": "https://media.tenor.com/vL7kr3xKzNoAAAAC/goodbye-bye.gif",
    "WELCOME_ENABLED": True,
    "WELCOME_DM": True,
    "GOODBYE_ENABLED": True,
    "WELCOME_MESSAGE": "",
    "GOODBYE_MESSAGE": "",
    "ANTI_LINK": True,
    "ANTI_SPAM": True,
    "ANTI_RAID": True,
    "ANTI_NUKE": True,
    "ANTI_INVITE": True,
    "ANTI_MENTION": True,
    "ANTI_BOT": True,
    "AUTO_REPLY": True,
    "AI_CHAT": True,
    "AI_API_KEY": "",
    "AI_MODEL": "openai/gpt-oss-120b",
    "AI_BASE_URL": "https://api.groq.com/openai/v1",
    "BOT_NAME_PROTECT": True,
    "LOCKED_CHANNELS": [],
    "SPAM_LIMIT": 4,
    "SPAM_WINDOW": 5,
    "GIF_TIMEOUT": "https://media.tenor.com/On7kGCTKSqMAAAAC/anime-cry.gif",
    "GIF_WARN": "https://media.tenor.com/5R1oJzX5q3cAAAAC/anime-warning.gif",
    "GIF_BAN": "https://media.tenor.com/O0Agd7CGs3cAAAAC/ban-hammer.gif",
    "GIF_KICK": "https://media.tenor.com/x8v1oNUOmg4AAAAC/anime-kick.gif",
    "GIVEAWAYS": {},
    "GIVEAWAY_EMOJI": "",
    "GIVEAWAY_STICKER": 0,
    "PENDING_BOTS": {},
    "TICKETS": {},
    "TICKET_COUNTER": 0,
    "TICKET_CHANNEL_ID": 0,
    "CUSTOM_MENTIONS": {},
    "COMMAND_COUNTERS": {},
}


def __getattr__(name):
    if name in DEFAULTS:
        return store.get(name, guild_id=None, default=DEFAULTS[name])
    raise AttributeError(f"config has no attribute '{name}'")


def __setattr__(name, value):
    store.set(name, value, guild_id=None)