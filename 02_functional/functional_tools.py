"""
functional_tools.py — Standard library tools for functional-style Python.

Topics covered:
1. map / filter / reduce        — core higher-order functions
2. functools.partial            — argument pre-binding
3. functools.lru_cache          — memoisation decorator from stdlib
4. itertools                    — chain, product, combinations, groupby, more
5. operator module              — function equivalents of operators
"""

from __future__ import annotations

import functools
import itertools
import operator
import time
from collections.abc import Callable, Iterable
from typing import Any, TypeVar

T = TypeVar("T")


# =========================================================================== #
#  1. map / filter / reduce                                                     #
# =========================================================================== #

def demo_map_filter_reduce() -> None:
    print("\n--- map / filter / reduce ---")

    numbers = list(range(1, 11))

    # map: apply function to every element (lazy iterator)
    squares = list(map(lambda x: x ** 2, numbers))
    print(f"  map(square, 1-10):          {squares}")

    # map with multiple iterables (zip-like)
    a = [1, 2, 3]
    b = [10, 20, 30]
    sums = list(map(operator.add, a, b))
    print(f"  map(add, {a}, {b}):     {sums}")

    # filter: keep elements where predicate is True
    evens = list(filter(lambda x: x % 2 == 0, numbers))
    print(f"  filter(even, 1-10):         {evens}")

    # filter(None, ...) removes falsy values
    mixed = [0, 1, "", "hello", None, 42, False, True]
    truthy = list(filter(None, mixed))
    print(f"  filter(None, mixed):        {truthy}")

    # reduce: fold left — accumulate a single value
    total = functools.reduce(operator.add, numbers)
    print(f"  reduce(add, 1-10):          {total}")

    product = functools.reduce(operator.mul, numbers)
    print(f"  reduce(mul, 1-10):          {product}")

    # reduce with initial value
    total_with_init = functools.reduce(operator.add, numbers, 100)
    print(f"  reduce(add, 1-10, init=100): {total_with_init}")

    # Practical: find max without built-in max()
    manual_max = functools.reduce(lambda acc, x: x if x > acc else acc, numbers)
    print(f"  reduce(max, 1-10):          {manual_max}")

    # Compose functions using reduce
    def compose(*funcs: Callable) -> Callable:
        """Right-to-left function composition."""
        return functools.reduce(lambda f, g: lambda x: f(g(x)), funcs)

    double = lambda x: x * 2
    add_one = lambda x: x + 1
    square = lambda x: x ** 2

    transform = compose(double, add_one, square)   # double(add_one(square(x)))
    print(f"  compose(double, add_one, square)(3): {transform(3)}")   # (3²+1)*2=20


# =========================================================================== #
#  2. functools.partial                                                         #
# =========================================================================== #

def demo_partial() -> None:
    print("\n--- functools.partial ---")

    # Basic: pre-bind the base argument
    def power(base: float, exponent: float) -> float:
        return base ** exponent

    square = functools.partial(power, exponent=2)
    cube   = functools.partial(power, exponent=3)
    print(f"  square(5) = {square(5)},  cube(3) = {cube(3)}")

    # Pre-configure print with a separator
    print_pipe = functools.partial(print, sep=" | ")
    print("  print_pipe demo: ", end="")
    print_pipe("alpha", "beta", "gamma")

    # Partial with positional argument
    def log(level: str, message: str, timestamp: str = "now") -> str:
        return f"[{timestamp}] {level}: {message}"

    error_log = functools.partial(log, "ERROR")
    warn_log  = functools.partial(log, "WARN")
    print(f"  {error_log('disk full')}")
    print(f"  {warn_log('low memory')}")

    # Using partial with map to apply a configured function
    multiply_by_3 = functools.partial(operator.mul, 3)
    result = list(map(multiply_by_3, range(1, 6)))
    print(f"  map(multiply_by_3, 1-5): {result}")

    # Partial applied to sorted key
    def multi_key_sort(records: list[dict], *keys: str) -> list[dict]:
        """Sort records by multiple keys using partial."""
        key_fn = functools.partial(
            lambda ks, r: tuple(r[k] for k in ks), keys
        )
        return sorted(records, key=key_fn)

    data = [
        {"name": "Bob",   "dept": "Eng",  "age": 30},
        {"name": "Alice", "dept": "HR",   "age": 25},
        {"name": "Carol", "dept": "Eng",  "age": 28},
        {"name": "Dave",  "dept": "HR",   "age": 35},
    ]
    sorted_data = multi_key_sort(data, "dept", "age")
    print("  Sorted by dept then age:")
    for r in sorted_data:
        print(f"    {r}")


# =========================================================================== #
#  3. functools.lru_cache                                                       #
# =========================================================================== #

