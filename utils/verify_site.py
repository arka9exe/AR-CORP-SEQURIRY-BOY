# ==================================================
# WEB VERIFICATION - SHIELDX PROTECT
# ==================================================
# Serves the "I'm not a robot" verification page and
# grants the verified role after a human check.
# ==================================================

import asyncio
import html
import secrets
import time

import discord
from aiohttp import web

from data_store import store
from utils.helpers import ok_embed, send_log

DEFAULT_PORT = 8080
TOKEN_TTL = 600
MAX_ATTEMPTS = 5

_tokens = {}
_runner = None
_site = None
RUNNING_PORT = 0
LAST_ERROR = ""

DEFAULT_ICON = (
    "data:image/svg+xml;charset=utf-8,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='16' fill='%235b21b6'/%3E"
    "%3Cpath d='M32 12l14 6v11c0 9-6 16-14 19-8-3-14-10-14-19V18z' fill='%23ffffff'/%3E"
    "%3Cpath d='M25 31l5 5 10-10' fill='none' stroke='%235b21b6' stroke-width='4' "
    "stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"
)


# ==================================================
# TOKENS
# ==================================================
def _purge():
    now = time.time()
    for token in list(_tokens.keys()):
        if _tokens[token]["expires"] < now:
            _tokens.pop(token, None)


def create_token(guild_id, user_id, ttl=None):
    _purge()
    token = secrets.token_urlsafe(32)
    ttl = int(ttl or store.get("VERIFY_TOKEN_TTL", guild_id=None, default=TOKEN_TTL) or TOKEN_TTL)
    _tokens[token] = {
        "guild_id": int(guild_id),
        "user_id": int(user_id),
        "created": time.time(),
        "expires": time.time() + max(60, ttl),
        "used": False,
        "attempts": 0,
    }
    return token


def get_token(token):
    _purge()
    return _tokens.get(token)


def revoke_token(token):
    _tokens.pop(token, None)


# ==================================================
# URL HELPERS
# ==================================================
def configured_base():
    base = store.get("VERIFY_BASE_URL", guild_id=None, default="") or ""
    return str(base).strip().rstrip("/")


def is_public_base(base=None):
    base = (base if base is not None else configured_base()).lower()
    if not base:
        return False
    return "localhost" not in base and "127.0.0.1" not in base


def base_url():
    base = configured_base()
    if base:
        return base
    port = RUNNING_PORT or int(store.get("VERIFY_WEB_PORT", guild_id=None, default=DEFAULT_PORT) or DEFAULT_PORT)
    return f"http://localhost:{port}"


def verify_url(token):
    return f"{base_url()}/verify/{token}"


# ==================================================
# ROLE GRANT
# ==================================================
async def grant_verified(bot, guild_id, user_id):
    guild = bot.get_guild(int(guild_id))
    if guild is None:
        return False, "Server not found."

    member = guild.get_member(int(user_id))
    if member is None:
        try:
            member = await guild.fetch_member(int(user_id))
        except Exception:
            return False, "You are not a member of this server."

    role_id = store.get("VERIFIED_ROLE_ID", guild_id=guild.id, default=0)
    if not role_id:
        return False, "Verified role is not configured on this server."
    role = guild.get_role(int(role_id))
    if role is None:
        return False, "The verified role no longer exists."
    if guild.me is not None and role >= guild.me.top_role:
        return False, "The bot role must be above the verified role."

    if role in member.roles:
        return True, "You are already verified."

    try:
        await member.add_roles(role, reason="Verified via web captcha")
    except discord.Forbidden:
        return False, "Bot is missing the Manage Roles permission."
    except Exception as exc:
        print(f"Verify grant error: {exc!r}")
        return False, "Could not grant the verified role."

    unv_id = store.get("UNVERIFIED_ROLE_ID", guild_id=guild.id, default=0)
    if unv_id:
        unverified = guild.get_role(int(unv_id))
        if unverified and unverified in member.roles:
            try:
                await member.remove_roles(unverified, reason="Verified")
            except Exception:
                pass

    try:
        tag = store.get("VERIFIED_TAG", guild_id=guild.id, default="")
        if tag:
            current = member.nick or member.name
            if not current.startswith(tag):
                await member.edit(nick=f"{tag} {current}"[:32])
    except Exception:
        pass

    try:
        intro = store.get("INTRO_NAME", guild_id=guild.id, default="").strip()
        if intro:
            current = member.nick or member.name
            if not current.startswith(intro + " "):
                await member.edit(nick=f"{intro} {current}"[:32])
    except Exception:
        pass

    try:
        dm = ok_embed("Verified", f"You are now verified in **{guild.name}**. Enjoy the server!")
        dm.set_footer(text="SHIELDX PROTECT | Verification")
        await member.send(embed=dm)
    except Exception:
        pass

    try:
        log_embed = ok_embed(
            "Web Verification Complete",
            f"User: {member.mention} (`{member.id}`)\nMethod: I'm not a robot check",
        )
        log_embed.set_footer(text="SHIELDX PROTECT | Verification")
        await send_log(bot, guild, log_embed)
    except Exception:
        pass

    return True, "Verified"


