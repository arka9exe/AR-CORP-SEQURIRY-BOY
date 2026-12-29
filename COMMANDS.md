# SHIELDX PROTECT - Full Command List

Generated from the bot's live command tree on 2026-11-09.
Total commands: **153** (top-level: 128)

Default prefix: `!`
The bot also responds to a mention and works with no prefix when `!prefix none` is set.

## AIChat

- `!aichat [mode]` - !aichat          → Toggle AI ON/OFF
- `!aikey [key]`
- `!aimodel [model]`
- `!clearai`

## AntiCaps

- `!anticaps` - Toggle anti-caps protection.
- `!anticaps action [mode]`
- `!anticaps minlen [value]`
- `!anticaps percent [value]`
- `!anticaps status`

## AntiNuke

- `!antinuke` (aliases: an) - Open the antinuke control panel.
- `!antinuke disable`
- `!antinuke enable`
- `!antinuke log [channel]`
- `!antinuke module [module] [state]`
- `!antinuke modules`
- `!antinuke punishment [mode]`
- `!antinuke reset`
- `!antinuke status`
- `!antinuke threshold [value]`
- `!antinuke window [seconds]`
- `!botguard` - Scan every bot for dangerous permissions.
- `!botguard scan`
- `!botguard strip`

## AntiRaid

- `!raidconfig [setting] [value]`
- `!raidmode [action=status]` (aliases: raid)

## AutoResponder

- `!multireact [target] [emojis]`
- `!react [action] [args]`

## AutoServer

- `!servers`
- `!setofficialname [name]`
- `!setofficialserver [invite]` (aliases: setofficial)

## Blacklist

- `!blacklist [action] [word]`

## BotProtect

- `!botnamefix` (aliases: fixbotname)
- `!botnameprotect` (aliases: bnp)
- `!botnamestatus` (aliases: bns)

## CustomMention

- `!setmention [target] [message]` (aliases: custommention)

## Extra

- `!announce <channel> <message>`
- `!avatar [member]` (aliases: av)
- `!botinfo`
- `!embed <title> <description>`
- `!say <text>`
- `!serverinfo`
- `!userinfo [member]` (aliases: whois)

## General

- `!ping`

## Giveaway

- `!gdelete [message_id]` (aliases: giveawaydelete)
- `!gemoji [emoji]` (aliases: giveawayemoji, giftemoji) - Set the black/white gift emoji used on giveaways.
- `!gend [message_id]` (aliases: giveawayend)
- `!glist` (aliases: giveawaylist)
- `!greroll [message_id]` (aliases: giveawayreroll)
- `!gstart [duration] [winners] [prize]` (aliases: giveawaystart, gcreate)
- `!gsticker [sticker]` (aliases: giveawaysticker, giftsticker) - Choose a sticker sent with every new giveaway.

## Help

- `!help [query]` (aliases: h, commands)

## Honeypot

- `!trapchannel [channel]`
- `!traplist`
- `!untrap`

## Moderation

- `!addrole <member> <role>`
- `!addwarner [target]` (aliases: warneradd, warner)
- `!ban <member> [reason=No reason]`
- `!banlist` (aliases: bans)
- `!clear [amount=10]` (aliases: purge)
- `!clearwarns <member>` (aliases: resetwarns)
- `!delwarn <member> <warning_id>` (aliases: removewarn)
- `!kick <member> [reason=No reason]`
- `!lock`
- `!removerole <member> <role>`
- `!removewarner [target]` (aliases: warnerremove)
- `!setnick <member> [new_nick]`
- `!slowmode [seconds=0]` (aliases: slow)
- `!timeout <member> [duration=10m] [reason=No reason]` (aliases: mute, tempmute)
- `!unban <user_id>`
- `!unlock`
- `!untimeout <member>` (aliases: unmute)
- `!warn <member> [reason=No reason]`
- `!warnconfig [setting] [value]`
- `!warners`
- `!warnings <member>` (aliases: warns)

## MultiName

- `!alias [action] [word] [member]`
- `!ignoremention [action_or_user] [member]`

## Music

- `!24-7` (aliases: 247, stay, alwayson)
- `!247status` (aliases: staystatus)
- `!join`
- `!leave` (aliases: disconnect, stop247)
- `!nowplaying` (aliases: np)
- `!pause`
- `!play [query]` (aliases: p)
- `!queue` (aliases: q)
- `!resume`
- `!skip` (aliases: s)
- `!stop`
- `!volume <vol>` (aliases: vol)

## SecurityLogs

- `!securitylogs [action=status]` (aliases: seclogs, securitylog) - Automatic security logs channel.

## ServerAssets

- `!emoji [name]` (aliases: addemoji)
- `!sticker [name]` (aliases: addsticker)

## ServerLock

- `!serverlocked` (aliases: fulllock, lockall)
- `!serverunlock` (aliases: fullunlock, unlockall)

## Setup

- `!admin [action] [target]` (aliases: botadmin)
- `!antibot`
- `!antieveryone` (aliases: antieveryoneping)
- `!antiinvite`
- `!antilink`
- `!antimention`
- `!antiraid`
- `!antiroleping` (aliases: antirolepings)
- `!antispam`
- `!botadder [action] [member]`
- `!botname [new_name]`
- `!moderator [action] [target]` (aliases: mod)
- `!prefix [new_prefix]`
- `!serversetup`
- `!setgoodbye <channel>`
- `!setlogs <channel>`
- `!setrole <role_type> <role>`
- `!setsecurity <channel>`
- `!setwelcome <channel>`
- `!showall`
- `!status`

## Ticket

- `!closeticket` (aliases: ct)
- `!resetticketmessage` (aliases: resettmsg)
- `!setticketcategory <category>`
- `!setticketlog <channel>`
- `!setticketmessage [message]` (aliases: ticketmessage, tmsg)
- `!setticketsupport <role>`
- `!ticketmanager [action] [target]` (aliases: tmanager, tm) - !ticketmanager add @user
- `!ticketpanel [channel]` (aliases: ticketsetup)
- `!tickets`

## Verification

- `!introname [name]`
- `!unverify <member>`
- `!verifypanel [channel]` (aliases: sendverifypanel, verifybutton) - Send the Verify panel to a channel.
- `!verifysetup` - Open the interactive verify setup menu.
- `!verifytag [tag]`
- `!verifyweb` (aliases: verifysite) - Show the verification website status.
- `!verifyweb port [port]`
- `!verifyweb restart`
- `!verifyweb status`
- `!verifyweb url [url]` (aliases: seturl, link)
- `!website` (aliases: site, web) - Built-in website: command list + verification.

## Wallpaper

- `!wallpaper [query]` (aliases: wp, wall)
- `!wallpaperquick [query]` (aliases: wpq) - Quick wallpaper — same as !wallpaper but no menu

## Welcome

- `!resetgoodbyegif`
- `!resetgoodbyemessage` (aliases: resetgoodbyemsg)
- `!resetwelcomegif`
- `!resetwelcomemessage` (aliases: resetwelcomemsg)
- `!setgoodbyegif` (aliases: setleftgif)
- `!setgoodbyemessage [message]` (aliases: goodbyemessage, goodbyemsg)
- `!setwelcomegif`
- `!setwelcomemessage [message]` (aliases: welcomemessage, welcomemsg)
- `!testgoodbye`
- `!testwelcome`

## Whitelist

- `!whitelist` (aliases: wl)
- `!whitelist add [module] [target]`
- `!whitelist clear [module]`
- `!whitelist list`
- `!whitelist modules`
- `!whitelist remove [module] [target]` (aliases: del)
