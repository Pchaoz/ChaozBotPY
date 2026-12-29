import discord
from discord.ext import commands

import settings
from version import REPO_URL, VERSION


class General(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(name="hola", description="Te saluda el bot")
    async def hola(self, ctx: commands.Context):
        await ctx.send(f"Holiwis {ctx.author.mention}")

    @commands.hybrid_command(name="info", description="Muestra información del bot")
    async def info(self, ctx: commands.Context):
        embed = discord.Embed(
            title="Lista de comandos",
            url=REPO_URL,
            description="Los comandos con `/` también funcionan con el prefijo `>`, salvo `/config`",
            color=discord.Color.yellow(),
        )
        embed.set_thumbnail(url=settings.BOT_AVATAR or self.bot.user.display_avatar.url)
        embed.add_field(name="🎂 Cumpleaños", value=(
            "`/addcumple <nombre> <DD-MM-AAAA>` → Añade un cumpleaños\n"
            "`/deletecumple <nombre>` → Elimina un cumpleaños\n"
            "`/listcumples` → Lista todos los cumpleaños registrados\n"
            "`/cumpleshoy` → Muestra si hoy es el cumple de alguien"
        ), inline=False)
        embed.add_field(name="🚫 GIFs (solo admins)", value=(
            "`/filtrargif <gif>` → Bloquea un GIF\n"
            "`/quitargif <gif>` → Desbloquea un GIF\n"
            "`/listargifs` → Lista los GIFs bloqueados"
        ), inline=False)
        embed.add_field(name="⚙️ Configuración del servidor (solo admins)", value=(
            "`/config ver` → Muestra la configuración actual\n"
            "`/config cumples [canal]` → Canal de avisos (sin canal: los desactiva)\n"
            "`/config novedades [canal]` → Canal donde aviso de mis actualizaciones\n"
            "`/config gifs_activar <canal>` → Filtra GIFs en un canal\n"
            "`/config gifs_desactivar <canal>` → Deja de filtrarlos"
        ), inline=False)
        embed.add_field(name="🛠️ Administración (solo Owner)", value=(
            "`>banporid <id> [motivo]` → Banear usuario por ID\n"
            "`>unbanporid <id>` → Desbanear usuario por ID\n"
            "`>resetSlash` → Vuelve a sincronizar los slash commands\n"
            "`>reiniciarCumples` → Reinicia la tarea de cumpleaños"
        ), inline=False)
        embed.add_field(name="🤑 Otros", value=(
            "`/hola` → El bot te saluda\n"
            "`/info` → Muestra este mensaje de ayuda"
        ), inline=False)
        embed.set_footer(text=f"KaosBot v{VERSION} · Creado por Pchaozz", icon_url=settings.OWNER_AVATAR)
        await ctx.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(General(bot))