# ==================================================
# PAGE
# ==================================================
def render_page(guild, member, token, bot_name):
    guild_name = html.escape(guild.name if guild else "Discord Server")
    user_name = html.escape(member.display_name if member else "Member")
    bot_name = html.escape(bot_name or "SHIELDX PROTECT")
    icon = getattr(getattr(guild, "icon", None), "url", None) or DEFAULT_ICON
    title = html.escape(f"Verify • {guild.name}" if guild else "Verification")

    return PAGE_TEMPLATE.replace("__TITLE__", title) \
        .replace("__BOT_NAME__", bot_name) \
        .replace("__GUILD__", guild_name) \
        .replace("__USER__", user_name) \
        .replace("__ICON__", icon) \
        .replace("__TOKEN__", token)


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{
  --bg:#070811; --card:rgba(20,20,34,.72); --line:rgba(255,255,255,.09);
  --text:#f4f2ff; --muted:#a7a3c2; --accent:#8b5cf6; --accent2:#22d3ee;
  --green:#34d399; --danger:#fb7185;
}
*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0; font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  color:var(--text); background:var(--bg); display:grid; place-items:center;
  overflow:hidden; padding:24px;
}
body:before{
  content:""; position:fixed; inset:0;
  background:
    radial-gradient(900px 500px at 15% 10%, rgba(139,92,246,.28), transparent 60%),
    radial-gradient(700px 500px at 85% 85%, rgba(34,211,238,.16), transparent 60%),
    linear-gradient(160deg,#080912 0%,#0c0b1c 55%,#070811 100%);
  z-index:-2;
}
body:after{
  content:""; position:fixed; inset:0; z-index:-1; opacity:.4;
  background-image:radial-gradient(rgba(255,255,255,.16) 1px, transparent 1px);
  background-size:34px 34px;
  mask-image:radial-gradient(circle at 50% 40%, #000 0%, transparent 75%);
}
.card{
  width:100%; max-width:440px; padding:28px 26px 24px; border-radius:24px;
  background:var(--card); border:1px solid var(--line);
  box-shadow:0 30px 80px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.05);
  backdrop-filter:blur(18px); animation:rise .5s ease both;
}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.brand{display:flex;align-items:center;gap:9px;font-size:12px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--muted);font-weight:700}
.brand svg{width:18px;height:18px}
.server{display:flex;align-items:center;gap:14px;margin:18px 0 14px}
.server img{width:54px;height:54px;border-radius:16px;object-fit:cover;
  border:1px solid var(--line); box-shadow:0 8px 24px rgba(139,92,246,.25)}
