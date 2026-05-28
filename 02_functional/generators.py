"""
generators.py — Lazy evaluation and generator patterns.

Topics covered:
1. Fibonacci generator           — classic infinite sequence
2. Infinite counter              — configurable start/step
3. Generator pipeline            — filter + map chained lazily
4. Generator comprehensions      — memory-efficient expressions
5. yield from                    — delegation and tree flattening
6. send() / throw()              — two-way communication with generators
"""

from __future__ import annotations

import itertools
from typing import Generator, Iterable, Iterator, TypeVar

T = TypeVar("T")


# =========================================================================== #
#  1. Fibonacci Generator                                                       #
# =========================================================================== #

def fibonacci() -> Generator[int, None, None]:
    """
    Infinite Fibonacci sequence.

    Unlike a list, this never allocates more than two integers at a time,
    regardless of how many values you consume.
    """
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def fibonacci_up_to(limit: int) -> Generator[int, None, None]:
    """Yield Fibonacci numbers up to (and including) `limit`."""
    a, b = 0, 1
    while a <= limit:
        yield a
        a, b = b, a + b


def take(n: int, it: Iterable[T]) -> list[T]:
    """Helper: consume up to n items from an iterable."""
    return list(itertools.islice(it, n))


# =========================================================================== #
#  2. Infinite Counter                                                          #
# =========================================================================== #

def counter(start: int = 0, step: int = 1) -> Generator[int, None, None]:
    """
    Infinite counter starting at `start`, incrementing by `step`.

    >>> list(itertools.islice(counter(10, 3), 5))
    [10, 13, 16, 19, 22]
    """
    current = start
    while True:
        yield current
        current += step


def evens() -> Generator[int, None, None]:
    """Infinite generator of non-negative even numbers."""
    yield from counter(0, 2)


def odds() -> Generator[int, None, None]:
    """Infinite generator of positive odd numbers."""
    yield from counter(1, 2)


# =========================================================================== #
#  3. Generator Pipeline — filter + map chained lazily                         #
# =========================================================================== #

def integers_from(start: int = 0) -> Generator[int, None, None]:
    """Infinite stream of integers starting at `start`."""
    n = start
    while True:
        yield n
        n += 1


