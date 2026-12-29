# ==================================================
# DATA STORE - SHIELDX PROTECT
# ==================================================

import json
import os

DATA_FILE = "croxy_data.json"

GLOBAL_DEFAULT = {
    "AI_API_KEY": "",
    "AI_MODEL": "openai/gpt-oss-120b",
    "AI_BASE_URL": "https://api.groq.com/openai/v1",
    "OFFICIAL_SERVER_INVITE": "",
    "OFFICIAL_SERVER_NAME": "SHIELDX PROTECT",
    "RECENT_EVENTS": [],
}

SERVER_DEFAULT = {
    # ===== BASIC =====
    "BOT_NAME": "SHIELDX PROTECT",
    "PREFIX": "!",
    "PREFIX_MODE": "prefix",
    "OWNER_ID": 0,
    "CO_OWNERS": [],
    "BOT_NAME_PROTECT": True,

    # ===== ADMIN SYSTEM =====
    "ADMIN_USERS": [],
    "ADMIN_ROLES": [],

    # ===== CHANNELS =====
    "WELCOME_CHANNEL_ID": 0,
    "GOODBYE_CHANNEL_ID": 0,
    "LOG_CHANNEL_ID": 0,
    "SECURITY_LOG_CHANNEL_ID": 0,
    "SECURITY_LOGS": True,
    "BOT_REQUEST_LOG_CHANNEL_ID": 0,
    "VERIFICATION_CHANNEL_ID": 0,
    "TICKET_CATEGORY_ID": 0,
    "TICKET_LOG_CHANNEL_ID": 0,
    "TICKET_CHANNEL_ID": 0,

    # ===== ROLES =====
    "TICKET_SUPPORT_ROLE_ID": 0,
    "VERIFIED_ROLE_ID": 0,
    "UNVERIFIED_ROLE_ID": 0,
    "VERIFIED_TAG": "",
    "INTRO_NAME": "",
    "NICK_PREFIX": "",

    # ===== TICKET SYSTEM =====
    "TICKET_MANAGERS": [],
    "TICKET_MANAGER_ROLES": [],
    "TICKET_MESSAGE": "",
    "TICKETS": {},
    "TICKET_COUNTER": 0,

    # ===== MODERATOR SYSTEM =====
    "MODERATOR_USERS": [],
    "MODERATOR_ROLES": [],
    "WARNER_USERS": [],
    "WARNER_ROLES": [],

    # ===== WHITELIST =====
    "WHITELIST_USERS": [],
    "WHITELIST_ROLES": [],
    "MODULE_WHITELIST": {},
    "WHITELIST_BOTS": [],
    "BOT_ADDER_ROLES": [],

    # ===== AUTO REACT =====
    "AUTO_REACT_USERS": {},
    "AUTO_REACT_WORDS": {},

    # ===== CUSTOM MENTIONS =====
    "CUSTOM_MENTIONS": {},

    # ===== HONEYPOT =====
    "HONEYPOT_CHANNELS": {},

    # ===== BLACKLIST =====
    "BLACKLIST_WORDS": [],

    # ===== WELCOME / GOODBYE =====
    "GIF_WELCOME": "https://media.tenor.com/9RQWrO5nNW0AAAAC/welcome-anime.gif",
    "GIF_GOODBYE": "https://media.tenor.com/vL7kr3xKzNoAAAAC/goodbye-bye.gif",
    "WELCOME_ENABLED": True,
    "WELCOME_DM": True,
    "GOODBYE_ENABLED": True,
    "WELCOME_MESSAGE": "",
    "GOODBYE_MESSAGE": "",

    # ===== WARN SYSTEM =====
    "WARN_TIMEOUT_MINUTES": 30,
    "WARN_LIMIT": 4,

    # ===== VERIFY WEBSITE =====
    "VERIFY_WEB_PORT": 8080,
    "VERIFY_BASE_URL": "",
    "VERIFY_TOKEN_TTL": 600,

    # ===== ANTI-RAID =====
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

    # ===== SECURITY TOGGLES =====
    "ANTI_LINK": True,
    "ANTI_SPAM": True,
    "ANTI_RAID": True,
    "ANTI_NUKE": True,
    "ANTI_INVITE": True,
    "ANTI_MENTION": True,
    "ANTI_BOT": True,

    # ===== AI =====
    "AUTO_REPLY": True,
    "AI_CHAT": True,

    # ===== MUSIC =====
    "MUSIC_24_7": False,
    "MUSIC_24_7_VC": 0,

    # ===== LOCK =====
    "LOCKED_CHANNELS": [],

    # ===== SPAM CONFIG =====
    "SPAM_LIMIT": 4,
    "SPAM_WINDOW": 5,

    # ===== PENDING =====
    "PENDING_BOTS": {},

    # ===== GIVEAWAYS =====
    "GIVEAWAYS": {},
    "GIVEAWAY_EMOJI": "",
    "GIVEAWAY_STICKER": 0,

    # ===== ANALYTICS =====
    "COMMAND_COUNTERS": {},

    # ===== WALLPAPER =====
    "WALLPAPERS": {},
}


class DataStore:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.data = {"global": dict(GLOBAL_DEFAULT), "guilds": {}}
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if "guilds" in loaded:
                    if "global" in loaded:
                        self.data["global"].update(loaded["global"])
                    self.data["guilds"] = loaded["guilds"]
                else:
                    self.data["global"] = {k: v for k, v in loaded.items() if k in GLOBAL_DEFAULT}
                for k, v in GLOBAL_DEFAULT.items():
                    self.data["global"].setdefault(k, v)
                print(f"Data loaded: {self.path}")
            except Exception as e:
                print(f"Data load error: {e}")
        else:
            self.save()
            print(f"New data file created: {self.path}")

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Data save error: {e}")

    def _ensure_guild(self, guild_id):
        gid = str(guild_id)
        if gid not in self.data["guilds"]:
            self.data["guilds"][gid] = dict(SERVER_DEFAULT)
            self.save()
        else:
            for k, v in SERVER_DEFAULT.items():
                if k not in self.data["guilds"][gid]:
                    self.data["guilds"][gid][k] = v

    def get(self, key, guild_id=None, default=None):
        if guild_id is not None:
            self._ensure_guild(guild_id)
            gid = str(guild_id)
            if key in self.data["guilds"][gid]:
                return self.data["guilds"][gid][key]
        if key in self.data["global"]:
            return self.data["global"][key]
        if key in SERVER_DEFAULT:
            return SERVER_DEFAULT[key]
        return default

    def set(self, key, value, guild_id=None):
        if guild_id is not None:
            self._ensure_guild(guild_id)
            gid = str(guild_id)
            self.data["guilds"][gid][key] = value
        else:
            self.data["global"][key] = value
        self.save()

    def append_list(self, key, value, guild_id=None):
        lst = self.get(key, guild_id=guild_id) or []
        if not isinstance(lst, list):
            lst = []
        if value not in lst:
            lst.append(value)
            self.set(key, lst, guild_id=guild_id)
        return lst

    def remove_list(self, key, value, guild_id=None):
        lst = self.get(key, guild_id=guild_id) or []
        if not isinstance(lst, list):
            return []
        if value in lst:
            lst.remove(value)
            self.set(key, lst, guild_id=guild_id)
        return lst


store = DataStore()