def demo_lru_cache() -> None:
    print("\n--- functools.lru_cache ---")

    # Classic: Fibonacci without cache (exponential) vs with cache (linear)
    @functools.lru_cache(maxsize=None)    # maxsize=None → unbounded cache
    def fib(n: int) -> int:
        if n <= 1:
            return n
        return fib(n - 1) + fib(n - 2)

    start = time.perf_counter()
    result = fib(35)
    elapsed = time.perf_counter() - start
    print(f"  fib(35) = {result}  ({elapsed * 1_000:.3f} ms, cached)")
    print(f"  Cache info: {fib.cache_info()}")

    # cache is per-function; clear with cache_clear()
    fib.cache_clear()
    print(f"  After cache_clear: {fib.cache_info()}")

    # functools.cache = lru_cache(maxsize=None) shorthand (Python 3.9+)
    @functools.cache
    def pascal(row: int, col: int) -> int:
        """Pascal's triangle — cache prevents re-computing shared sub-problems."""
        if col == 0 or col == row:
            return 1
        return pascal(row - 1, col - 1) + pascal(row - 1, col)

    triangle = [[pascal(r, c) for c in range(r + 1)] for r in range(6)]
    print("  Pascal's triangle (6 rows):")
    for row in triangle:
        print(f"    {row}")

    # Bounded cache: evicts LRU entries when full
    @functools.lru_cache(maxsize=4)
    def slow_op(n: int) -> int:
        time.sleep(0.001)
        return n * n

    for i in [1, 2, 3, 4, 1, 2, 5]:   # 5 forces eviction of 3 or 4
        slow_op(i)
    print(f"  lru_cache(4) info after 7 calls: {slow_op.cache_info()}")


# =========================================================================== #
#  4. itertools                                                                 #
# =========================================================================== #

def demo_itertools() -> None:
    print("\n--- itertools ---")

    # ---- chain: flatten multiple iterables ----
    chained = list(itertools.chain([1, 2], [3, 4], [5]))
    print(f"  chain([1,2],[3,4],[5]):         {chained}")

    # chain.from_iterable: flatten one level of nesting
    nested = [[1, 2], [3, 4], [5, 6]]
    flat = list(itertools.chain.from_iterable(nested))
    print(f"  chain.from_iterable({nested}): {flat}")

    # ---- product: Cartesian product ----
    suits = ["♠", "♥", "♦", "♣"]
    ranks = ["A", "K", "Q"]
    hand  = list(itertools.product(ranks, suits))
    print(f"  product(ranks, suits) — {len(hand)} cards, first 5: {hand[:5]}")

    # repeat kwarg: e.g. 3-digit binary numbers
    binary_triples = list(itertools.product([0, 1], repeat=3))
    print(f"  product([0,1], repeat=3): {binary_triples}")

    # ---- combinations / combinations_with_replacement ----
    items = ["A", "B", "C", "D"]
    combos2 = list(itertools.combinations(items, 2))
    print(f"  combinations({items}, 2): {combos2}")

    perms2 = list(itertools.permutations(items, 2))
    print(f"  permutations({items}, 2) — {len(perms2)} items, first 4: {perms2[:4]}")

    combos_rep = list(itertools.combinations_with_replacement(["x", "y"], 2))
    print(f"  combinations_with_replacement(['x','y'], 2): {combos_rep}")

    # ---- groupby: group consecutive elements by key ----
    # NOTE: input must be sorted by the key for groupby to work correctly
    data = [
        {"dept": "Eng",  "name": "Alice"},
        {"dept": "Eng",  "name": "Bob"},
        {"dept": "HR",   "name": "Carol"},
        {"dept": "HR",   "name": "Dave"},
        {"dept": "Legal","name": "Eve"},
    ]
    data_sorted = sorted(data, key=lambda r: r["dept"])
    grouped = {
        dept: [r["name"] for r in members]
        for dept, members in itertools.groupby(data_sorted, key=lambda r: r["dept"])
    }
    print(f"  groupby(dept): {grouped}")

    # ---- islice: lazy slicing ----
    naturals = itertools.count(1)  # infinite: 1, 2, 3, ...
    first_10 = list(itertools.islice(naturals, 10))
    print(f"  islice(count(1), 10): {first_10}")

    evens = itertools.islice(itertools.count(0, 2), 5)
    print(f"  First 5 evens via count+islice: {list(evens)}")

    # ---- takewhile / dropwhile ----
    nums = [2, 4, 6, 7, 8, 10]
    taken   = list(itertools.takewhile(lambda x: x % 2 == 0, nums))
    dropped = list(itertools.dropwhile(lambda x: x % 2 == 0, nums))
    print(f"  takewhile(even, {nums}):  {taken}")
    print(f"  dropwhile(even, {nums}): {dropped}")

    # ---- accumulate: running totals / products ----
    values = [1, 2, 3, 4, 5]
    running_sum  = list(itertools.accumulate(values))
    running_prod = list(itertools.accumulate(values, operator.mul))
    print(f"  accumulate({values}): {running_sum}")
    print(f"  accumulate(mul):      {running_prod}")

    # ---- zip_longest: fill shorter iterables ----
    a = [1, 2, 3]
    b = ["a", "b"]
    zipped = list(itertools.zip_longest(a, b, fillvalue="-"))
    print(f"  zip_longest({a}, {b}): {zipped}")

    # ---- starmap: apply function to unpacked tuples ----
    pairs = [(2, 3), (4, 2), (10, 0.5)]
    powered = list(itertools.starmap(operator.pow, pairs))
    print(f"  starmap(pow, {pairs}): {powered}")

    # ---- pairwise (Python 3.10+): sliding window of 2 ----
    try:
        seq = [1, 2, 3, 4, 5]
        pairs_seq = list(itertools.pairwise(seq))
        print(f"  pairwise({seq}): {pairs_seq}")
    except AttributeError:
        print("  pairwise: requires Python 3.10+")

    # ---- tee: duplicate an iterator ----
    source = iter(range(5))
    gen1, gen2 = itertools.tee(source, 2)
    print(f"  tee: gen1={list(gen1)}, gen2={list(gen2)}")