def is_prime(n: int) -> bool:
    """Simple primality check (O(sqrt n))."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True


def prime_pipeline(limit: int = 50) -> list[str]:
    """
    Pipeline demo:
      integers -> filter(prime) -> map(format) -> take first `limit`
    Each step is a generator — nothing materialises until the final list().
    """
    primes: Iterator[int] = filter(is_prime, integers_from(2))
    labelled: Iterator[str] = (f"prime:{p}" for p in primes)
    return list(itertools.islice(labelled, limit))


def pipeline(*funcs):
    """
    Functional pipeline for generator transformers.

    Each func accepts an iterable and returns an iterable.
    The pipeline applies them left-to-right.

    Example:
        result = pipeline(
            lambda it: filter(is_prime, it),
            lambda it: map(lambda x: x * x, it),
        )(integers_from(2))
    """
    def apply(source: Iterable) -> Iterable:
        result = source
        for f in funcs:
            result = f(result)
        return result
    return apply


# =========================================================================== #
#  4. Generator Comprehensions                                                  #
# =========================================================================== #

def demo_comprehensions() -> None:
    """Show generator expressions vs list comprehensions."""

    # List comprehension — entire list in memory immediately
    squares_list = [x * x for x in range(10)]

    # Generator expression — values produced one at a time
    squares_gen = (x * x for x in range(10))

    print("List comprehension (already computed):", squares_list)
    print("Generator expression (lazy):", next(squares_gen), "...")

    # Chaining generator expressions into a pipeline
    data = range(1, 101)
    evens_gen = (x for x in data if x % 2 == 0)
    squared   = (x * x for x in evens_gen)
    large     = (x for x in squared if x > 1000)

    print("Squares of evens > 1000 (first 5):", take(5, large))

    # Memory comparison: sys.getsizeof of a list vs a generator
    import sys
    big_list = [x for x in range(1_000_000)]
    big_gen  = (x for x in range(1_000_000))
    print(f"\nList of 1M ints:   {sys.getsizeof(big_list):,} bytes")
    print(f"Generator (same):  {sys.getsizeof(big_gen):,} bytes")


# =========================================================================== #
#  5. yield from — delegation and tree flattening                               #
# =========================================================================== #

def chain_sequences(*iterables: Iterable[T]) -> Generator[T, None, None]:
    """
    Re-implement itertools.chain using `yield from`.

    `yield from iterable` is equivalent to:
        for item in iterable:
            yield item
    but it also correctly propagates send()/throw() to the sub-generator.
    """
    for iterable in iterables:
        yield from iterable


NestedList = list  # just for readability


def flatten(nested: NestedList) -> Generator:
    """
    Recursively flatten an arbitrarily nested list using `yield from`.

    >>> list(flatten([1, [2, [3, 4]], 5]))
    [1, 2, 3, 4, 5]
    """
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item


def delegating_fibonacci(n: int) -> Generator[int, None, None]:
    """
    Split Fibonacci into two phases using yield from:
    - first yields the seed values
    - then delegates to a generator for the rest
    """
    def _rest(a: int, b: int, remaining: int) -> Generator[int, None, None]:
        for _ in range(remaining):
            yield a
            a, b = b, a + b

    # Explicitly yield the first two, then delegate
    if n > 0:
        yield 0
    if n > 1:
        yield 1
    if n > 2:
        yield from _rest(1, 2, n - 2)


# =========================================================================== #
#  6. send() / throw() — two-way communication                                  #
# =========================================================================== #

def accumulator() -> Generator[float, float, str]:
    """
    Two-way generator: receives numbers via send(), yields running total.

    Protocol:
        gen = accumulator()
        next(gen)               # prime the generator (advance to first yield)
        total = gen.send(5.0)   # send a value, receive updated total
        total = gen.send(3.0)
        gen.close()             # or gen.throw(StopIteration)

    Return value (accessible via StopIteration.value) is the final summary.
    """
    total: float = 0.0
    count: int = 0
    while True:
        value = yield total          # pause here; yield current total
        if value is None:
            break
        total += value
        count += 1

    return f"Received {count} values; final total = {total:.2f}"


def echo_with_logging() -> Generator[str, str, None]:
    """
    Generator that echoes values back in upper-case and can receive
    a GeneratorExit (via close()) or a ValueError (via throw()).
    """
    print("  [echo] Generator started")
    try:
        while True:
            received = yield
            if received is None:
                break
            print(f"  [echo] Received: {received!r}")
            yield received.upper()
    except ValueError as exc:
        print(f"  [echo] Caught thrown ValueError: {exc}")
    finally:
        print("  [echo] Generator cleaned up")


def running_average() -> Generator[float | None, float, None]:
    """
    Running average: send numbers in, receive the current mean back.

    >>> gen = running_average()
    >>> next(gen)           # prime
    >>> gen.send(10)        # → 10.0
    >>> gen.send(20)        # → 15.0
    >>> gen.send(30)        # → 20.0
    """
    total = 0.0
    count = 0
    average: float | None = None
    while True:
        value = yield average
        if value is not None:
            total += value
            count += 1
            average = total / count


# =========================================================================== #
#  Demo                                                                         #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Generator Demos")
    print("=" * 55)

    # --- Fibonacci ---
    print("\n--- Fibonacci generator ---")
    fib = fibonacci()
    first_10 = take(10, fib)
    print(f"  First 10: {first_10}")
    print(f"  Fibonacci up to 100: {list(fibonacci_up_to(100))}")

    # --- Infinite counter ---
    print("\n--- Infinite counter ---")
    print(f"  counter(10, 3) first 5: {take(5, counter(10, 3))}")
    print(f"  First 6 evens: {take(6, evens())}")
    print(f"  First 6 odds:  {take(6, odds())}")

    # --- Generator pipeline ---
    print("\n--- Generator pipeline ---")
    print(f"  First 10 primes (pipeline): {take(10, filter(is_prime, integers_from(2)))}")
    print(f"  Prime labels:  {prime_pipeline(5)}")

    composed = pipeline(
        lambda it: filter(is_prime, it),
        lambda it: (x * x for x in it),
    )
    print(f"  Squares of primes (first 5): {take(5, composed(integers_from(2)))}")

    # --- Generator comprehensions ---
    print("\n--- Generator comprehensions ---")
    demo_comprehensions()

    # --- yield from ---
    print("\n--- yield from ---")
    chained = list(chain_sequences([1, 2], [3, 4], [5]))
    print(f"  chain_sequences: {chained}")

    nested = [1, [2, [3, [4, 5]], 6], 7]
    print(f"  flatten({nested}): {list(flatten(nested))}")

    print(f"  delegating_fibonacci(8): {list(delegating_fibonacci(8))}")

    # --- send() / throw() ---
    print("\n--- send() / throw() ---")

    # accumulator
    gen = accumulator()
    next(gen)  # prime
    print(f"  After send(10.0): total = {gen.send(10.0)}")
    print(f"  After send(25.5): total = {gen.send(25.5)}")
    print(f"  After send(4.5):  total = {gen.send(4.5)}")
    try:
        summary = gen.throw(StopIteration)
    except StopIteration as e:
        print(f"  Final summary: {e.value}")

    # running average
    print()
    avg = running_average()
    next(avg)
    for val in [10, 20, 30, 40]:
        result = avg.send(float(val))
        print(f"  send({val}) → running average = {result:.2f}")

    # throw() demo
    print()
    echo = echo_with_logging()
    next(echo)  # prime
    echo.send("hello")
    response = next(echo)
    print(f"  Echoed upper-case: {response!r}")
    echo.throw(ValueError, "intentional test error")
