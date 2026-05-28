"""Context managers: contextmanager, asynccontextmanager, ExitStack, timer, transaction."""
from __future__ import annotations
import asyncio
import time
import sqlite3
from contextlib import (
    contextmanager,
    asynccontextmanager,
    ExitStack,
    suppress,
    contextmanager,
)
from dataclasses import dataclass, field
from typing import Generator, AsyncGenerator


# ---------------------------------------------------------------------------
# Class-based context manager
# ---------------------------------------------------------------------------

class ManagedFile:
    def __init__(self, path: str, mode: str = "r"):
        self._path = path
        self._mode = mode
        self._file = None

    def __enter__(self):
        self._file = open(self._path, self._mode)
        return self._file

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._file:
            self._file.close()
        # Return False to propagate exceptions, True to suppress
        return False


# ---------------------------------------------------------------------------
# Generator-based context manager
# ---------------------------------------------------------------------------

@contextmanager
def timer(label: str = "") -> Generator[None, None, None]:
    """Measure execution time of a block."""
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        print(f"[timer] {label}: {elapsed:.4f}s")


@contextmanager
def temporary_directory() -> Generator[str, None, None]:
    """Create a temp dir and clean it up on exit."""
    import tempfile, shutil
    tmpdir = tempfile.mkdtemp()
    try:
        yield tmpdir
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ---------------------------------------------------------------------------
# Transaction context manager
# ---------------------------------------------------------------------------

@contextmanager
def transaction(conn: sqlite3.Connection) -> Generator[sqlite3.Cursor, None, None]:
    """Run code in a DB transaction; rollback on exception, commit on success."""
    cursor = conn.cursor()
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise


# ---------------------------------------------------------------------------
# Async context manager
# ---------------------------------------------------------------------------

@asynccontextmanager
async def async_timer(label: str = "") -> AsyncGenerator[None, None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        print(f"[async_timer] {label}: {elapsed:.4f}s")


@asynccontextmanager
async def managed_connection(url: str):
    """Simulate async DB connection lifecycle."""
    print(f"[conn] Connecting to {url}")
    conn = {"url": url, "open": True}
    try:
        yield conn
    finally:
        conn["open"] = False
        print(f"[conn] Closed {url}")


# ---------------------------------------------------------------------------
# ExitStack — dynamic context management
# ---------------------------------------------------------------------------

def process_multiple_files(paths: list[str]) -> list[str]:
    """Open an arbitrary number of files using ExitStack."""
    lines = []
    with ExitStack() as stack:
        files = [stack.enter_context(open(p)) for p in paths]
        for f in files:
            lines.extend(f.readlines())
    return lines


def conditional_context(use_timer: bool, label: str = "block"):
    """Conditionally enter a context manager."""
    with ExitStack() as stack:
        if use_timer:
            stack.enter_context(timer(label))
        # ... do work here ...
        time.sleep(0.01)


# ---------------------------------------------------------------------------
# suppress — silence specific exceptions
# ---------------------------------------------------------------------------

def safe_divide(a: float, b: float) -> float | None:
    with suppress(ZeroDivisionError):
        return a / b
    return None


# ---------------------------------------------------------------------------
# Reentrant context manager
# ---------------------------------------------------------------------------

@dataclass
class ReentrantLock:
    _count: int = field(default=0, init=False)

    def __enter__(self):
        self._count += 1
        return self

    def __exit__(self, *args):
        self._count -= 1
        return False

    @property
    def locked(self) -> bool:
        return self._count > 0


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Timer
    with timer("sleep"):
        time.sleep(0.05)

    # Suppress
    result = safe_divide(10, 0)
    print(f"\n10 / 0 = {result}")  # None

    # Reentrant lock
    lock = ReentrantLock()
    with lock:
        print(f"\nLock count (outer): {lock._count}")
        with lock:
            print(f"Lock count (inner): {lock._count}")
        print(f"Lock count (after inner): {lock._count}")

    # Conditional context
    conditional_context(use_timer=True, label="conditional")

    # Async
    async def demo_async():
        async with async_timer("async-block"):
            await asyncio.sleep(0.02)

        async with managed_connection("postgresql://localhost/db") as conn:
            print(f"Connection open: {conn['open']}")

    asyncio.run(demo_async())
