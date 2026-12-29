# ==================================================
# BOT CONTROL API
# ==================================================

import time
from functools import wraps

from flask import Flask, request, jsonify
from flask_cors import CORS

from data_store import store

API_SECRET = "ashu-ultra-secret-2026-x"
API_PORT = 5001

app = Flask(__name__)
CORS(app)

BOT = None
BOT_START_TIME = time.time()


def require_secret(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        data = request.get_json(silent=True) or {}
        secret = data.get("secret") or request.headers.get("X-API-Secret")
        if secret != API_SECRET:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "online" if BOT and BOT.is_ready() else "starting"})


@app.route("/api/stats", methods=["POST"])
@require_secret
def stats():
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    total_guilds = len(BOT.guilds)
    total_users = sum(g.member_count or 0 for g in BOT.guilds)
    total_channels = sum(len(g.channels) for g in BOT.guilds)
    total_roles = sum(len(g.roles) for g in BOT.guilds)
    cmd_usage = {}
    for g in BOT.guilds:
        guild_cmd = store.get("COMMAND_COUNTERS", guild_id=g.id) or {}
        for cmd, count in guild_cmd.items():
            cmd_usage[cmd] = cmd_usage.get(cmd, 0) + count
    return jsonify({
        "total_guilds": total_guilds,
        "total_users": total_users,
        "total_channels": total_channels,
        "total_roles": total_roles,
        "total_commands_used": sum(cmd_usage.values()),
        "uptime_seconds": int(time.time() - BOT_START_TIME),
        "command_usage": cmd_usage,
    })


@app.route("/api/servers", methods=["POST"])
@require_secret
def servers():
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    data = []
    for g in BOT.guilds:
        try:
            data.append({
                "id": g.id,
                "name": g.name,
                "member_count": g.member_count or 0,
                "channels": len(g.channels),
                "roles": len(g.roles),
                "owner_id": g.owner_id,
                "owner_name": str(g.owner) if g.owner else "Unknown",
                "icon": g.icon.url if g.icon else "",
                "created_at": int(g.created_at.timestamp()),
                "joined_at": int(g.me.joined_at.timestamp()) if g.me.joined_at else 0,
                "bot_nickname": g.me.nick or g.me.name,
            })
        except Exception:
            pass
    data.sort(key=lambda x: x["member_count"], reverse=True)
    return jsonify({"guilds": data})


@app.route("/api/server/<int:guild_id>", methods=["POST"])
@require_secret
def server_detail(guild_id):
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    g = BOT.get_guild(guild_id)
    if not g:
        return jsonify({"error": "Server not found"}), 404
    channels = []
    for ch in g.channels:
        channels.append({
            "id": ch.id,
            "name": ch.name,
            "type": str(ch.type),
            "category": ch.category.name if ch.category else None,
        })
    roles = []
    for r in sorted(g.roles, key=lambda x: x.position, reverse=True):
        if r.name == "@everyone":
            continue
        roles.append({
            "id": r.id,
            "name": r.name,
            "color": str(r.color),
            "members": len(r.members),
            "position": r.position,
        })
    members = []
    for m in list(g.members)[:200]:
        members.append({
            "id": m.id,
            "name": str(m),
            "display_name": m.display_name,
            "bot": m.bot,
            "joined_at": int(m.joined_at.timestamp()) if m.joined_at else 0,
            "avatar": m.display_avatar.url,
        })
    return jsonify({
        "guild": {
            "id": g.id,
            "name": g.name,
            "member_count": g.member_count or 0,
            "owner_id": g.owner_id,
            "owner_name": str(g.owner) if g.owner else "Unknown",
            "icon": g.icon.url if g.icon else "",
            "created_at": int(g.created_at.timestamp()),
        },
        "channels": channels,
        "roles": roles,
        "members": members,
    })


ALLOWED_CONFIG_KEYS = {
    "BOT_NAME": str, "PREFIX": str,
    "WELCOME_CHANNEL_ID": int, "GOODBYE_CHANNEL_ID": int,
    "LOG_CHANNEL_ID": int, "SECURITY_LOG_CHANNEL_ID": int,
    "VERIFICATION_CHANNEL_ID": int, "TICKET_CATEGORY_ID": int,
    "TICKET_LOG_CHANNEL_ID": int, "TICKET_SUPPORT_ROLE_ID": int,
    "VERIFIED_ROLE_ID": int, "UNVERIFIED_ROLE_ID": int,
    "VERIFIED_TAG": str, "INTRO_NAME": str,
    "WELCOME_ENABLED": bool, "WELCOME_DM": bool, "GOODBYE_ENABLED": bool,
    "WELCOME_MESSAGE": str, "GOODBYE_MESSAGE": str,
    "GIF_WELCOME": str, "GIF_GOODBYE": str,
    "ANTI_LINK": bool, "ANTI_SPAM": bool, "ANTI_RAID": bool,
    "ANTI_NUKE": bool, "ANTI_INVITE": bool, "ANTI_MENTION": bool,
    "ANTI_BOT": bool, "AI_CHAT": bool, "BOT_NAME_PROTECT": bool,
}


