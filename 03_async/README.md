# Section 03 — Async / Await

## What is Asynchronous Programming?

Asynchronous programming allows a single thread to handle many I/O-bound tasks
concurrently. While one coroutine waits for a network response or disk read,
the event loop runs other coroutines. This is different from multi-threading
(OS manages switching) and different from multi-processing (separate memory).

```
Synchronous                    Asynchronous
──────────────────────         ──────────────────────────────────
Task A: ████████░░░░           Task A: ████░░░░████
Task B:         ████████       Task B:     ████░░░░████
         ↑ wasted wait time              ↑ overlap during I/O waits
```

## Learning Objectives

### 1. basics.py — Foundations
- `async def` creates a **coroutine function** (calling it returns a coroutine object, it does NOT run it)
- `await expr` suspends the current coroutine until `expr` completes
- `asyncio.run(coro)` creates an event loop, runs the coroutine, closes the loop
- `asyncio.sleep(n)` yields control back to the event loop (never use `time.sleep` in async code)
- Difference between a coroutine object and running it

### 2. tasks.py — Concurrency primitives
- `asyncio.create_task(coro)` schedules a coroutine to run concurrently
- `asyncio.gather(*coros)` runs multiple coroutines concurrently and collects results
- `asyncio.wait(tasks)` gives more control: FIRST_COMPLETED, ALL_COMPLETED, FIRST_EXCEPTION
- Task cancellation: `task.cancel()`, catching `asyncio.CancelledError`
- `asyncio.timeout(seconds)` context manager (Python 3.11+)

### 3. async_io.py — Async I/O patterns
- Async file I/O with `aiofiles` (non-blocking reads/writes)
- Raw TCP with `asyncio.open_connection()` (streams API)
- `async def __aiter__` / `async def __anext__` — async iterators
- `async for` — consuming async iterables
- `async with` — async context managers (`__aenter__` / `__aexit__`)
- `@asynccontextmanager` from `contextlib`

### 4. async_patterns.py — Production patterns
- **Producer-consumer** with `asyncio.Queue` — decouple producers from consumers
- **Semaphore** — limit concurrency (e.g. max 5 simultaneous HTTP requests)
- **Event** — signal between coroutines without shared mutable state
- **Lock** — mutual exclusion for async coroutines sharing mutable state

## Key Mental Models

| Concept | Analogy |
|---|---|
| Coroutine | A function you can pause and resume |
| Event loop | A waiter taking orders at multiple tables simultaneously |
| `await` | "I'm waiting; go serve another table" |
| `asyncio.gather` | Placing several orders at once; pick up all when ready |
| `Queue` | A conveyor belt between producers and consumers |
| `Semaphore` | A bouncer limiting how many people enter at once |

## When to Use async

**Use async for:**
- Network I/O (HTTP, WebSockets, database queries)
- File I/O (when using `aiofiles`)
- Many concurrent connections (web servers, scrapers)

**Do NOT use async for:**
- CPU-bound work (use `multiprocessing` or `concurrent.futures.ProcessPoolExecutor`)
- Simple sequential scripts (adds complexity for no benefit)
- Libraries that don't support async (use `asyncio.to_thread()` to wrap them)

## Running

```bash
python 03_async/basics.py
python 03_async/tasks.py
python 03_async/async_io.py
python 03_async/async_patterns.py
```

## Further Reading

- [asyncio docs](https://docs.python.org/3/library/asyncio.html)
- [PEP 492 — Coroutines with async/await](https://peps.python.org/pep-0492/)
- [aiofiles](https://github.com/Tinche/aiofiles)
- [Real Python: Async IO](https://realpython.com/async-io-python/)
