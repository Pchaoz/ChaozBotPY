"""Configuración global del bot, leída del .env.

Lo que depende de cada servidor (canales, etc.) NO va aquí: está en guild_config.py.
"""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from decouple import config

DISCORD_TOKEN = config("DISCORD_TOKEN")
DATABASE_URL = config("DATABASE_URL")
DATABASE_KEY = config("DATABASE_KEY")

# Si no se define, discord.py usa como owner al dueño de la aplicación en Discord.
_owner = config("OWNER_ID", default="").strip()
OWNER_ID = int(_owner) if _owner else None

BOT_AVATAR = config("BOTAVATAR", default="")
OWNER_AVATAR = config(
    "MYDISCORDAVATAR",
    default="https://cdn.discordapp.com/avatars/690680552629469184/a_cb2b335c021d301da0cb883fe38b3eb4.gif",
)

DATA_DIR = Path(config("DATA_DIR", default=str(Path(__file__).resolve().parent.parent / "data")))

# Canales del .env antiguo. Solo se usan para rellenar la configuración inicial
# de los servidores a los que pertenecen; después manda /config.
LEGACY_GIF_CHANNELS = [
    int(ch) for ch in config("GIF_FILTER_CHANNELS", default="").split(",") if ch.strip()
]
_birthday = config("BIRTHDAY_CHANNEL_ID", default="").strip()
LEGACY_BIRTHDAY_CHANNEL = int(_birthday) if _birthday else None


def _load_tz():
    tzname = config("TIMEZONE", default="Europe/Madrid")
    try:
        return ZoneInfo(tzname)
    except ZoneInfoNotFoundError:
        print(f"[WARN] No se encontró la zona horaria '{tzname}'. Usando la del sistema.")
        return datetime.now().astimezone().tzinfo or timezone.utc


TZ = _load_tz()


def now_local() -> datetime:
    return datetime.now(TZ)