@app.route("/api/guild/<int:guild_id>/config", methods=["POST"])
@require_secret
def get_config(guild_id):
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    g = BOT.get_guild(guild_id)
    if not g:
        return jsonify({"error": "Server not found"}), 404
    cfg = {}
    for key in ALLOWED_CONFIG_KEYS.keys():
        cfg[key] = store.get(key, guild_id=guild_id, default=None)
    return jsonify({"config": cfg})


@app.route("/api/guild/<int:guild_id>/config/set", methods=["POST"])
@require_secret
def set_config(guild_id):
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    data = request.get_json()
    key = data.get("key")
    value = data.get("value")
    if key not in ALLOWED_CONFIG_KEYS:
        return jsonify({"error": "Invalid key"}), 400
    try:
        expected = ALLOWED_CONFIG_KEYS[key]
        if expected is int:
            value = int(value)
        elif expected is bool:
            value = bool(value)
        elif expected is str:
            value = str(value)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    store.set(key, value, guild_id=guild_id)
    return jsonify({"status": "ok", "key": key, "value": value})


@app.route("/api/guild/<int:guild_id>/moderators", methods=["POST"])
@require_secret
def list_moderators(guild_id):
    users = store.get("MODERATOR_USERS", guild_id=guild_id) or []
    roles = store.get("MODERATOR_ROLES", guild_id=guild_id) or []
    return jsonify({"users": users, "roles": roles})


@app.route("/api/guild/<int:guild_id>/moderators/add", methods=["POST"])
@require_secret
def add_moderator(guild_id):
    data = request.get_json()
    target_id = int(data.get("id"))
    kind = data.get("kind")
    if kind == "user":
        store.append_list("MODERATOR_USERS", target_id, guild_id=guild_id)
    elif kind == "role":
        store.append_list("MODERATOR_ROLES", target_id, guild_id=guild_id)
    else:
        return jsonify({"error": "Invalid kind"}), 400
    return jsonify({"status": "ok"})


@app.route("/api/guild/<int:guild_id>/moderators/remove", methods=["POST"])
@require_secret
def remove_moderator(guild_id):
    data = request.get_json()
    target_id = int(data.get("id"))
    kind = data.get("kind")
    if kind == "user":
        store.remove_list("MODERATOR_USERS", target_id, guild_id=guild_id)
    elif kind == "role":
        store.remove_list("MODERATOR_ROLES", target_id, guild_id=guild_id)
    else:
        return jsonify({"error": "Invalid kind"}), 400
    return jsonify({"status": "ok"})


@app.route("/api/guild/<int:guild_id>/whitelist", methods=["POST"])
@require_secret
def list_whitelist(guild_id):
    users = store.get("WHITELIST_USERS", guild_id=guild_id) or []
    roles = store.get("WHITELIST_ROLES", guild_id=guild_id) or []
    return jsonify({"users": users, "roles": roles})


@app.route("/api/guild/<int:guild_id>/whitelist/add", methods=["POST"])
@require_secret
def add_whitelist(guild_id):
    data = request.get_json()
    target_id = int(data.get("id"))
    kind = data.get("kind")
    if kind == "user":
        store.append_list("WHITELIST_USERS", target_id, guild_id=guild_id)
    elif kind == "role":
        store.append_list("WHITELIST_ROLES", target_id, guild_id=guild_id)
    else:
        return jsonify({"error": "Invalid kind"}), 400
    return jsonify({"status": "ok"})


@app.route("/api/guild/<int:guild_id>/whitelist/remove", methods=["POST"])
@require_secret
def remove_whitelist(guild_id):
    data = request.get_json()
    target_id = int(data.get("id"))
    kind = data.get("kind")
    if kind == "user":
        store.remove_list("WHITELIST_USERS", target_id, guild_id=guild_id)
    elif kind == "role":
        store.remove_list("WHITELIST_ROLES", target_id, guild_id=guild_id)
    else:
        return jsonify({"error": "Invalid kind"}), 400
    return jsonify({"status": "ok"})


@app.route("/api/events", methods=["POST"])
@require_secret
def events():
    evts = store.get("RECENT_EVENTS", guild_id=None) or []
    return jsonify({"events": evts[-100:]})


@app.route("/api/bot/presence", methods=["POST"])
@require_secret
def bot_presence():
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    data = request.get_json()
    text = data.get("text", "!help | SHIELDX PROTECT")
    import asyncio
    import discord
    async def _set():
        await BOT.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=text,
            )
        )
    asyncio.run_coroutine_threadsafe(_set(), BOT.loop)
    return jsonify({"status": "ok", "presence": text})


@app.route("/api/bot/leave", methods=["POST"])
@require_secret
def bot_leave():
    if not BOT:
        return jsonify({"error": "Bot not ready"}), 503
    data = request.get_json()
    guild_id = int(data.get("guild_id"))
    g = BOT.get_guild(guild_id)
    if not g:
        return jsonify({"error": "Server not found"}), 404
    import asyncio
    async def _leave():
        try:
            await g.leave()
        except Exception:
            pass
    asyncio.run_coroutine_threadsafe(_leave(), BOT.loop)
    return jsonify({"status": "ok"})


def start_api(bot):
    global BOT
    BOT = bot
    print("=" * 50)
    print("BOT CONTROL API")
    print(f"Port: {API_PORT}")
    print("=" * 50)
    app.run(host="0.0.0.0", port=API_PORT, debug=False, use_reloader=False)