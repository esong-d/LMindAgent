import asyncio

_loop: asyncio.AbstractEventLoop | None = None


def init_loop():
    global _loop

    if _loop is None:
        _loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_loop)


def get_loop() -> asyncio.AbstractEventLoop:
    if _loop is None:
        raise RuntimeError("event loop not initialized")

    return _loop