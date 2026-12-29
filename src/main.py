import traceback

import discord
from discord.ext import commands

import guild_config
import settings
from version import REPO_URL, VERSION

EXTENSIONS = ("cogs.general", "cogs.birthdays", "cogs.gifs", "cogs.config", "cogs.admin")


class KaosBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(
            command_prefix=">",
            intents=intents,
            help_command=None,
            case_insensitive=True,  # >addCumple y >addcumple son el mismo comando
            owner_id=settings.OWNER_ID,
            activity=discord.Game(name="Usa /info o >info"),
            # Evita que alguien haga que el bot mencione a @everyone o a un rol
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False),
        )

    async def setup_hook(self):
        # Se ejecuta una sola vez al arrancar (on_ready se repite en cada reconexión)
        for extension in EXTENSIONS:
            await self.load_extension(extension)
        try:
            synced = await self.tree.sync()
            print(f"Slash commands sincronizados: {len(synced)}")
        except discord.HTTPException as e:
            print(f"Error al sincronizar slash commands: {e}")

    async def on_ready(self):
        self.import_legacy_channels()
        print(f"Bot v{VERSION} iniciado como {self.user} en {len(self.guilds)} servidores")
        await self.announce_version()

    async def announce_version(self):
        """Avisa de la versión nueva, una sola vez por servidor."""
        for guild in self.guilds:
            channel_id = guild_config.get_updates_channel(guild.id)
            if channel_id is None or guild_config.get_announced_version(guild.id) == VERSION:
                continue
            channel = guild.get_channel(channel_id)
            if channel is None:
                print(f"[VERSION] El canal {channel_id} de '{guild.name}' ya no existe")
                continue
            try:
                await channel.send(f"🚀 ¡Me he actualizado a la versión {VERSION}! Consulta más en {REPO_URL}")
                guild_config.set_announced_version(guild.id, VERSION)
            except discord.HTTPException as e:  # se reintentará en el próximo arranque
                print(f"[VERSION] No se pudo avisar en '{guild.name}': {e}")

    def import_legacy_channels(self):
        """Pasa los canales del .env a la configuración de su servidor, solo la primera vez."""
        birthday = self.get_channel(settings.LEGACY_BIRTHDAY_CHANNEL or 0)
        gif_channels = [c for c in map(self.get_channel, settings.LEGACY_GIF_CHANNELS) if c]
        pending = {
            c.guild.id for c in [birthday, *gif_channels] if c and not guild_config.exists(c.guild.id)
        }
        if birthday and birthday.guild.id in pending:
            guild_config.set_birthday_channel(birthday.guild.id, birthday.id)
            guild_config.set_updates_channel(birthday.guild.id, birthday.id)
        for channel in gif_channels:
            if channel.guild.id in pending:
                guild_config.add_gif_channel(channel.guild.id, channel.id)
        for guild_id in pending:
            print(f"[CONFIG] Canales del .env importados al servidor {guild_id}")

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError):
        """Errores de todos los comandos, tanto con prefijo como slash."""
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.NoPrivateMessage):
            msg = "Este comando solo funciona dentro de un servidor."
        elif isinstance(error, commands.CheckFailure):
            msg = "No tienes permiso para usar este comando ❌"
        elif isinstance(error, commands.UserNotFound):
            msg = "Usuario no encontrado."
        elif isinstance(error, commands.UserInputError):
            msg = f"Uso incorrecto. Formato: `>{ctx.command.qualified_name} {ctx.command.signature}`"
        else:
            traceback.print_exception(error)
            msg = "Ha ocurrido un error inesperado al ejecutar el comando."
        try:
            await ctx.send(msg, ephemeral=True)
        except discord.HTTPException as e:
            print(f"No se pudo avisar del error: {e}")


if __name__ == "__main__":
    KaosBot().run(settings.DISCORD_TOKEN)
