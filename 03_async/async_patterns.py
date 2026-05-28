"""
async_patterns.py — Production async concurrency patterns.

Topics covered:
1. Producer-consumer with asyncio.Queue
2. Semaphore for rate-limiting concurrent I/O
3. asyncio.Event — one-shot signalling between coroutines
4. asyncio.Lock  — mutual exclusion for shared mutable state
5. Combining patterns: bounded worker pool
"""

from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass, field
from typing import Any


# =========================================================================== #
#  1. Producer-Consumer with asyncio.Queue                                     #
# =========================================================================== #

@dataclass
class Job:
    id: int
    payload: str


async def producer(queue: asyncio.Queue[Job | None], n_jobs: int, n_consumers: int) -> None:
    """
    Puts `n_jobs` jobs on the queue, then sends a None sentinel per consumer
    to signal that no more work is coming.
    """
    for i in range(n_jobs):
        job = Job(id=i, payload=f"data-{i}")
        await queue.put(job)
        print(f"  [producer] queued job {job.id}")
        await asyncio.sleep(0.01)   # simulate job generation delay

    # Signal each consumer to stop
    for _ in range(n_consumers):
        await queue.put(None)   # sentinel
    print("  [producer] all jobs enqueued, sent stop signals")


async def consumer(name: str, queue: asyncio.Queue[Job | None], results: list[str]) -> None:
    """
    Processes jobs from the queue until it receives a None sentinel.
    """
    while True:
        job = await queue.get()
        if job is None:
            print(f"  [{name}] received stop signal")
            queue.task_done()
            return

        # Simulate variable processing time
        await asyncio.sleep(random.uniform(0.01, 0.05))
        result = f"{name}:{job.id}:{job.payload.upper()}"
        results.append(result)
        print(f"  [{name}] processed job {job.id}")
        queue.task_done()


async def demo_producer_consumer() -> None:
    print("\n--- Producer-Consumer with asyncio.Queue ---")

    N_JOBS, N_CONSUMERS = 6, 3
    queue: asyncio.Queue[Job | None] = asyncio.Queue(maxsize=4)  # bounded queue
    results: list[str] = []

    t0 = time.perf_counter()
    await asyncio.gather(
        producer(queue, N_JOBS, N_CONSUMERS),
        *[consumer(f"consumer-{i}", queue, results) for i in range(N_CONSUMERS)],
    )
    elapsed = time.perf_counter() - t0

    print(f"  Completed {len(results)} jobs in {elapsed:.2f}s")
    print(f"  Results: {sorted(results)[:3]}...")

    # Alternative: use queue.join() to wait for all tasks to complete
    print("\n  queue.join() pattern:")
    q2: asyncio.Queue[int] = asyncio.Queue()

    async def worker(wq: asyncio.Queue[int]) -> None:
        while True:
            item = await wq.get()
            await asyncio.sleep(0.01)
            wq.task_done()

    workers = [asyncio.create_task(worker(q2)) for _ in range(3)]
    for i in range(9):
        await q2.put(i)

    await q2.join()   # block until all items are processed
    for w in workers:
        w.cancel()
    print("  All 9 items processed via queue.join()")


# =========================================================================== #
#  2. Semaphore — Rate-Limiting Concurrent I/O                                #
# =========================================================================== #

async def fetch_url(session_id: int, url: str, semaphore: asyncio.Semaphore) -> dict:
    """
    Simulate an HTTP fetch.  The semaphore ensures at most N concurrent
    requests are in flight at any time.
    """
    async with semaphore:
        delay = random.uniform(0.03, 0.08)
        print(f"  [fetch-{session_id}] GET {url} (will take {delay:.2f}s)")
        await asyncio.sleep(delay)
        return {"url": url, "status": 200, "size": random.randint(1024, 8192)}


async def demo_semaphore() -> None:
    print("\n--- Semaphore (Rate Limiting) ---")

    urls = [f"https://api.example.com/resource/{i}" for i in range(10)]

    # Without limit: all 10 fire simultaneously
    t0 = time.perf_counter()
    unlimited = asyncio.Semaphore(10)   # effectively no limit
    await asyncio.gather(*[fetch_url(i, url, unlimited) for i, url in enumerate(urls)])
    print(f"  Unlimited (10 concurrent): {time.perf_counter() - t0:.2f}s")

    # With limit: at most 3 concurrent requests
    t0 = time.perf_counter()
    sem = asyncio.Semaphore(3)
    responses = await asyncio.gather(*[fetch_url(i, url, sem) for i, url in enumerate(urls)])
    elapsed = time.perf_counter() - t0
    total_size = sum(r["size"] for r in responses)
    print(f"  Limited (3 concurrent):  {elapsed:.2f}s, total bytes: {total_size:,}")

    # BoundedSemaphore: raises ValueError if released more than acquired
    bounded = asyncio.BoundedSemaphore(2)
    async with bounded:
        async with bounded:
            print("  BoundedSemaphore: both slots acquired")


# =========================================================================== #
#  3. asyncio.Event — One-shot Signalling                                     #
# =========================================================================== #

