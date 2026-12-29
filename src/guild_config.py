"""Configuración de cada servidor, guardada en un SQLite local (data/guilds.db)."""
import sqlite3

import settings

settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
_db = sqlite3.connect(settings.DATA_DIR / "guilds.db", isolation_level=None)
_db.executescript("""
    CREATE TABLE IF NOT EXISTS guilds (
        guild_id INTEGER PRIMARY KEY,
        birthday_channel_id INTEGER,
        updates_channel_id INTEGER,
        announced_version TEXT
    );
    CREATE TABLE IF NOT EXISTS gif_channels (
        guild_id INTEGER NOT NULL,
        channel_id INTEGER NOT NULL,
        PRIMARY KEY (guild_id, channel_id)
    );
""")


def exists(guild_id: int) -> bool:
    return _db.execute("SELECT 1 FROM guilds WHERE guild_id = ?", (guild_id,)).fetchone() is not None


def ensure(guild_id: int) -> None:
    _db.execute("INSERT OR IGNORE INTO guilds (guild_id) VALUES (?)", (guild_id,))


def get_birthday_channel(guild_id: int) -> int | None:
    row = _db.execute("SELECT birthday_channel_id FROM guilds WHERE guild_id = ?", (guild_id,)).fetchone()
    return row[0] if row else None


def set_birthday_channel(guild_id: int, channel_id: int | None) -> None:
    ensure(guild_id)
    _db.execute("UPDATE guilds SET birthday_channel_id = ? WHERE guild_id = ?", (channel_id, guild_id))


def get_updates_channel(guild_id: int) -> int | None:
    row = _db.execute("SELECT updates_channel_id FROM guilds WHERE guild_id = ?", (guild_id,)).fetchone()
    return row[0] if row else None


def set_updates_channel(guild_id: int, channel_id: int | None) -> None:
    ensure(guild_id)
    _db.execute("UPDATE guilds SET updates_channel_id = ? WHERE guild_id = ?", (channel_id, guild_id))


def get_announced_version(guild_id: int) -> str | None:
    row = _db.execute("SELECT announced_version FROM guilds WHERE guild_id = ?", (guild_id,)).fetchone()
    return row[0] if row else None


def set_announced_version(guild_id: int, version: str) -> None:
    ensure(guild_id)
    _db.execute("UPDATE guilds SET announced_version = ? WHERE guild_id = ?", (version, guild_id))


def get_gif_channels(guild_id: int) -> set[int]:
    return {r[0] for r in _db.execute("SELECT channel_id FROM gif_channels WHERE guild_id = ?", (guild_id,))}


def add_gif_channel(guild_id: int, channel_id: int) -> None:
    ensure(guild_id)
    _db.execute("INSERT OR IGNORE INTO gif_channels VALUES (?, ?)", (guild_id, channel_id))


def remove_gif_channel(guild_id: int, channel_id: int) -> None:
    ensure(guild_id)
    _db.execute("DELETE FROM gif_channels WHERE guild_id = ? AND channel_id = ?", (guild_id, channel_id))
