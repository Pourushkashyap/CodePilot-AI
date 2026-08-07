import asyncio


CHUNK_SIZE = 12       # characters per chunk
STREAM_DELAY = 0.02   # 20 ms


async def stream_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    delay: float = STREAM_DELAY,
):
    """
    Stream text using Server-Sent Events (SSE).

    Instead of streaming one word at a time,
    stream small character chunks for a smoother UI.
    """

    for i in range(0, len(text), chunk_size):

        chunk = text[i:i + chunk_size]

        yield f"data: {chunk}\n\n"

        await asyncio.sleep(delay)

    yield "event: done\ndata: END\n\n"