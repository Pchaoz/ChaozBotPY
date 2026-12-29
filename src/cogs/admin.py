import discord
from discord.ext import commands


class Admin(commands.Cog):
    """Comandos del owner. Solo con prefijo, para que funcionen aunque fallen los slash."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_check(self, ctx: commands.Context) -> bool:
        return await self.bot.is_owner(ctx.author)

    @commands.command(name="resetslash")
    @commands.guild_only()
    async def reset_slash(self, ctx: commands.Context):
        # Borra copias propias de este servidor (salen duplicadas) y registra las globales
        self.bot.tree.clear_commands(guild=ctx.guild)
        await self.bot.tree.sync(guild=ctx.guild)
        synced = await self.bot.tree.sync()
        await ctx.send(f"Slash commands sincronizados: {len(synced)}. Si no los ves, reinicia Discord.")

    @commands.command(name="banporid")
    @commands.guild_only()
    async def ban(self, ctx: commands.Context, user: discord.User, *, reason: str = "No se especificó motivo."):
        try:
            await ctx.guild.ban(user, reason=reason)
            await ctx.send(f"Usuario `{user.id}` baneado. Motivo: {reason}")
        except discord.Forbidden:
            await ctx.send("No tengo permisos suficientes para banear.")

    @commands.command(name="unbanporid")
    @commands.guild_only()
    async def unban(self, ctx: commands.Context, user: discord.User):
        try:
            await ctx.guild.unban(user)
            await ctx.send(f"Usuario `{user}` desbaneado.")
        except discord.NotFound:
            await ctx.send("Ese usuario no está baneado.")
        except discord.Forbidden:
            await ctx.send("No tengo permisos para desbanear.")


async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))