# =========================================================================== #
#  5. operator module                                                           #
# =========================================================================== #

def demo_operator() -> None:
    print("\n--- operator module ---")

    # Arithmetic operators as functions
    ops = [
        ("add",       operator.add,       10, 3),
        ("sub",       operator.sub,       10, 3),
        ("mul",       operator.mul,       10, 3),
        ("truediv",   operator.truediv,   10, 3),
        ("floordiv",  operator.floordiv,  10, 3),
        ("mod",       operator.mod,       10, 3),
        ("pow",       operator.pow,       10, 3),
    ]
    for name, fn, a, b in ops:
        print(f"  operator.{name}({a}, {b}) = {fn(a, b):.4g}")

    # Comparison operators
    print()
    print(f"  lt(3, 5) = {operator.lt(3, 5)}")
    print(f"  ge(5, 5) = {operator.ge(5, 5)}")
    print(f"  eq(3, 3) = {operator.eq(3, 3)}")

    # itemgetter: faster and more expressive than lambda for key extraction
    records = [
        {"name": "Charlie", "age": 30},
        {"name": "Alice",   "age": 25},
        {"name": "Bob",     "age": 35},
    ]
    by_name = sorted(records, key=operator.itemgetter("name"))
    by_age  = sorted(records, key=operator.itemgetter("age"))
    print(f"\n  Sorted by name: {[r['name'] for r in by_name]}")
    print(f"  Sorted by age:  {[r['name'] for r in by_age]}")

    # itemgetter with multiple keys
    employees = [
        ("Alice", "Eng",  90000),
        ("Bob",   "HR",   80000),
        ("Carol", "Eng",  85000),
        ("Dave",  "HR",   75000),
    ]
    by_dept_salary = sorted(employees, key=operator.itemgetter(1, 2))
    print(f"\n  Sorted by dept then salary: {by_dept_salary}")

    # attrgetter: extract attributes from objects
    from dataclasses import dataclass

    @dataclass
    class Point:
        x: float
        y: float

    points = [Point(3, 1), Point(1, 4), Point(2, 2)]
    by_x = sorted(points, key=operator.attrgetter("x"))
    print(f"\n  Points sorted by x: {[(p.x, p.y) for p in by_x]}")

    # methodcaller: call a named method on each object
    strings = ["hello", "WORLD", "Python"]
    lower_all = list(map(operator.methodcaller("lower"), strings))
    print(f"\n  methodcaller('lower'): {lower_all}")

    words = ["  hello  ", "  world  ", "  python  "]
    stripped_upper = list(map(
        lambda s: operator.methodcaller("upper")(operator.methodcaller("strip")(s)),
        words,
    ))
    print(f"  strip+upper: {stripped_upper}")

    # Using operator in reduce for clean aggregation
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    flat    = functools.reduce(operator.add, matrix)   # list + list concatenation
    print(f"\n  reduce(operator.add, matrix): {flat}")

    numbers = [3, 1, 4, 1, 5, 9, 2, 6]
    total   = functools.reduce(operator.add, numbers)
    print(f"  reduce(operator.add, {numbers}): {total}")


# =========================================================================== #
#  Demo                                                                         #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Functional Tools Demos")
    print("=" * 55)

    demo_map_filter_reduce()
    demo_partial()
    demo_lru_cache()
    demo_itertools()
    demo_operator()
