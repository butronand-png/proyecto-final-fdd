from app.limiter import NoopLimiter, RedisWindowLimiter


class FakeRedis:
    def __init__(self): self.d = {}
    async def incr(self, k): self.d[k] = self.d.get(k, 0) + 1; return self.d[k]
    async def expire(self, k, s): pass


async def test_window_limiter_sleeps_when_full():
    t = [120.0]; slept = []
    async def sleep(s): slept.append(s); t[0] += s
    lim = RedisWindowLimiter(FakeRedis(), 2, clock=lambda: t[0], sleep=sleep)
    for _ in range(3):
        await lim.acquire()
    assert len(slept) == 1 and 59 < slept[0] <= 61


async def test_window_limiter_uses_minute_key_and_120s_expiry():
    calls = []

    class Spy(FakeRedis):
        async def incr(self, k): calls.append(("incr", k)); return await super().incr(k)
        async def expire(self, k, s): calls.append(("expire", k, s))

    lim = RedisWindowLimiter(Spy(), 5, key="rl:x", clock=lambda: 185.0, sleep=None)
    await lim.acquire()
    assert calls == [("incr", "rl:x:3"), ("expire", "rl:x:3", 120)]


async def test_noop_limiter_never_blocks():
    await NoopLimiter().acquire()
