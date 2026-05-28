"""
basics.py — Foundations of async/await in Python.

Topics covered:
1. async def and coroutine objects    — what calling async def actually returns
2. asyncio.run()                      — entry point for async programs
3. asyncio.sleep()                    — yield control back to the event loop
4. Sequential vs concurrent coroutines — visualising the speedup
5. Passing values and returning results from coroutines
6. Nested coroutines (await inside async def)
"""

from __future__ import annotations

import asyncio
import time


# =========================================================================== #
#  1. The simplest possible coroutine                                           #
# =========================================================================== #

async def say_hello(name: str) -> str:
    """
    A coroutine function.

    Calling say_hello("Alice") does NOT execute the body.
    It returns a coroutine object.  To actually run it you must either:
      • await it (inside another coroutine), or
      • pass it to asyncio.run() (at the top level).
    """
    return f"Hello, {name}!"


async def demo_basics() -> None:
    # Correct: await inside async def
    message = await say_hello("Alice")
    print(f"  {message}")

    # Coroutine object is not yet run:
    coro = say_hello("Bob")          # just creates the object
    print(f"  Type before await: {type(coro)}")
    result = await coro              # NOW it runs
    print(f"  Result after await: {result}")
    # Always await coroutines — leaving them un-awaited is a common bug


# =========================================================================== #
#  2. asyncio.sleep() — cooperative yielding                                   #
# =========================================================================== #

async def slow_task(name: str, seconds: float) -> str:
    """
    Simulates an I/O-bound task (network call, DB query) by sleeping.

    asyncio.sleep() suspends THIS coroutine and lets the event loop
    run other coroutines while we wait.  time.sleep() would block the
    entire thread and prevent any other coroutine from running.
    """
    print(f"  [{name}] started, will take {seconds}s")
    await asyncio.sleep(seconds)
    print(f"  [{name}] done")
    return f"{name}_result"


async def demo_sleep() -> None:
    print("\n  Running tasks sequentially (awaiting one at a time):")
    t0 = time.perf_counter()

    # Sequential: total time ≈ 0.3 + 0.2 + 0.1 = 0.6s
    r1 = await slow_task("task-A", 0.1)
    r2 = await slow_task("task-B", 0.1)
    r3 = await slow_task("task-C", 0.1)

    elapsed = time.perf_counter() - t0
    print(f"  Sequential total: {elapsed:.2f}s  results: {[r1, r2, r3]}")


# =========================================================================== #
#  3. Concurrent coroutines with asyncio.gather                                #
# =========================================================================== #

async def demo_concurrent() -> None:
    print("\n  Running tasks concurrently with asyncio.gather():")
    t0 = time.perf_counter()

    # gather schedules all three at once; total time ≈ max(0.3, 0.2, 0.1) = 0.3s
    results = await asyncio.gather(
        slow_task("task-X", 0.15),
        slow_task("task-Y", 0.10),
        slow_task("task-Z", 0.05),
    )

    elapsed = time.perf_counter() - t0
    print(f"  Concurrent total: {elapsed:.2f}s  results: {results}")


# =========================================================================== #
#  4. Returning values and chaining coroutines                                 #
# =========================================================================== #

async def fetch_user(user_id: int) -> dict:
    """Simulate fetching a user record from a database."""
    await asyncio.sleep(0.05)   # simulate DB latency
    return {"id": user_id, "name": f"User-{user_id}", "score": user_id * 7}


async def fetch_user_posts(user_id: int) -> list[str]:
    """Simulate fetching posts for a user."""
    await asyncio.sleep(0.03)
    return [f"Post-{user_id}-{i}" for i in range(3)]


async def build_user_profile(user_id: int) -> dict:
    """
    Chain two coroutines: first fetch user, then fetch their posts.

    Both awaits happen sequentially here, but this whole function can
    itself run concurrently with other coroutines.
    """
    # Run both requests concurrently (they are independent)
    user, posts = await asyncio.gather(
        fetch_user(user_id),
        fetch_user_posts(user_id),
    )
    return {**user, "posts": posts}


async def demo_chaining() -> None:
    print("\n  Building user profiles concurrently:")
    t0 = time.perf_counter()

    profiles = await asyncio.gather(
        build_user_profile(1),
        build_user_profile(2),
        build_user_profile(3),
    )
    elapsed = time.perf_counter() - t0

    for p in profiles:
        print(f"  {p}")
    print(f"  Elapsed: {elapsed:.2f}s (3 profiles × 2 calls each, all concurrent)")


# =========================================================================== #
#  5. Exception handling in coroutines                                         #
# =========================================================================== #

async def might_fail(name: str, fail: bool = False) -> str:
    await asyncio.sleep(0.02)
    if fail:
        raise ValueError(f"{name} encountered an error")
    return f"{name}_ok"


async def demo_exceptions() -> None:
    print("\n  Exception handling in async code:")

    # try/except works normally inside async functions
    try:
        result = await might_fail("op-1", fail=True)
    except ValueError as e:
        print(f"  Caught: {e}")

    # gather with return_exceptions=True collects exceptions as values
    results = await asyncio.gather(
        might_fail("op-A"),
        might_fail("op-B", fail=True),
        might_fail("op-C"),
        return_exceptions=True,
    )
    for r in results:
        if isinstance(r, Exception):
            print(f"  Exception captured: {r}")
        else:
            print(f"  Success: {r}")


# =========================================================================== #
#  6. Async comprehensions and expressions                                     #
# =========================================================================== #

async def async_range(start: int, stop: int) -> list[int]:
    """Async function that returns a list (not an async generator yet)."""
    await asyncio.sleep(0)  # yield to event loop once
    return list(range(start, stop))


async def demo_misc() -> None:
    print("\n  Miscellaneous basics:")

    # You can await in f-strings (Python 3.12+) but it's uncommon
    # Standard: await first, then format
    result = await async_range(1, 6)
    print(f"  async_range(1, 6) = {result}")

    # asyncio.current_task() — inspect the running task
    task = asyncio.current_task()
    print(f"  Current task name: {task.get_name() if task else 'None'}")

    # asyncio.get_event_loop() (deprecated) vs asyncio.get_running_loop()
    loop = asyncio.get_running_loop()
    print(f"  Running loop: {type(loop).__name__}")

    # Schedule a callback (non-coroutine) from within async code
    results: list[str] = []

    def sync_callback(msg: str) -> None:
        results.append(msg)

    loop.call_soon(sync_callback, "callback-fired")
    await asyncio.sleep(0)   # let the event loop process the callback
    print(f"  Callback result: {results}")


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

async def main() -> None:
    print("=" * 55)
    print("Async Basics Demos")
    print("=" * 55)

    print("\n--- 1. Basics: coroutine object vs running ---")
    await demo_basics()

    print("\n--- 2. asyncio.sleep() ---")
    await demo_sleep()

    print("\n--- 3. Concurrent with gather() ---")
    await demo_concurrent()

    print("\n--- 4. Chaining coroutines ---")
    await demo_chaining()

    print("\n--- 5. Exception handling ---")
    await demo_exceptions()

    print("\n--- 6. Miscellaneous ---")
    await demo_misc()


if __name__ == "__main__":
    asyncio.run(main())
