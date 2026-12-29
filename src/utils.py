from discord.ext import commands

MAX_MESSAGE = 2000  # límite de Discord


async def send_lines(ctx: commands.Context, lines: list[str], **kwargs) -> None:
    """Envía las líneas en tantos mensajes como haga falta para no pasar el límite."""
    chunk = ""
    for line in lines:
        line = line[:MAX_MESSAGE]
        if chunk and len(chunk) + 1 + len(line) > MAX_MESSAGE:
            await ctx.send(chunk, **kwargs)
            chunk = line
        else:
            chunk = f"{chunk}\n{line}" if chunk else line
    if chunk:
        await ctx.send(chunk, **kwargs)
