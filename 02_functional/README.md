# Section 02 — Functional Programming

## Learning Objectives

By the end of this section you will understand Python's functional programming tools and when to reach for them.

### 1. decorators.py — Higher-order functions as decorators
- `@timer` — wrap any function to measure and log execution time
- `@retry(max_attempts, delay)` — exponential backoff retry decorator
- `@memoize` — LRU cache implemented from scratch with `OrderedDict`
- `@validate_args` — type-checking decorator using `inspect` and type hints

### 2. generators.py — Lazy evaluation with generators
- Why generators save memory vs building full lists
- `yield` vs `return`
- Infinite sequences with `yield`
- Generator pipelines: chaining `(g for g in gen)` expressions
- `yield from` for delegation

### 3. lambdas_map_filter.py — Functional tools
- `lambda` for inline key functions (`sorted`, `max`, `min`)
- `map()` and `filter()` vs list comprehensions (when each is clearer)
- `functools.reduce()` for fold/accumulate operations
- `functools.partial()` for argument pre-binding

### 4. comprehensions.py — Concise data transformations
- List, dict, set, and generator comprehensions
- Nested comprehensions for matrix operations
- Flattening nested structures
- Walrus operator (`:=`) to avoid redundant computation
- Word frequency counters and grouping by key

## Key Mental Models

| Tool | When to use |
|---|---|
| Decorator | Cross-cutting concerns (logging, retry, auth) |
| Generator | Large/infinite sequences, streaming pipelines |
| `map`/`filter` | Apply function to every item, keep matching items |
| `partial` | Pre-configure a function for repeated calling |
| Comprehension | Concise transformations of known-size collections |

## Running

```bash
python 02_functional/decorators.py
python 02_functional/generators.py
python 02_functional/lambdas_map_filter.py
python 02_functional/comprehensions.py
```

## Further Reading

- [functools module](https://docs.python.org/3/library/functools.html)
- [itertools module](https://docs.python.org/3/library/itertools.html)
- [PEP 289 — Generator Expressions](https://peps.python.org/pep-0289/)
- [PEP 572 — Walrus Operator](https://peps.python.org/pep-0572/)
