import traceback

import discord
from discord import app_commands
from discord.ext import commands

import guild_config
from version import VERSION


@app_commands.guild_only()
class Config(commands.GroupCog, group_name="config", group_description="Configura el bot en este servidor"):
    """Solo slash: así Discord muestra el selector de canales.

    No usa default_permissions porque Discord ocultaría los comandos al owner del bot
    en los servidores donde no es administrador; el permiso se comprueba aquí.
    """

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return interaction.permissions.administrator or await self.bot.is_owner(interaction.user)

    async def cog_app_command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.CheckFailure):
            msg = "No tienes permiso para usar este comando ❌"
        else:
            traceback.print_exception(error)
            msg = "Ha ocurrido un error inesperado al ejecutar el comando."
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="ver", description="Muestra la configuración de este servidor")
    async def show(self, interaction: discord.Interaction):
        birthday = guild_config.get_birthday_channel(interaction.guild_id)
        updates = guild_config.get_updates_channel(interaction.guild_id)
        gifs = guild_config.get_gif_channels(interaction.guild_id)
        embed = discord.Embed(title="⚙️ Configuración del servidor", color=discord.Color.yellow())
        embed.add_field(
            name="🎂 Avisos de cumpleaños",
            value=f"<#{birthday}>" if birthday else "Desactivados",
            inline=False,
        )
        embed.add_field(
            name="🚀 Avisos de actualizaciones",
            value=f"<#{updates}>" if updates else "Desactivados",
            inline=False,
        )
        # Un campo de embed admite 1024 caracteres: unos 40 canales
        shown = ", ".join(f"<#{c}>" for c in sorted(gifs)[:40])
        embed.add_field(
            name=f"🚫 Canales con filtro de GIFs ({len(gifs)})",
            value=shown or "Ninguno",
            inline=False,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="cumples", description="Elige el canal de avisos de cumpleaños")
    @app_commands.describe(canal="Canal de los avisos. Déjalo vacío para desactivarlos")
    async def birthdays(self, interaction: discord.Interaction, canal: discord.TextChannel | None = None):
        if canal is None:
            guild_config.set_birthday_channel(interaction.guild_id, None)
            msg = "Avisos de cumpleaños desactivados."
        else:
            perms = canal.permissions_for(interaction.guild.me)
            if not (perms.view_channel and perms.send_messages):
                msg = f"No tengo permiso para escribir en {canal.mention}. No he cambiado nada ❌"
            else:
                guild_config.set_birthday_channel(interaction.guild_id, canal.id)
                msg = f"Los cumpleaños se anunciarán en {canal.mention} ✅"
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="novedades", description="Elige el canal donde aviso de mis actualizaciones")
    @app_commands.describe(canal="Canal de los avisos. Déjalo vacío para desactivarlos")
    async def updates(self, interaction: discord.Interaction, canal: discord.TextChannel | None = None):
        if canal is None:
            guild_config.set_updates_channel(interaction.guild_id, None)
            msg = "Avisos de actualizaciones desactivados."
        else:
            perms = canal.permissions_for(interaction.guild.me)
            if not (perms.view_channel and perms.send_messages):
                msg = f"No tengo permiso para escribir en {canal.mention}. No he cambiado nada ❌"
            else:
                guild_config.set_updates_channel(interaction.guild_id, canal.id)
                # La versión actual no es novedad: se avisará a partir de la siguiente
                guild_config.set_announced_version(interaction.guild_id, VERSION)
                msg = f"Avisaré de mis actualizaciones en {canal.mention} ✅ (versión actual: {VERSION})"
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="gifs_activar", description="Activa el filtro de GIFs en un canal")
    @app_commands.describe(canal="Canal donde borrar los GIFs bloqueados")
    async def gifs_on(self, interaction: discord.Interaction, canal: discord.TextChannel):
        perms = canal.permissions_for(interaction.guild.me)
        if not (perms.view_channel and perms.manage_messages):
            msg = f"Necesito ver {canal.mention} y poder gestionar mensajes en él. No he cambiado nada ❌"
        else:
            guild_config.add_gif_channel(interaction.guild_id, canal.id)
            msg = f"Filtro de GIFs activado en {canal.mention} ✅"
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="gifs_desactivar", description="Desactiva el filtro de GIFs en un canal")
    @app_commands.describe(canal="Canal donde dejar de filtrar")
    async def gifs_off(self, interaction: discord.Interaction, canal: discord.TextChannel):
        guild_config.remove_gif_channel(interaction.guild_id, canal.id)
        await interaction.response.send_message(f"Filtro de GIFs desactivado en {canal.mention}.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Config(bot))
