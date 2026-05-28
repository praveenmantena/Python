"""
tasks.py — Managing concurrent work with asyncio Tasks.

Topics covered:
1. asyncio.create_task()     — schedule a coroutine as a background Task
2. asyncio.gather()          — run multiple coroutines and collect all results
3. asyncio.wait()            — fine-grained control over task completion
4. Task cancellation         — cancel(), CancelledError, cleanup
5. asyncio.timeout()         — per-operation deadline (Python 3.11+)
6. Task names and introspection
"""

from __future__ import annotations

import asyncio
import time
from typing import Any


# =========================================================================== #
#  Helper coroutines                                                            #
# =========================================================================== #

async def work(name: str, duration: float, result: Any = None) -> Any:
    """Generic worker: sleeps for `duration` seconds, then returns `result`."""
    print(f"  [{name}] starting ({duration}s)")
    await asyncio.sleep(duration)
    print(f"  [{name}] done")
    return result or name


async def failing_work(name: str, duration: float) -> str:
    """Worker that always raises after sleeping."""
    await asyncio.sleep(duration)
    raise RuntimeError(f"{name} failed")


# =========================================================================== #
#  1. asyncio.create_task()                                                    #
# =========================================================================== #

async def demo_create_task() -> None:
    print("\n--- create_task() ---")
    t0 = time.perf_counter()

    # create_task() schedules the coroutine immediately and returns a Task object.
    # Unlike awaiting directly, the task starts running concurrently right away.
    task_a = asyncio.create_task(work("A", 0.1, "result-A"), name="task-a")
    task_b = asyncio.create_task(work("B", 0.05, "result-B"), name="task-b")

    # Do some other work while A and B run in the background
    await asyncio.sleep(0.01)
    print("  (did some other work while tasks ran)")

    # Await the tasks to get their results
    result_a = await task_a
    result_b = await task_b

    print(f"  task_a={result_a}, task_b={result_b}")
    print(f"  Elapsed: {time.perf_counter() - t0:.2f}s")

    # Task introspection
    print(f"  task_a.done()={task_a.done()}, task_a.get_name()={task_a.get_name()!r}")


# =========================================================================== #
#  2. asyncio.gather()                                                         #
# =========================================================================== #

async def demo_gather() -> None:
    print("\n--- asyncio.gather() ---")

    # Basic: run coroutines concurrently, return list of results in order
    t0 = time.perf_counter()
    results = await asyncio.gather(
        work("G1", 0.10, 1),
        work("G2", 0.05, 2),
        work("G3", 0.08, 3),
    )
    print(f"  Results (in order): {results}  ({time.perf_counter()-t0:.2f}s)")

    # gather with return_exceptions=True — exceptions become values
    print("\n  gather with return_exceptions=True:")
    mixed = await asyncio.gather(
        work("ok-1", 0.02, "good"),
        failing_work("bad-1", 0.03),
        work("ok-2", 0.01, "also good"),
        return_exceptions=True,
    )
    for item in mixed:
        if isinstance(item, Exception):
            print(f"    Exception captured: {item}")
        else:
            print(f"    Success: {item!r}")

    # gather with pre-created tasks (avoids creating tasks manually)
    print("\n  gather with existing tasks:")
    tasks = [asyncio.create_task(work(f"T{i}", 0.02 * i, i * 10)) for i in range(1, 4)]
    results = await asyncio.gather(*tasks)
    print(f"  Gathered task results: {results}")


# =========================================================================== #
#  3. asyncio.wait()                                                           #
# =========================================================================== #

async def demo_wait() -> None:
    print("\n--- asyncio.wait() ---")

    tasks = {
        asyncio.create_task(work(f"W{i}", 0.03 * i, f"result-{i}"), name=f"w{i}")
        for i in range(1, 5)
    }

    # FIRST_COMPLETED: process results as soon as any task finishes
    print("  FIRST_COMPLETED — process as tasks finish:")
    pending = tasks
    while pending:
        done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
        for t in done:
            print(f"    Completed: {t.get_name()} → {t.result()}")

    # ALL_COMPLETED (default): wait for everything
    print("\n  ALL_COMPLETED:")
    tasks2 = {asyncio.create_task(work(f"A{i}", 0.02, i)) for i in range(1, 4)}
    done, pending = await asyncio.wait(tasks2)
    print(f"    All done, {len(done)} tasks, {len(pending)} pending")

    # FIRST_EXCEPTION: stop waiting when any task fails
    print("\n  FIRST_EXCEPTION:")
    tasks3 = {
        asyncio.create_task(work("safe", 0.10, "ok")),
        asyncio.create_task(failing_work("dangerous", 0.02)),
        asyncio.create_task(work("also-safe", 0.15, "ok2")),
    }
    done, pending = await asyncio.wait(tasks3, return_when=asyncio.FIRST_EXCEPTION)
    for t in done:
        try:
            print(f"    Done task result: {t.result()}")
        except RuntimeError as e:
            print(f"    Done task exception: {e}")

    # Cancel remaining tasks (important cleanup)
    for t in pending:
        t.cancel()
    await asyncio.gather(*pending, return_exceptions=True)
    print(f"    Cancelled {len(pending)} pending tasks")


