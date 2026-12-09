"""Límite de tasa para las corridas: sin límite (pruebas) o ventana fija por minuto en Redis."""
from __future__ import annotations

import asyncio
import time


class NoopLimiter:
    async def acquire(self) -> None:
        return None


class RedisWindowLimiter:
    """Ventana fija por minuto: INCR sobre `{key}:{minuto}`; si se pasa, duerme hasta el minuto siguiente."""

    def __init__(self, redis, per_minute: int, *, key: str = "rl:runs", clock=time.time, sleep=asyncio.sleep):
        self._redis = redis
        self._per_minute = per_minute
        self._key = key
        self._clock = clock
        self._sleep = sleep

    async def acquire(self) -> None:
        while True:
            k = f"{self._key}:{int(self._clock() // 60)}"
            n = await self._redis.incr(k)
            await self._redis.expire(k, 120)
            if n <= self._per_minute:
                return
            await self._sleep(60 - self._clock() % 60)
