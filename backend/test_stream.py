import asyncio

from services.streaming import stream_text


async def main():
    async for chunk in stream_text(
        "Hello this is CodePilot streaming."
    ):
        print(chunk)


asyncio.run(main())