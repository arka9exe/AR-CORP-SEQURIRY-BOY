import discord
from discord.ext import commands

TAG = "𝐀𝐑 "

class AutoTag(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return
        try:
            new_nick = f"{TAG}{member.display_name}"[:32]
            await member.edit(nick=new_nick, reason="Auto Name Tag")
        except Exception as e:
            print(f"AutoTag error: {e}")

    @commands.command(name="tagall")
    @commands.has_permissions(administrator=True)
    async def tag_all_members(self, ctx):
        count = 0
        for member in ctx.guild.members:
            if member.bot or member.id == ctx.guild.owner_id:
                continue
            if not member.display_name.startswith(TAG.strip()):
                try:
                    new_nick = f"{TAG}{member.display_name}"[:32]
                    await member.edit(nick=new_nick)
                    count += 1
                except Exception:
                    pass
        await ctx.send(f"Added `{TAG.strip()}` tag to **{count}** members!")

async def setup(bot):
    await bot.add_cog(AutoTag(bot))