# =========================================================================== #
#  4. Task Cancellation                                                        #
# =========================================================================== #

async def cancellable_task(name: str) -> str:
    """A long-running task that handles cancellation gracefully."""
    print(f"  [{name}] started")
    try:
        for i in range(10):
            await asyncio.sleep(0.1)
            print(f"  [{name}] step {i + 1}")
        return f"{name} completed"
    except asyncio.CancelledError:
        # Perform cleanup here (close connections, flush buffers, etc.)
        print(f"  [{name}] caught CancelledError — cleaning up")
        raise   # IMPORTANT: always re-raise CancelledError


async def demo_cancellation() -> None:
    print("\n--- Task Cancellation ---")

    task = asyncio.create_task(cancellable_task("long-running"), name="bg-task")

    # Let it run for a bit, then cancel
    await asyncio.sleep(0.25)
    print(f"  Cancelling task (was_done={task.done()})")
    task.cancel()

    try:
        await task
    except asyncio.CancelledError:
        print(f"  Task was cancelled. task.cancelled()={task.cancelled()}")

    # Cancel with a message (Python 3.9+)
    async def long_op() -> None:
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError as e:
            print(f"  CancelledError message: {e}")
            raise

    t2 = asyncio.create_task(long_op())
    await asyncio.sleep(0.01)
    t2.cancel("user requested stop")
    try:
        await t2
    except asyncio.CancelledError:
        pass

    # Shield: protect a coroutine from cancellation
    async def critical_cleanup() -> str:
        await asyncio.sleep(0.05)
        return "cleanup done"

    task_shielded = asyncio.create_task(critical_cleanup())
    shielded = asyncio.shield(task_shielded)

    outer = asyncio.create_task(asyncio.wait_for(shielded, timeout=0.01))
    try:
        await outer
    except (asyncio.TimeoutError, asyncio.CancelledError):
        print("  Outer timed out, but shielded task still runs...")
        result = await task_shielded   # the underlying task is unaffected
        print(f"  Shielded task result: {result!r}")


# =========================================================================== #
#  5. asyncio.timeout() — deadline context manager (Python 3.11+)             #
# =========================================================================== #

async def demo_timeout() -> None:
    print("\n--- asyncio.timeout() ---")

    # asyncio.timeout: clean way to set per-operation deadlines
    try:
        async with asyncio.timeout(0.05):
            await asyncio.sleep(0.5)   # will be cancelled
    except TimeoutError:
        print("  asyncio.timeout: timed out as expected")

    # Successful case
    try:
        async with asyncio.timeout(0.5):
            result = await work("timeout-ok", 0.05, "finished in time")
        print(f"  asyncio.timeout: completed — {result!r}")
    except TimeoutError:
        print("  Unexpectedly timed out")

    # asyncio.wait_for (Python 3.7+) — older alternative
    print("\n  asyncio.wait_for() (older API):")
    try:
        await asyncio.wait_for(asyncio.sleep(1.0), timeout=0.05)
    except asyncio.TimeoutError:
        print("  wait_for timed out")

    result = await asyncio.wait_for(work("wf", 0.02, "fast"), timeout=0.5)
    print(f"  wait_for success: {result!r}")


# =========================================================================== #
#  6. Task groups (Python 3.11+)                                               #
# =========================================================================== #

async def demo_task_group() -> None:
    print("\n--- asyncio.TaskGroup (Python 3.11+) ---")
    try:
        results: list[str] = []

        async with asyncio.TaskGroup() as tg:
            t1 = tg.create_task(work("TG1", 0.05, "r1"))
            t2 = tg.create_task(work("TG2", 0.03, "r2"))
            t3 = tg.create_task(work("TG3", 0.04, "r3"))
        # All tasks complete here (or an ExceptionGroup is raised)

        print(f"  TaskGroup results: {[t1.result(), t2.result(), t3.result()]}")

    except AttributeError:
        print("  TaskGroup requires Python 3.11+")
    except* RuntimeError as eg:
        print(f"  ExceptionGroup: {eg.exceptions}")


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

async def main() -> None:
    print("=" * 55)
    print("Async Tasks Demos")
    print("=" * 55)

    await demo_create_task()
    await demo_gather()
    await demo_wait()
    await demo_cancellation()
    await demo_timeout()
    await demo_task_group()


if __name__ == "__main__":
    asyncio.run(main())
