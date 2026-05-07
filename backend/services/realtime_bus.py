"""
Lightweight in-process pub/sub for WebSocket fanout.

Channels are string keys. Subscribers register an asyncio.Queue and pull
messages from it. Publishers from sync code use publish_sync, which schedules
the broadcast on the event loop in a thread-safe way.
"""
from __future__ import annotations

import asyncio
from typing import Any, Dict, Set


_subscribers: Dict[str, Set[asyncio.Queue]] = {}
_loop: asyncio.AbstractEventLoop | None = None


def bind_loop(loop: asyncio.AbstractEventLoop) -> None:
    """Called once during FastAPI startup so sync publishers can find the loop."""
    global _loop
    _loop = loop


def subscribe(channel: str) -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue(maxsize=128)
    _subscribers.setdefault(channel, set()).add(queue)
    return queue


def unsubscribe(channel: str, queue: asyncio.Queue) -> None:
    if channel in _subscribers:
        _subscribers[channel].discard(queue)


async def publish(channel: str, payload: Any) -> None:
    """Async publish — used from inside the event loop."""
    queues = list(_subscribers.get(channel, ()))
    for queue in queues:
        if queue.full():
            try:
                queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
        try:
            queue.put_nowait(payload)
        except asyncio.QueueFull:
            pass


def publish_sync(channel: str, payload: Any) -> None:
    """Sync-safe publish — used from regular def functions like log_action."""
    if _loop is None or _loop.is_closed():
        return
    asyncio.run_coroutine_threadsafe(publish(channel, payload), _loop)
