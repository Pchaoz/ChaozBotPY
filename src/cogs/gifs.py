import re

import discord
from discord import app_commands
from discord.ext import commands

import database
import guild_config
from utils import send_lines


def extraer_nombre_gif(url: str) -> str | None:
    match = re.search(r'([\w-]+\.(?:gif|webp))', url, re.IGNORECASE)
    return match.group(1) if match else None


def es_url_gif(url: str) -> bool:
    """
    Detecta si una URL corresponde a un GIF, incluyendo:
    - Enlaces directos .gif
    - WEBP animados servidos como gifs (tweet_video de Twitter/X,
      fxtwitter, vxtwitter, etc.)
    - Enlaces reenviados a través del proxy de imagenes de Discord
      (images-ext-*.discordapp.net / media.discordapp.net), que
      incluyen la URL original en texto plano dentro del propio link.
    """
    url = url.lower()
    return ".gif" in url or (".webp" in url and ("animated=true" in url or "tweet_video" in url))


def gifs_en_mensaje(message: discord.Message) -> set[str]:
    """Nombres de todos los GIFs del mensaje: adjuntos, enlaces y embeds."""
    nombres = {a.filename for a in message.attachments if a.filename.lower().endswith(".gif")}
    urls = re.findall(r'https?://\S+', message.content)
    for embed in message.embeds:
        urls += [embed.url, embed.thumbnail.url, embed.video.url]
    nombres |= {extraer_nombre_gif(url) for url in urls if url and es_url_gif(url)}
    nombres.discard(None)
    return nombres


def normalizar(gif: str) -> str:
    """Si pasan un enlace completo, se queda con el nombre, que es lo que se compara."""
    gif = gif.strip()
    if gif.lower().startswith(("http://", "https://")):
        return extraer_nombre_gif(gif) or gif
    return gif


def admin_or_owner():
    async def predicate(ctx: commands.Context) -> bool:
        return ctx.permissions.administrator or await ctx.bot.is_owner(ctx.author)
    return commands.check(predicate)


class Gifs(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.blacklist: set[str] = set()

    @commands.Cog.listener()
    async def on_ready(self):
        try:
            self.blacklist = set(await database.get_gif_blacklist())
            print(f"[GIF] Blacklist cargada: {len(self.blacklist)} elementos")
        except Exception as e:
            print(f"[GIF] Error cargando blacklist: {e}")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or message.guild is None:
            return
        bloqueados = gifs_en_mensaje(message) & self.blacklist
        if not bloqueados or message.channel.id not in guild_config.get_gif_channels(message.guild.id):
            return
        try:
            await message.delete()
            print(f"[GIF BLOQUEADO] {', '.join(bloqueados)}")
        except discord.HTTPException as e:
            print(f"[GIF ERROR] {e}")

    @commands.hybrid_command(name="filtrargif", description="Añade un GIF a la lista negra")
    @app_commands.describe(gif="Nombre del archivo (ejemplo.gif) o enlace al GIF")
    @app_commands.default_permissions(administrator=True)
    @commands.guild_only()
    @admin_or_owner()
    async def add(self, ctx: commands.Context, *, gif: str):
        gif = normalizar(gif)
        if gif in self.blacklist:
            await ctx.send("Ese GIF ya está en la blacklist ⚠️", ephemeral=True)
            return
        await ctx.defer()
        await database.add_gif(gif)
        self.blacklist.add(gif)
        await ctx.send("GIF añadido a la blacklist 🚫")

    @commands.hybrid_command(name="quitargif", description="Elimina un GIF de la lista negra")
    @app_commands.describe(gif="Nombre del archivo (ejemplo.gif) o enlace al GIF")
    @app_commands.default_permissions(administrator=True)
    @commands.guild_only()
    @admin_or_owner()
    async def remove(self, ctx: commands.Context, *, gif: str):
        # Puede haber enlaces completos guardados de antes: primero se busca tal cual
        gif = gif.strip()
        if gif not in self.blacklist:
            gif = normalizar(gif)
        if gif not in self.blacklist:
            await ctx.send("Ese GIF no está en la blacklist ⚠️", ephemeral=True)
            return
        await ctx.defer()
        await database.delete_gif(gif)
        self.blacklist.discard(gif)
        await ctx.send("GIF eliminado de la blacklist ✅")

    @commands.hybrid_command(name="listargifs", description="Muestra los GIFs bloqueados")
    @app_commands.default_permissions(administrator=True)
    @commands.guild_only()
    @admin_or_owner()
    async def list_all(self, ctx: commands.Context):
        if not self.blacklist:
            await ctx.send("La blacklist está vacía 📭")
            return
        await send_lines(ctx, ["🚫 **GIFs bloqueados:**", *(f"- {gif}" for gif in sorted(self.blacklist))])


async def setup(bot: commands.Bot):
    await bot.add_cog(Gifs(bot))