async def demo_event() -> None:
    print("\n--- asyncio.Event ---")

    ready_event = asyncio.Event()
    shutdown_event = asyncio.Event()
    log: list[str] = []

    async def initializer() -> None:
        """Sets up resources, then signals readiness."""
        print("  [init] starting up...")
        await asyncio.sleep(0.1)   # simulate slow startup
        print("  [init] ready, setting event")
        ready_event.set()

        # Wait for shutdown signal
        await shutdown_event.wait()
        print("  [init] shutdown received, cleaning up")

    async def worker_waiting_for_ready(name: str) -> None:
        """Waits until the ready event is set before doing work."""
        print(f"  [{name}] waiting for ready...")
        await ready_event.wait()   # blocks until event.set() is called
        print(f"  [{name}] starting work")
        await asyncio.sleep(0.05)
        log.append(f"{name}_done")

    # Run initializer + 3 workers concurrently
    await asyncio.gather(
        initializer(),
        worker_waiting_for_ready("worker-1"),
        worker_waiting_for_ready("worker-2"),
        worker_waiting_for_ready("worker-3"),
        _signal_after(shutdown_event, delay=0.3),
    )
    print(f"  Event demo results: {log}")

    # Event can be checked without blocking
    e = asyncio.Event()
    print(f"  Event is_set before: {e.is_set()}")
    e.set()
    print(f"  Event is_set after:  {e.is_set()}")
    e.clear()
    print(f"  Event is_set cleared: {e.is_set()}")


async def _signal_after(event: asyncio.Event, delay: float) -> None:
    await asyncio.sleep(delay)
    event.set()


# =========================================================================== #
#  4. asyncio.Lock — Mutual Exclusion                                         #
# =========================================================================== #

@dataclass
class SharedCounter:
    """A mutable counter that must be protected by a lock in async code."""
    value: int = 0
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def increment(self, amount: int = 1) -> None:
        async with self.lock:
            # Read-modify-write: must be atomic
            current = self.value
            await asyncio.sleep(0)   # simulate yield point (race condition without lock)
            self.value = current + amount


async def demo_lock() -> None:
    print("\n--- asyncio.Lock ---")

    # Without lock: race condition
    class UnsafeCounter:
        def __init__(self) -> None:
            self.value = 0

        async def increment(self) -> None:
            current = self.value
            await asyncio.sleep(0)   # yield — other coroutines can run here
            self.value = current + 1  # potential lost update

    unsafe = UnsafeCounter()
    await asyncio.gather(*[unsafe.increment() for _ in range(100)])
    print(f"  Unsafe counter (expected 100, got): {unsafe.value}")

    # With lock: correct result
    counter = SharedCounter()
    await asyncio.gather(*[counter.increment() for _ in range(100)])
    print(f"  Safe counter (expected 100, got):   {counter.value}")

    # Lock as a context manager (already shown above) vs acquire/release
    lock = asyncio.Lock()
    await lock.acquire()
    try:
        print(f"  Lock acquired: {lock.locked()}")
    finally:
        lock.release()
    print(f"  Lock released: {lock.locked()}")

    # asyncio.RLock does NOT exist in stdlib — use a separate counter if needed
    # For multiple-reader / single-writer patterns, use asyncio-based rwlock libraries


# =========================================================================== #
#  5. Combining Patterns: Bounded Worker Pool                                  #
# =========================================================================== #

@dataclass
class WorkerPool:
    """
    A bounded pool of async workers that processes items from a queue.
    Combines: Queue (backpressure), Semaphore (concurrency limit), Event (shutdown).
    """
    max_workers: int = 4

    async def process_all(self, items: list[Any]) -> list[Any]:
        queue: asyncio.Queue = asyncio.Queue()
        results: list[Any] = []
        results_lock = asyncio.Lock()
        sem = asyncio.Semaphore(self.max_workers)

        async def process_item(item: Any) -> Any:
            async with sem:
                await asyncio.sleep(random.uniform(0.01, 0.04))
                return f"processed:{item}"

        async def worker() -> None:
            while True:
                item = await queue.get()
                if item is None:
                    queue.task_done()
                    return
                result = await process_item(item)
                async with results_lock:
                    results.append(result)
                queue.task_done()

        # Start workers
        workers = [asyncio.create_task(worker()) for _ in range(self.max_workers)]

        # Enqueue all items
        for item in items:
            await queue.put(item)

        # Signal workers to stop
        for _ in range(self.max_workers):
            await queue.put(None)

        await queue.join()
        await asyncio.gather(*workers)
        return results


async def demo_worker_pool() -> None:
    print("\n--- Bounded Worker Pool ---")

    pool = WorkerPool(max_workers=3)
    items = list(range(12))

    t0 = time.perf_counter()
    results = await pool.process_all(items)
    elapsed = time.perf_counter() - t0

    print(f"  Processed {len(results)} items with pool of 3 in {elapsed:.2f}s")
    print(f"  Sample results: {sorted(results)[:4]}")


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

async def main() -> None:
    print("=" * 55)
    print("Async Patterns Demos")
    print("=" * 55)

    await demo_producer_consumer()
    await demo_semaphore()
    await demo_event()
    await demo_lock()
    await demo_worker_pool()


if __name__ == "__main__":
    asyncio.run(main())
