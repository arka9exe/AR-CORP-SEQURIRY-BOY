import discord
from discord.ext import commands

BLOCKED_EMOJIS = {"😂", "🤣", "🖕"}

class BlockReact(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.user_id == self.bot.user.id:
            return
        if str(payload.emoji) in BLOCKED_EMOJIS:
            guild = self.bot.get_guild(payload.guild_id)
            if not guild:
                return
            channel = guild.get_channel(payload.channel_id)
            if not channel:
                return
            try:
                message = await channel.fetch_message(payload.message_id)
                member = guild.get_member(payload.user_id) or discord.Object(id=payload.user_id)
                await message.remove_reaction(payload.emoji, member)
            except Exception:
                pass

async def setup(bot):
    await bot.add_cog(BlockReact(bot))