.server h1{font-size:20px;margin:0;line-height:1.2}
.server p{margin:3px 0 0;color:var(--muted);font-size:12px;letter-spacing:.08em;text-transform:uppercase}
.lead{color:var(--muted);font-size:14px;line-height:1.6;margin:0 0 16px}
.lead b{color:var(--text)}
.steps{list-style:none;padding:0;margin:0 0 20px;display:grid;gap:7px}
.steps li{display:flex;gap:9px;align-items:center;font-size:12.5px;color:var(--muted)}
.steps span{width:18px;height:18px;border-radius:50%;display:grid;place-items:center;
  background:rgba(139,92,246,.16);color:#c4b5fd;font-size:10px;font-weight:800;flex:none}
.captcha{
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:14px 16px;border-radius:14px;background:rgba(255,255,255,.045);
  border:1px solid var(--line);margin-bottom:14px;
}
.cap-left{display:flex;align-items:center;gap:13px}
.checkbox{
  width:30px;height:30px;border-radius:8px;border:2px solid #5c5878;background:rgba(0,0,0,.25);
  display:grid;place-items:center;cursor:pointer;transition:.18s;flex:none;outline:none;
}
.checkbox:hover{border-color:#8b5cf6;box-shadow:0 0 0 4px rgba(139,92,246,.12)}
.checkbox svg{width:18px;height:18px;opacity:0;transform:scale(.5);transition:.18s}
.checkbox.checked{border-color:var(--green);background:rgba(52,211,153,.12)}
.checkbox.checked svg{opacity:1;transform:none}
.cap-title{font-size:14px;font-weight:600}
.cap-sub{font-size:10.5px;color:var(--muted);letter-spacing:.05em;margin-top:2px}
.cap-badge{display:flex;align-items:center;gap:7px;text-align:center;
  font-size:8.5px;line-height:1.25;color:#8f8bad;font-weight:700;letter-spacing:.04em}
.cap-badge svg{width:24px;height:24px;opacity:.85}
.cap-badge small{font-size:8px;font-weight:600;opacity:.8}
.captcha.working .cap-badge svg{animation:spin 1s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.status{min-height:20px;font-size:12.5px;color:var(--muted);text-align:center;margin-bottom:4px}
.status.error{color:var(--danger)}
.foot{font-size:10.5px;color:#6f6a8d;text-align:center;margin-top:14px;line-height:1.6}
.success{display:none;text-align:center;padding:12px 0 4px}
.success.show{display:block;animation:rise .45s ease both}
.ring{width:72px;height:72px;margin:0 auto 14px;border-radius:50%;
  display:grid;place-items:center;background:rgba(52,211,153,.14);
  border:1px solid rgba(52,211,153,.4);box-shadow:0 0 40px rgba(52,211,153,.25)}
.ring svg{width:34px;height:34px}
.success h2{margin:0 0 6px;font-size:19px}
.success p{margin:0;color:var(--muted);font-size:13px;line-height:1.6}
.hidden{display:none !important}
</style>
</head>
<body>
<main class="card">
  <div class="brand">
    <svg viewBox="0 0 24 24" fill="none"><path d="M12 2l8 3.5v6.2c0 5.1-3.4 9.2-8 10.8-4.6-1.6-8-5.7-8-10.8V5.5L12 2z" fill="#8b5cf6"/><path d="M8.5 12l2.4 2.4 4.6-4.8" stroke="#0b0a14" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    __BOT_NAME__
  </div>

  <div class="server">
    <img src="__ICON__" alt="Server icon">
    <div>
      <h1>__GUILD__</h1>
      <p>Human verification</p>
    </div>
  </div>

  <p class="lead">Welcome, <b>__USER__</b>. Complete the check below to unlock full access to the server.</p>

  <ul class="steps">
    <li><span>1</span> Confirm you are not a robot</li>
    <li><span>2</span> Your verified role is granted instantly</li>
    <li><span>3</span> All channels unlock automatically</li>
  </ul>

  <div id="captcha" class="captcha">
    <div class="cap-left">
      <div id="box" class="checkbox" role="checkbox" aria-checked="false" tabindex="0" aria-label="I'm not a robot">
        <svg viewBox="0 0 24 24" fill="none"><path d="M4 12.5l5 5L20 6.5" stroke="#34d399" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </div>
      <div>
        <div class="cap-title">I'm not a robot</div>
        <div class="cap-sub">ShieldX Human Check</div>
      </div>
    </div>
    <div class="cap-badge">
      <svg viewBox="0 0 24 24" fill="none"><path d="M12 2l8 3.5v6.2c0 5.1-3.4 9.2-8 10.8-4.6-1.6-8-5.7-8-10.8V5.5L12 2z" stroke="#8f8bad" stroke-width="1.6"/></svg>
      <span>Protected<br><small>by ShieldX</small></span>
    </div>
  </div>

  <div id="status" class="status">Tick the box to continue.</div>

  <div id="success" class="success">
    <div class="ring">
      <svg viewBox="0 0 24 24" fill="none"><path d="M4 12.5l5 5L20 6.5" stroke="#34d399" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </div>
    <h2>You're verified</h2>
    <p>You can close this tab and return to Discord.<br>Your roles have been updated.</p>
  </div>

  <div class="foot">This check runs once and expires in 10 minutes.<br>Never share this link with anyone.</div>
</main>

<script>
(function () {
  var token = "__TOKEN__";
  var box = document.getElementById("box");
  var captcha = document.getElementById("captcha");
  var statusEl = document.getElementById("status");
  var success = document.getElementById("success");
  var busy = false;

  function setStatus(text, isError) {
    statusEl.textContent = text || "";
    statusEl.classList.toggle("error", !!isError);
  }

  async function run() {
    if (busy) return;
    busy = true;
    box.classList.add("checked");
    box.setAttribute("aria-checked", "true");
    captcha.classList.add("working");
    setStatus("Checking your browser...");

    await new Promise(function (r) { setTimeout(r, 1500); });

    try {
      var res = await fetch("/api/verify/" + encodeURIComponent(token), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ human: true, elapsed_ms: 1500 })
      });
      var data = await res.json().catch(function () { return {}; });
      if (!res.ok || !data.ok) {
        throw new Error(data.error || "Verification failed. Try again.");
      }
      captcha.classList.add("hidden");
      document.querySelector(".steps").classList.add("hidden");
      setStatus("");
      success.classList.add("show");
    } catch (err) {
      busy = false;
      box.classList.remove("checked");
      box.setAttribute("aria-checked", "false");
      captcha.classList.remove("working");
      setStatus(err.message || "Verification failed. Try again.", true);
    }
  }

  box.addEventListener("click", run);
  box.addEventListener("keydown", function (e) {
    if (e.key === " " || e.key === "Enter") { e.preventDefault(); run(); }
  });
})();
</script>
</body>
</html>
"""


# ==================================================
# COMMANDS PAGE
# ==================================================
COMMANDS_STYLE = """<style>
:root{--bg:#070811;--card:rgba(20,20,34,.72);--line:rgba(255,255,255,.09);
--text:#f4f2ff;--muted:#a7a3c2;--accent:#8b5cf6;--green:#34d399}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
color:var(--text);background:var(--bg);padding:32px 18px 60px}
body:before{content:"";position:fixed;inset:0;z-index:-2;
background:radial-gradient(900px 500px at 15% 5%,rgba(139,92,246,.24),transparent 60%),
radial-gradient(700px 500px at 85% 90%,rgba(34,211,238,.14),transparent 60%),
linear-gradient(160deg,#080912 0%,#0c0b1c 55%,#070811 100%)}
main{width:100%;max-width:1040px;margin:0 auto}
header{background:var(--card);border:1px solid var(--line);border-radius:22px;
padding:26px 26px 22px;box-shadow:0 30px 80px rgba(0,0,0,.45);backdrop-filter:blur(16px)}
.brand{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);font-weight:800}
h1{margin:8px 0 6px;font-size:clamp(24px,4vw,34px);letter-spacing:-.02em}
.meta{color:var(--muted);font-size:13px;margin:0 0 18px}
.meta b{color:var(--green)}
.links{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:18px}
.links a{color:var(--text);text-decoration:none;border:1px solid var(--line);
background:rgba(139,92,246,.14);padding:9px 14px;border-radius:11px;font-size:13px;font-weight:600}
.links a:hover{background:rgba(139,92,246,.28)}
input{width:100%;padding:12px 15px;border-radius:12px;border:1px solid var(--line);
background:rgba(0,0,0,.28);color:var(--text);font-size:14px;outline:none}
input:focus{border-color:var(--accent);box-shadow:0 0 0 4px rgba(139,92,246,.14)}
.cat{margin-top:22px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 20px}
.cat h2{margin:0 0 12px;font-size:13px;text-transform:uppercase;letter-spacing:.14em;color:#c4b5fd}
.cat ul{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.cat li{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.05)}
.cat li:last-child{border-bottom:0}
code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:13px;
background:rgba(139,92,246,.16);border:1px solid rgba(139,92,246,.25);
color:#ddd6fe;padding:3px 7px;border-radius:7px;white-space:pre-wrap}
.alias{font-size:11px;color:var(--muted)}
.cat span{color:var(--muted);font-size:12.5px;line-height:1.5;margin-left:auto;text-align:right;max-width:60%}
.empty{display:none;color:var(--muted);text-align:center;margin-top:30px}
.foot{color:#6f6a8d;font-size:11px;text-align:center;margin-top:28px;line-height:1.7}
@media(max-width:640px){.cat span{margin-left:0;text-align:left;max-width:100%}}
</style>"""

INDEX_STYLE = """<style>
:root{--bg:#070811;--text:#f4f2ff;--muted:#a7a3c2;--line:rgba(255,255,255,.09)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;
font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--text);background:var(--bg)}
body:before{content:"";position:fixed;inset:0;z-index:-1;
background:radial-gradient(900px 500px at 15% 10%,rgba(139,92,246,.28),transparent 60%),
radial-gradient(700px 500px at 85% 85%,rgba(34,211,238,.16),transparent 60%),
linear-gradient(160deg,#080912 0%,#0c0b1c 55%,#070811 100%)}
.card{width:100%;max-width:470px;background:rgba(20,20,34,.72);border:1px solid var(--line);
border-radius:24px;padding:32px 28px;box-shadow:0 30px 80px rgba(0,0,0,.5);backdrop-filter:blur(18px)}
.brand{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);font-weight:800}
h1{margin:10px 0 8px;font-size:26px;letter-spacing:-.02em}
p{color:var(--muted);font-size:14px;line-height:1.65;margin:0 0 20px}
a.btn{display:block;text-align:center;text-decoration:none;color:#fff;font-weight:700;font-size:14px;
background:linear-gradient(135deg,#8b5cf6,#6d28d9);padding:13px 16px;border-radius:12px;margin-top:10px}
a.ghost{background:rgba(255,255,255,.06);border:1px solid var(--line)}
.badge{display:inline-flex;align-items:center;gap:7px;font-size:11px;color:#34d399;margin-bottom:14px}
.dot{width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 12px #34d399}
.foot{font-size:10.5px;color:#6f6a8d;text-align:center;margin-top:18px}
</style>"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SHIELDX PROTECT</title>__STYLE__</head>
<body><main class="card">
<div class="brand">SHIELDX PROTECT</div>
<div class="badge"><span class="dot"></span>Website online</div>
<h1>Security &amp; Verification</h1>
<p>Human verification and the full command list are served from this built-in website. No third-party hosting needed.</p>
<a class="btn" href="/commands">Open Command List</a>
<a class="btn ghost" href="/health">Website Status (JSON)</a>
<div class="foot">Verification links are single-use and expire in 10 minutes.</div>
</main></body></html>"""


def render_commands_page(bot):
    sections = {}
    total = 0

    for command in bot.walk_commands():
        cog = command.cog_name or "General"
        usage = f"!{command.qualified_name}"
        if command.signature:
            usage += f" {command.signature}"
        help_text = (command.short_doc or "").strip()
        sections.setdefault(cog, []).append({
            "usage": usage,
            "help": help_text,
            "aliases": [str(alias) for alias in command.aliases],
        })
        total += 1

    parts = [
        "<!DOCTYPE html>",
        "<html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
        "<title>SHIELDX PROTECT - Commands</title>",
        COMMANDS_STYLE,
        "</head><body><main>",
        "<header class=\"\">",
        "<div class=\"brand\">SHIELDX PROTECT</div>",
        "<h1>Command List</h1>",
        f"<p class=\"meta\"><b>{total}</b> commands in <b>{len(sections)}</b> categories. "
        "Default prefix <code>!</code>; mention and no-prefix mode also work.</p>",
        "<div class=\"links\"><a href=\"/\">Home</a><a href=\"/health\">Status</a></div>",
        "<input id=\"search\" type=\"search\" placeholder=\"Search commands, aliases or categories...\" autocomplete=\"off\">",
        "</header>",
    ]

    for cog in sorted(sections, key=str.lower):
        entries = sorted(sections[cog], key=lambda item: item["usage"].lower())
        parts.append(f"<section class=\"cat\"><h2>{html.escape(cog)}</h2><ul>")
        for entry in entries:
            aliases = ""
            if entry["aliases"]:
                aliases = f"<span class=\"alias\">aliases: {html.escape(', '.join(entry['aliases']))}</span>"
            help_html = f"<span>{html.escape(entry['help'])}</span>" if entry["help"] else ""
            search_blob = " ".join(
                [cog, entry["usage"], entry["help"]] + entry["aliases"]
            ).lower()
            parts.append(
                f"<li data-search=\"{html.escape(search_blob, quote=True)}\">"
                f"<code>{html.escape(entry['usage'])}</code>{aliases}{help_html}</li>"
            )
        parts.append("</ul></section>")

    parts.extend([
        "<p class=\"empty\" id=\"empty\">No commands match your search.</p>",
        "<p class=\"foot\">Some commands are owner or admin only. "
        "Verification: <a href=\"/\" style=\"color:#c4b5fd\">home</a>.</p>",
        "<script>",
        "(function(){var input=document.getElementById('search');var empty=document.getElementById('empty');",
        "function apply(){var q=(input.value||'').toLowerCase().trim();var any=false;",
        "document.querySelectorAll('section.cat').forEach(function(section){var shown=0;",
        "section.querySelectorAll('li[data-search]').forEach(function(li){",
        "var hit=!q||li.getAttribute('data-search').indexOf(q)!==-1;li.style.display=hit?'':'none';if(hit)shown++;});",
        "section.style.display=shown?'':'none';if(shown)any=true;});empty.style.display=any?'none':'block';}",
        "input.addEventListener('input',apply);})();",
        "</script>",
        "</main></body></html>",
    ])
    return "".join(parts)


# ==================================================
# HTTP HANDLERS
# ==================================================
def create_app(bot):
    app = web.Application()
    app["bot"] = bot

    app.router.add_get("/", _index)
    app.router.add_get("/health", _health)
    app.router.add_get("/commands", _commands)
    app.router.add_get("/verify/{token}", _page)
    app.router.add_post("/api/verify/{token}", _complete)

    return app


async def _index(request):
    return web.Response(
        text=INDEX_TEMPLATE.replace("__STYLE__", INDEX_STYLE),
        content_type="text/html",
        headers={"Cache-Control": "no-store"},
    )


async def _commands(request):
    bot = request.app["bot"]
    return web.Response(
        text=render_commands_page(bot),
        content_type="text/html",
        headers={"Cache-Control": "no-store"},
    )


async def _health(request):
    return web.json_response({"ok": True, "port": RUNNING_PORT, "base": base_url()})


async def _page(request):
    token = request.match_info.get("token", "")
    data = get_token(token)
    if data is None:
        return web.Response(
            text="<h1 style='font-family:sans-serif'>This verification link is invalid or expired.</h1>"
                 "<p style='font-family:sans-serif'>Go back to Discord and click Verify again.</p>",
            content_type="text/html",
            status=410,
        )
    if data["used"]:
        return web.Response(
            text="<h1 style='font-family:sans-serif'>This link was already used.</h1>"
                 "<p style='font-family:sans-serif'>Return to Discord - you should already be verified.</p>",
            content_type="text/html",
            status=409,
        )

    bot = request.app["bot"]
    guild = bot.get_guild(data["guild_id"])
    member = guild.get_member(data["user_id"]) if guild else None
    bot_name = store.get("BOT_NAME", guild_id=data["guild_id"], default="SHIELDX PROTECT")

    return web.Response(
        text=render_page(guild, member, token, bot_name),
        content_type="text/html",
        headers={"Cache-Control": "no-store"},
    )


async def _complete(request):
    token = request.match_info.get("token", "")
    data = get_token(token)
    if data is None:
        return web.json_response({"ok": False, "error": "This link is invalid or expired."}, status=410)
    if data["used"]:
        return web.json_response({"ok": False, "error": "This link was already used."}, status=409)

    data["attempts"] += 1
    if data["attempts"] > MAX_ATTEMPTS:
        revoke_token(token)
        return web.json_response({"ok": False, "error": "Too many attempts. Start again from Discord."}, status=429)

    try:
        payload = await request.json()
    except Exception:
        payload = {}

    if not payload.get("human"):
        return web.json_response({"ok": False, "error": "Complete the human check first."}, status=400)
    try:
        elapsed = int(payload.get("elapsed_ms", 0))
    except (TypeError, ValueError):
        elapsed = 0
    if elapsed < 1200:
        return web.json_response({"ok": False, "error": "Check completed too fast. Try again."}, status=400)

    data["used"] = True

    bot = request.app["bot"]
    ok, message = await grant_verified(bot, data["guild_id"], data["user_id"])
    if not ok:
        data["used"] = False
        return web.json_response({"ok": False, "error": message}, status=400)

    return web.json_response({"ok": True, "message": message})


# ==================================================
# SERVER LIFECYCLE
# ==================================================
async def start_site(bot, port=None):
    global _runner, _site, RUNNING_PORT, LAST_ERROR

    port = int(port or store.get("VERIFY_WEB_PORT", guild_id=None, default=DEFAULT_PORT) or DEFAULT_PORT)

    if _runner is not None:
        RUNNING_PORT = _runner_port()
        if RUNNING_PORT == port:
            return True

    await stop_site()

    try:
        _runner = web.AppRunner(create_app(bot))
        await _runner.setup()
        _site = web.TCPSite(_runner, "0.0.0.0", port)
        await _site.start()
        RUNNING_PORT = port
        LAST_ERROR = ""
        print(f"Verification website: http://0.0.0.0:{port} (public URL: {base_url()})")
        return True
    except Exception as exc:
        LAST_ERROR = f"{exc!r}"
        RUNNING_PORT = 0
        _runner = None
        _site = None
        print(f"Verification website failed to start: {exc!r}")
        return False


def _runner_port():
    try:
        server = _site._server
        return server.sockets[0].getsockname()[1]
    except Exception:
        return RUNNING_PORT


async def stop_site():
    global _runner, _site, RUNNING_PORT
    if _runner is not None:
        try:
            await _runner.cleanup()
        except Exception:
            pass
    _runner = None
    _site = None
    RUNNING_PORT = 0


async def restart_site(bot, port):
    await stop_site()
    return await start_site(bot, port)


def site_running():
    return _runner is not None and RUNNING_PORT > 0
