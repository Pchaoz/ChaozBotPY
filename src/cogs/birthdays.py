from datetime import date, datetime, time

import discord
from discord import app_commands
from discord.ext import commands, tasks

import database
import guild_config
import settings
from utils import send_lines

DATE_FORMAT = "%d-%m-%Y"


def parse_date(text: str) -> date:
    return datetime.strptime(text.strip(), DATE_FORMAT).date()


def birthday_in_year(born: date, year: int) -> date:
    try:
        return born.replace(year=year)
    except ValueError:  # 29 de febrero en año no bisiesto
        return date(year, 2, 28)


def load_dates(rows: list[dict]) -> list[tuple[str, date]]:
    """Convierte las filas en (nombre, nacimiento), saltando las que tengan mal la fecha."""
    result = []
    for row in rows:
        try:
            result.append((row["name"], parse_date(row["date"])))
        except ValueError:
            print(f"[CUMPLES] Fecha no válida, se ignora: {row}")
    return result


def birthdays_on(people: list[tuple[str, date]], today: date) -> list[tuple[str, int]]:
    """(nombre, edad) de quienes cumplen años ese día."""
    return [
        (name, today.year - born.year)
        for name, born in people
        if birthday_in_year(born, today.year) == today
    ]


def next_birthday_message(people: list[tuple[str, date]], today: date) -> str:
    upcoming = []
    for name, born in people:
        when = birthday_in_year(born, today.year)
        if when < today:
            when = birthday_in_year(born, today.year + 1)
        upcoming.append((when, name))
    if not upcoming:
        return "No es el cumpleaños de nadie, y no hay más cumpleaños registrados."
    when, name = min(upcoming)
    days = (when - today).days
    days_text = "mañana" if days == 1 else f"en {days} días"
    return (
        f"No es el cumpleaños de nadie, el próximo cumpleaños es de {name} "
        f"el día {when:%d-%m} ({days_text})."
    )


class Birthdays(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_load(self):
        self.update_database.start()
        self.check_birthdays.start()

    async def cog_unload(self):
        self.update_database.cancel()
        self.check_birthdays.cancel()

    # --- Comandos ---
    @commands.hybrid_command(name="addcumple", description="Añade un cumpleaños")
    @app_commands.describe(name="Nombre de la persona", date="Fecha en formato DD-MM-AAAA")
    async def add(self, ctx: commands.Context, name: str, date: str):
        try:
            born = parse_date(date)
        except ValueError:
            await ctx.send("El formato de la fecha es incorrecto. Usa DD-MM-AAAA.", ephemeral=True)
            return
        # Discord da solo 3 segundos para responder a un slash; defer() lo amplía a 15 minutos
        await ctx.defer()
        text = born.strftime(DATE_FORMAT)
        await database.add_birthday(name, text)
        await ctx.send(f"Cumpleaños de {name} agregado para el {text}.")

    @commands.hybrid_command(name="deletecumple", description="Elimina un cumpleaños")
    @app_commands.describe(name="Nombre a eliminar")
    async def delete(self, ctx: commands.Context, name: str):
        await ctx.defer()
        if await database.delete_birthday(name):
            await ctx.send(f"Cumpleaños de {name} eliminado.")
        else:
            await ctx.send(f"No hay ningún cumpleaños registrado a nombre de {name}.")

    @commands.hybrid_command(name="listcumples", description="Lista todos los cumpleaños")
    async def list_all(self, ctx: commands.Context):
        await ctx.defer()
        people = load_dates(await database.get_birthdays())
        if not people:
            await ctx.send("No hay cumpleaños registrados.")
            return
        people.sort(key=lambda p: (p[1].month, p[1].day))
        header = f"🎂 Cumples registrados (última actualización: {await database.get_last_update()}):"
        await send_lines(ctx, [header, *(f"{name} - {born.strftime(DATE_FORMAT)}" for name, born in people)])

    @commands.hybrid_command(name="cumpleshoy", description="Verifica si hoy es el cumpleaños de alguien")
    async def today(self, ctx: commands.Context):
        await ctx.defer()
        today = settings.now_local().date()
        people = load_dates(await database.get_birthdays())
        todays = birthdays_on(people, today)
        if todays:
            await send_lines(ctx, [
                "🎉 **Cumpleaños de hoy:**",
                *(f"🎂 {name} cumple {age} años" for name, age in todays),
            ])
        else:
            await ctx.send(next_birthday_message(people, today))

    @commands.command(name="reiniciarcumples")
    @commands.is_owner()
    async def restart(self, ctx: commands.Context):
        self.check_birthdays.restart()
        await ctx.send("Tarea de cumpleaños reiniciada.")

    # --- Tareas periódicas ---
    @tasks.loop(hours=5)
    async def update_database(self):
        try:
            await database.set_last_update(settings.now_local().strftime("%d-%m-%Y | %H:%M"))
        except Exception as e:
            print(f"Error al actualizar tabla: {e}")

    @tasks.loop(time=time(0, 0, tzinfo=settings.TZ))
    async def check_birthdays(self):
        await self.bot.wait_until_ready()
        today = settings.now_local().date()
        try:
            people = load_dates(await database.get_birthdays())
        except Exception as e:
            print(f"Error al comprobar cumpleaños: {e}")
            return

        messages = [
            f"@everyone Hoy es el cumple de {name}! 🎉 ({age} años)"
            for name, age in birthdays_on(people, today)
        ] or [next_birthday_message(people, today)]

        for guild in self.bot.guilds:
            channel_id = guild_config.get_birthday_channel(guild.id)
            if channel_id is None:
                continue
            channel = guild.get_channel(channel_id)
            if channel is None:
                print(f"[CUMPLES] El canal {channel_id} de '{guild.name}' ya no existe")
                continue
            try:
                for message in messages:
                    await channel.send(message, allowed_mentions=discord.AllowedMentions(everyone=True))
            except discord.HTTPException as e:  # un servidor con fallos no afecta al resto
                print(f"[CUMPLES] No se pudo avisar en '{guild.name}': {e}")


async def setup(bot: commands.Bot):
    await bot.add_cog(Birthdays(bot))
