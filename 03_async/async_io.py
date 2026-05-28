"""
async_io.py — Async I/O patterns.

Topics covered:
1. aiofiles              — non-blocking file reads/writes
2. asyncio streams API   — raw TCP via asyncio.open_connection()
3. Async generators      — async def + yield
4. Async iterators       — __aiter__ / __anext__
5. Async context managers — __aenter__ / __aexit__ and @asynccontextmanager
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import tempfile
import time
from typing import AsyncGenerator, AsyncIterator


# =========================================================================== #
#  1. aiofiles — non-blocking file I/O                                         #
# =========================================================================== #

async def demo_aiofiles() -> None:
    print("\n--- aiofiles (async file I/O) ---")

    try:
        import aiofiles  # pip install aiofiles
    except ImportError:
        print("  aiofiles not installed. Showing pattern with asyncio.to_thread instead.")
        await demo_file_io_fallback()
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "async_demo.txt")

        # Write a file asynchronously
        async with aiofiles.open(path, "w") as f:
            for i in range(5):
                await f.write(f"Line {i}: async file write\n")
        print(f"  Wrote 5 lines to {path}")

        # Read the whole file
        async with aiofiles.open(path, "r") as f:
            content = await f.read()
        print(f"  Read back ({len(content)} bytes): {content[:40]!r}...")

        # Read line by line
        async with aiofiles.open(path, "r") as f:
            lines = await f.readlines()
        print(f"  Read {len(lines)} lines")

        # Concurrent file operations
        paths = [os.path.join(tmpdir, f"file_{i}.txt") for i in range(3)]

        async def write_file(p: str, data: str) -> None:
            async with aiofiles.open(p, "w") as f:
                await f.write(data)

        await asyncio.gather(*[write_file(p, f"content of {p}\n") for p in paths])
        print(f"  Wrote {len(paths)} files concurrently")

        # Read them back concurrently
        async def read_file(p: str) -> str:
            async with aiofiles.open(p, "r") as f:
                return await f.read()

        contents = await asyncio.gather(*[read_file(p) for p in paths])
        print(f"  Read back {len(contents)} files: {[c[:20].strip() for c in contents]}")


async def demo_file_io_fallback() -> None:
    """Async file I/O using asyncio.to_thread (wraps blocking calls)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "fallback.txt")

        def write_sync(p: str, data: str) -> None:
            with open(p, "w") as f:
                f.write(data)

        def read_sync(p: str) -> str:
            with open(p, "r") as f:
                return f.read()

        await asyncio.to_thread(write_sync, path, "hello from asyncio.to_thread\n")
        content = await asyncio.to_thread(read_sync, path)
        print(f"  to_thread read: {content.strip()!r}")


# =========================================================================== #
#  2. asyncio Streams API — raw TCP                                            #
# =========================================================================== #

