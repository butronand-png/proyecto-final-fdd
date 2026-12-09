"""Cliente falso de Anthropic para pruebas: nunca toca la red."""
from types import SimpleNamespace

B = SimpleNamespace


def fake_message(content, stop, inp=1000, out=200, searches=0):
    return B(
        content=content,
        stop_reason=stop,
        container=None,
        usage=B(
            input_tokens=inp,
            output_tokens=out,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            server_tool_use=B(web_search_requests=searches),
        ),
    )


class FakeMessages:
    def __init__(self, replies):
        self._replies = list(replies)
        self.calls: list[dict] = []

    async def create(self, **kw):
        # Copia de lo enviado en este momento: la lista de mensajes crece después.
        snap = dict(kw)
        if "messages" in snap:
            snap["messages"] = list(snap["messages"])
        self.calls.append(snap)
        if not self._replies:
            raise AssertionError("no more fake replies")
        reply = self._replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def fake_client(replies):
    return B(messages=FakeMessages(replies))
