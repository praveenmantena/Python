"""
decorators.py — Four production-grade decorators with real usage examples.

1. @timer          — logs execution time of any function
2. @retry          — retries on exception with configurable backoff
3. @memoize        — LRU cache from scratch using OrderedDict
4. @validate_args  — runtime type checking from type hints
"""

import functools
import inspect
import time
import random
import logging
from collections import OrderedDict
from typing import Any, Callable, TypeVar

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


# =========================================================================== #
#  1. @timer                                                                    #
# =========================================================================== #

def timer(func: F) -> F:
    """Decorator that logs how long a function takes to execute."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.info("[timer] %s took %.4f seconds", func.__qualname__, elapsed)
        return result

    return wrapper  # type: ignore[return-value]


# =========================================================================== #
#  2. @retry                                                                    #
# =========================================================================== #

def retry(
    max_attempts: int = 3,
    delay: float = 0.1,
    backoff: float = 2.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[F], F]:
    """
    Retry decorator with exponential backoff.

    Args:
        max_attempts: Maximum number of attempts (including the first).
        delay:        Initial delay between retries in seconds.
        backoff:      Multiplier applied to delay after each failure.
        exceptions:   Tuple of exception types that trigger a retry.
    """

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            current_delay = delay
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt == max_attempts:
                        logger.error(
                            "[retry] %s failed after %d attempts. Last error: %s",
                            func.__qualname__, max_attempts, exc,
                        )
                        raise
                    logger.warning(
                        "[retry] %s attempt %d/%d failed (%s). Retrying in %.2fs...",
                        func.__qualname__, attempt, max_attempts, exc, current_delay,
                    )
                    time.sleep(current_delay)
                    current_delay *= backoff

        return wrapper  # type: ignore[return-value]

    return decorator


# =========================================================================== #
#  3. @memoize (LRU cache from scratch)                                         #
# =========================================================================== #

def memoize(max_size: int = 128) -> Callable[[F], F]:
    """
    LRU memoization decorator implemented with OrderedDict.

    Caches up to `max_size` most-recently-used call results.
    Evicts the least-recently-used entry when the cache is full.
    """

    def decorator(func: F) -> F:
        cache: OrderedDict[tuple, Any] = OrderedDict()

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Build a hashable cache key from positional and keyword args
            key = args + tuple(sorted(kwargs.items()))
            if key in cache:
                cache.move_to_end(key)  # mark as recently used
                return cache[key]

            result = func(*args, **kwargs)
            cache[key] = result
            if len(cache) > max_size:
                cache.popitem(last=False)  # evict least-recently-used
            return result

        # Expose cache internals for debugging / testing
        wrapper.cache = cache  # type: ignore[attr-defined]
        wrapper.cache_info = lambda: {  # type: ignore[attr-defined]
            "size": len(cache),
            "max_size": max_size,
        }
        return wrapper  # type: ignore[return-value]

    return decorator


# =========================================================================== #
#  4. @validate_args                                                            #
# =========================================================================== #

def validate_args(func: F) -> F:
    """
    Runtime type-checking decorator.

    Reads the function's type annotations and raises TypeError if any
    argument's type does not match its annotation.  Skips parameters
    with no annotation or with annotation `Any`.
    """
    sig = inspect.signature(func)

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        bound = sig.bind(*args, **kwargs)
        bound.apply_defaults()

        for param_name, value in bound.arguments.items():
            param = sig.parameters[param_name]
            annotation = param.annotation

            if annotation is inspect.Parameter.empty:
                continue
            # Skip Any, None defaults
            if annotation is Any:
                continue
            # Union types (e.g., str | None) — skip for simplicity
            origin = getattr(annotation, "__origin__", None)
            if origin is not None:
                continue

            if not isinstance(value, annotation):
                raise TypeError(
                    f"{func.__qualname__}() argument {param_name!r} must be "
                    f"{annotation.__name__}, got {type(value).__name__}."
                )

        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


# =========================================================================== #
#  Usage examples                                                               #
# =========================================================================== #

# ---- @timer ----

@timer
def slow_computation(n: int) -> int:
    """Simulates a computation that takes some time."""
    total = 0
    for i in range(n):
        total += i * i
    return total


# ---- @retry ----

_call_count = 0  # module-level counter for demo purposes

@retry(max_attempts=4, delay=0.05, backoff=2.0, exceptions=(RuntimeError,))
def flaky_service(succeed_on_attempt: int = 3) -> str:
    """Simulates a service that fails the first N calls."""
    global _call_count
    _call_count += 1
    if _call_count < succeed_on_attempt:
        raise RuntimeError(f"Service unavailable (attempt {_call_count})")
    result = f"Success on attempt {_call_count}"
    _call_count = 0  # reset for next demo
    return result


# ---- @memoize ----

call_log: list[int] = []  # track which calls actually compute

@memoize(max_size=10)
def fibonacci(n: int) -> int:
    """Recursive Fibonacci — catastrophically slow without memoization."""
    call_log.append(n)
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


# ---- @validate_args ----

@validate_args
def create_user(name: str, age: int, score: float) -> dict:
    return {"name": name, "age": age, "score": score}


# ---- Stacking decorators ----

@timer
@memoize(max_size=50)
def expensive_query(query_id: int) -> str:
    """Simulates a slow DB query (memoized AND timed)."""
    time.sleep(0.01)  # simulate network/disk latency
    return f"result_for_query_{query_id}"


# =========================================================================== #
#  Demo                                                                         #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Decorator Demos")
    print("=" * 55)

    # --- @timer ---
    print("\n--- @timer ---")
    result = slow_computation(500_000)
    print(f"  slow_computation(500_000) = {result:,}")

    # --- @retry ---
    print("\n--- @retry ---")
    try:
        msg = flaky_service(succeed_on_attempt=3)
        print(f"  Result: {msg}")
    except RuntimeError as e:
        print(f"  Final failure: {e}")

    # Force all retries to fail
    _call_count = 0
    print("\n  Forcing all retries to fail:")
    try:
        flaky_service(succeed_on_attempt=999)
    except RuntimeError as e:
        print(f"  Caught after exhausting retries: {e}")

    # --- @memoize ---
    print("\n--- @memoize ---")
    call_log.clear()
    fib30 = fibonacci(30)
    print(f"  fibonacci(30) = {fib30}")
    print(f"  Unique values actually computed: {len(set(call_log))}")
    print(f"  Cache state: {fibonacci.cache_info()}")  # type: ignore[attr-defined]

    # Second call hits cache
    call_log.clear()
    fibonacci(30)
    print(f"  Second call — calls that recomputed: {len(call_log)}  (should be 0)")

    # --- @validate_args ---
    print("\n--- @validate_args ---")
    user = create_user("Alice", 30, 9.5)
    print(f"  Created user: {user}")

    try:
        create_user("Bob", "thirty", 9.5)  # type: ignore
    except TypeError as e:
        print(f"  Caught type error: {e}")

    try:
        create_user(42, 30, 9.5)  # type: ignore
    except TypeError as e:
        print(f"  Caught type error: {e}")

    # --- stacked decorators ---
    print("\n--- @timer + @memoize stacked ---")
    expensive_query(42)   # computed + timed
    expensive_query(42)   # from cache (near-instant)
    expensive_query(99)   # new query