async def run_echo_server(host: str, port: int) -> asyncio.AbstractServer:
    """Minimal echo server using asyncio streams."""

    async def handle_client(
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        addr = writer.get_extra_info("peername")
        while True:
            data = await reader.read(1024)
            if not data:
                break
            writer.write(data)          # echo back
            await writer.drain()        # flush the write buffer

        writer.close()
        await writer.wait_closed()

    server = await asyncio.start_server(handle_client, host, port)
    return server


async def demo_streams() -> None:
    print("\n--- asyncio Streams (TCP) ---")

    host, port = "127.0.0.1", 18080

    # Start the echo server
    server = await run_echo_server(host, port)
    async with server:
        # Connect as a client
        reader, writer = await asyncio.open_connection(host, port)
        print(f"  Connected to {host}:{port}")

        messages = [b"Hello, async TCP!", b"Second message", b"Done"]
        for msg in messages:
            writer.write(msg)
            await writer.drain()
            echo = await reader.read(1024)
            print(f"  Sent: {msg!r}  →  Echo: {echo!r}")

        writer.close()
        await writer.wait_closed()
        print("  Connection closed")


# =========================================================================== #
#  3. Async Generators                                                         #
# =========================================================================== #

async def async_counter(start: int, stop: int, delay: float = 0.01) -> AsyncGenerator[int, None]:
    """
    Async generator: yields integers from start to stop with a delay.

    Use `async for` to consume, or `anext()` for manual iteration.
    """
    for i in range(start, stop):
        await asyncio.sleep(delay)
        yield i


async def async_chunks(data: list, size: int, delay: float = 0.01) -> AsyncGenerator[list, None]:
    """Yield successive chunks of `size` from `data`, simulating async reads."""
    for i in range(0, len(data), size):
        await asyncio.sleep(delay)
        yield data[i : i + size]


async def async_fibonacci(n: int) -> AsyncGenerator[int, None]:
    """Async Fibonacci generator — each step has simulated async latency."""
    a, b = 0, 1
    for _ in range(n):
        await asyncio.sleep(0)  # yield control each iteration
        yield a
        a, b = b, a + b


async def demo_async_generators() -> None:
    print("\n--- Async Generators ---")

    # Consume with async for
    nums = [n async for n in async_counter(0, 5)]
    print(f"  async_counter(0, 5): {nums}")

    # Async generator expression
    squares = [x * x async for x in async_counter(1, 6)]
    print(f"  Squares (async gen expr): {squares}")

    # Filter in async comprehension
    evens = [x async for x in async_counter(0, 10) if x % 2 == 0]
    print(f"  Even async_counter(0,10): {evens}")

    # Chunking
    data = list(range(10))
    chunks = [chunk async for chunk in async_chunks(data, 3)]
    print(f"  async_chunks({data}, 3): {chunks}")

    # Fibonacci
    fibs = [n async for n in async_fibonacci(8)]
    print(f"  async_fibonacci(8): {fibs}")

    # Manual iteration with anext()
    gen = async_counter(10, 15)
    first = await gen.__anext__()
    second = await anext(gen)     # anext() built-in (Python 3.10+)
    print(f"  Manual anext(): {first}, {second}")


# =========================================================================== #
#  4. Async Iterators                                                          #
# =========================================================================== #

class AsyncRange:
    """
    Async iterator equivalent of range().

    Implements the async iterator protocol:
    - __aiter__: returns self (the iterator)
    - __anext__: returns the next value or raises StopAsyncIteration
    """

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        self.current = start
        self.stop = stop
        self.step = step

    def __aiter__(self) -> "AsyncRange":
        return self

    async def __anext__(self) -> int:
        if self.current >= self.stop:
            raise StopAsyncIteration
        value = self.current
        self.current += self.step
        await asyncio.sleep(0)   # simulate async operation
        return value


class AsyncFileReader:
    """
    Async iterator that reads a file line by line.
    Demonstrates a real-world async iterator use case.
    """

    def __init__(self, path: str) -> None:
        self._path = path
        self._lines: list[str] = []
        self._index = 0

    async def _load(self) -> None:
        content = await asyncio.to_thread(open(self._path).read)
        self._lines = content.splitlines()

    def __aiter__(self) -> "AsyncFileReader":
        return self

    async def __anext__(self) -> str:
        if self._index == 0:
            await self._load()
        if self._index >= len(self._lines):
            raise StopAsyncIteration
        line = self._lines[self._index]
        self._index += 1
        return line


async def demo_async_iterators() -> None:
    print("\n--- Async Iterators ---")

    # AsyncRange
    values = [x async for x in AsyncRange(0, 8, 2)]
    print(f"  AsyncRange(0, 8, 2): {values}")

    async for x in AsyncRange(1, 4):
        print(f"  AsyncRange item: {x}")

    # AsyncFileReader
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("first line\nsecond line\nthird line\n")
        fname = f.name

    try:
        lines = [line async for line in AsyncFileReader(fname)]
        print(f"  AsyncFileReader: {lines}")
    finally:
        os.unlink(fname)


# =========================================================================== #
#  5. Async Context Managers                                                   #
# =========================================================================== #

class AsyncTimer:
    """
    Async context manager that measures elapsed time.

    Implements __aenter__ / __aexit__ — the async equivalent of
    __enter__ / __exit__ used with the `async with` statement.
    """

    def __init__(self, label: str) -> None:
        self.label = label
        self._start: float = 0.0
        self.elapsed: float = 0.0

    async def __aenter__(self) -> "AsyncTimer":
        """Called on entry to `async with`.  Can do async setup here."""
        self._start = time.perf_counter()
        print(f"  [{self.label}] timer started")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> bool:
        """Called on exit from `async with`.  Can do async cleanup here."""
        self.elapsed = time.perf_counter() - self._start
        print(f"  [{self.label}] elapsed: {self.elapsed:.3f}s")
        return False  # don't suppress exceptions


class AsyncConnectionPool:
    """
    Simulated async connection pool — demonstrates acquire/release pattern.
    """

    def __init__(self, size: int) -> None:
        self._semaphore = asyncio.Semaphore(size)
        self._connections: list[dict] = []

    async def __aenter__(self) -> dict:
        await self._semaphore.acquire()
        conn = {"id": id(self), "status": "open"}
        self._connections.append(conn)
        return conn

    async def __aexit__(self, *args) -> None:
        if self._connections:
            conn = self._connections.pop()
            conn["status"] = "closed"
        self._semaphore.release()


@contextlib.asynccontextmanager
async def managed_resource(name: str) -> AsyncGenerator[dict, None]:
    """
    Async context manager created with @asynccontextmanager.

    Everything before `yield` is __aenter__; everything after is __aexit__.
    The yielded value becomes the `as` target.
    """
    resource = {"name": name, "status": "acquiring"}
    print(f"  [managed] acquiring {name!r}")
    await asyncio.sleep(0.01)   # simulate async setup
    resource["status"] = "ready"

    try:
        yield resource
    except Exception as e:
        resource["status"] = f"error: {e}"
        print(f"  [managed] {name!r} error: {e}")
        raise
    finally:
        resource["status"] = "released"
        await asyncio.sleep(0.005)   # simulate async teardown
        print(f"  [managed] released {name!r}")


async def demo_async_context_managers() -> None:
    print("\n--- Async Context Managers ---")

    # Class-based async CM
    async with AsyncTimer("fetch-simulation"):
        await asyncio.sleep(0.1)

    # @asynccontextmanager decorator
    async with managed_resource("database-connection") as res:
        print(f"  Resource ready: {res}")
        await asyncio.sleep(0.02)

    # Nesting async context managers
    async with AsyncTimer("nested") as timer:
        async with managed_resource("cache") as cache:
            async with managed_resource("db") as db:
                await asyncio.sleep(0.05)
                print(f"  Nested resources: {cache['name']}, {db['name']}")
    print(f"  Total nested time: {timer.elapsed:.3f}s")

    # Exception handling inside async with
    try:
        async with managed_resource("failing-resource") as res:
            raise ValueError("simulated failure")
    except ValueError:
        print("  Exception propagated correctly")

    # Connection pool
    pool = AsyncConnectionPool(size=2)
    async def use_connection(n: int) -> None:
        async with pool as conn:
            print(f"  Worker {n} got connection {conn['id']}")
            await asyncio.sleep(0.03)

    await asyncio.gather(use_connection(1), use_connection(2), use_connection(3))


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

async def main() -> None:
    print("=" * 55)
    print("Async I/O Demos")
    print("=" * 55)

    await demo_aiofiles()
    await demo_streams()
    await demo_async_generators()
    await demo_async_iterators()
    await demo_async_context_managers()


if __name__ == "__main__":
    asyncio.run(main())
