"""The other end of src/base/net.py, for the tests: one connection that many tasks can use at the same time."""

import asyncio
import itertools
import json

from src.base.net import LINE_LIMIT, _line


class RemoteError(Exception):
    """The server answered the question with an error; the connection still works."""


class JsonClient:
    """One connection to a `serve_json` process. Many tasks may call at the same time."""

    def __init__(self, reader, writer):
        """Use `await JsonClient.connect(port)` instead."""
        self._writer = writer
        self._numbers = itertools.count(1)
        self._waiting: dict[int, asyncio.Future] = {}
        self._open = True
        self._reading = asyncio.create_task(self._read_answers(reader))

    @classmethod
    async def connect(cls, port: int) -> "JsonClient":
        return cls(*await asyncio.open_connection("127.0.0.1", port, limit=LINE_LIMIT))

    async def call(self, op: str, **fields) -> dict:
        """Ask one question and wait for its answer, however long the server takes.

        Raises RemoteError if the server answers with an error, ConnectionError if the connection
        ends. A caller that is cancelled stops waiting; the server is not told and works on.
        """
        if "id" in fields:
            raise ValueError('"id" is used by the connection itself; choose another field name')
        if not self._open:
            raise ConnectionError("the connection is closed")
        number = next(self._numbers)
        question = _line({"op": op, **fields, "id": number})
        self._waiting[number] = asyncio.get_running_loop().create_future()
        try:
            self._writer.write(question)
            answer = await self._waiting[number]
        finally:
            del self._waiting[number]
        if "error" in answer:
            raise RemoteError(answer["error"])
        return answer

    def tell(self, op: str, **fields) -> None:
        """Send without waiting for an answer. An error, or a closed connection, goes unnoticed.

        For cleaning up where a program cannot wait: in a cancelled task, or in a callback.
        """
        if self._open:
            self._writer.write(_line({"op": op, **fields}))

    async def close(self) -> None:
        """End the connection. Calls that still wait get ConnectionError."""
        self._reading.cancel()
        await asyncio.gather(self._reading, return_exceptions=True)
        self._end()             # a task cancelled before its first step never reaches its own `finally`
        try:
            await self._writer.wait_closed()
        except OSError:
            pass                # the server was gone already

    async def _read_answers(self, reader) -> None:
        try:
            while (line := await reader.readline()).endswith(b"\n"):
                answer = json.loads(line)
                waiting = self._waiting.get(answer.pop("id", None))
                if waiting and not waiting.done():      # else: the caller gave up in the meantime
                    waiting.set_result(answer)
        except (OSError, ValueError):
            pass                # the server was killed, or did not send JSON lines
        finally:
            self._end()

    def _end(self) -> None:
        self._open = False
        for waiting in self._waiting.values():
            if not waiting.done():
                waiting.set_exception(ConnectionError("the connection ended before the answer came"))
        self._writer.close()
