"""Acceso a los datos (cumpleaños y blacklist de GIFs).

Es el único fichero que conoce Supabase: para cambiar a una base de datos local
basta con reescribir estas funciones manteniendo sus nombres.
"""
import asyncio

from supabase import create_client

import settings

_client = create_client(settings.DATABASE_URL, settings.DATABASE_KEY)
_lock = asyncio.Lock()


async def _run(query) -> list[dict]:
    # El cliente es síncrono: en un hilo aparte no congela el bot mientras espera.
    async with _lock:
        return (await asyncio.to_thread(query.execute)).data


# --- Cumpleaños ---
async def get_birthdays() -> list[dict]:
    return await _run(_client.table("birthdays").select("*"))


async def add_birthday(name: str, date: str) -> None:
    await _run(_client.table("birthdays").insert({"name": name, "date": date}))


async def delete_birthday(name: str) -> int:
    """Devuelve cuántos registros se han borrado."""
    return len(await _run(_client.table("birthdays").delete().eq("name", name)))


# --- Blacklist de GIFs ---
async def get_gif_blacklist() -> list[str]:
    return [row["gif_value"].strip() for row in await _run(_client.table("gif_blacklist").select("*"))]


async def add_gif(value: str) -> None:
    await _run(_client.table("gif_blacklist").insert({"gif_value": value}))


async def delete_gif(value: str) -> None:
    await _run(_client.table("gif_blacklist").delete().eq("gif_value", value))


# --- Registro de última actualización ---
async def get_last_update() -> str:
    rows = await _run(_client.table("table_updates").select("last_update").eq("id", 1))
    return rows[0]["last_update"] if rows else "Desconocido"


async def set_last_update(value: str) -> None:
    await _run(_client.table("table_updates").update({"last_update": value}).eq("id", 1))
