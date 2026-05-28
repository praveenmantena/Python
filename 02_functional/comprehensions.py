"""
comprehensions.py — Concise data transformations with comprehensions.

Topics covered:
1. List comprehensions          — filtering and transforming sequences
2. Dict comprehensions          — building mappings concisely
3. Set comprehensions           — deduplication + transformation
4. Nested comprehensions        — matrix operations and flattening
5. Conditional comprehensions   — inline if/else logic
6. Walrus operator (:=)         — avoiding redundant computation
"""

from __future__ import annotations

import re
import string
from collections import Counter
from typing import Any


# =========================================================================== #
#  Helper data                                                                  #
# =========================================================================== #

WORDS = [
    "apple", "banana", "cherry", "apple", "date", "banana",
    "elderberry", "fig", "apple", "cherry", "grape",
]

MATRIX_A = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9],
]

STUDENTS = [
    {"name": "Alice",   "grade": 92, "subject": "Math"},
    {"name": "Bob",     "grade": 78, "subject": "Science"},
    {"name": "Charlie", "grade": 85, "subject": "Math"},
    {"name": "Diana",   "grade": 95, "subject": "Science"},
    {"name": "Eve",     "grade": 60, "subject": "Math"},
]


# =========================================================================== #
#  1. List Comprehensions                                                       #
# =========================================================================== #

def demo_list_comprehensions() -> None:
    print("\n--- List Comprehensions ---")

    # Basic transform
    squares = [x ** 2 for x in range(1, 11)]
    print(f"  Squares 1–10:      {squares}")

    # With filter
    even_squares = [x ** 2 for x in range(1, 11) if x % 2 == 0]
    print(f"  Even squares:      {even_squares}")

    # String transformation
    words = ["hello", "world", "python"]
    title_words = [w.title() for w in words]
    print(f"  Title-cased:       {title_words}")

    # Extracting from objects
    passing = [s["name"] for s in STUDENTS if s["grade"] >= 80]
    print(f"  Passing students:  {passing}")

    # Unpacking tuples in comprehension
    pairs = [(1, "a"), (2, "b"), (3, "c")]
    doubled = [f"{n}{c}{n}{c}" for n, c in pairs]
    print(f"  Doubled pairs:     {doubled}")


# =========================================================================== #
#  2. Dict Comprehensions                                                       #
# =========================================================================== #

def demo_dict_comprehensions() -> None:
    print("\n--- Dict Comprehensions ---")

    # Basic: sequence → dict
    square_map = {x: x ** 2 for x in range(1, 6)}
    print(f"  Square map:         {square_map}")

    # Inverting a dict (assumes unique values)
    original = {"a": 1, "b": 2, "c": 3}
    inverted = {v: k for k, v in original.items()}
    print(f"  Inverted dict:      {inverted}")

    # Filter entries while building new dict
    high_scorers = {s["name"]: s["grade"] for s in STUDENTS if s["grade"] >= 85}
    print(f"  High scorers:       {high_scorers}")

    # Group by key using comprehension + set
    subjects = {s["subject"] for s in STUDENTS}                          # unique subjects
    grouped = {
        subj: [s["name"] for s in STUDENTS if s["subject"] == subj]
        for subj in subjects
    }
    print(f"  Grouped by subject: {grouped}")

    # Word frequency dict (elegant alternative to Counter)
    freq = {word: WORDS.count(word) for word in set(WORDS)}
    print(f"  Word frequencies:   {dict(sorted(freq.items()))}")

    # Normalising string keys (lower, strip)
    raw_config = {"  HOST  ": "localhost", " PORT ": "5432", "DB": "mydb"}
    clean_config = {k.strip().lower(): v for k, v in raw_config.items()}
    print(f"  Cleaned config:     {clean_config}")


# =========================================================================== #
#  3. Set Comprehensions                                                        #
# =========================================================================== #

def demo_set_comprehensions() -> None:
    print("\n--- Set Comprehensions ---")

    # Unique squares
    nums = [1, -1, 2, -2, 3, -3, 4]
    unique_squares = {x ** 2 for x in nums}
    print(f"  Unique squares of {nums}: {sorted(unique_squares)}")

    # Letters present in a sentence (deduplication)
    sentence = "the quick brown fox jumps over the lazy dog"
    letters = {ch for ch in sentence if ch.isalpha()}
    print(f"  Unique letters: {len(letters)} (all 26? {letters == set(string.ascii_lowercase)})")

    # Common elements between two iterables using set comprehension
    list_a = [1, 2, 3, 4, 5, 6]
    list_b = [4, 5, 6, 7, 8, 9]
    common = {x for x in list_a if x in list_b}
    print(f"  Common elements:   {sorted(common)}")

    # Vowels only
    text = "Generator expressions are memory efficient"
    vowels_used = {ch.lower() for ch in text if ch.lower() in "aeiou"}
    print(f"  Vowels used: {sorted(vowels_used)}")


# =========================================================================== #
#  4. Nested Comprehensions                                                     #
# =========================================================================== #

def demo_nested_comprehensions() -> None:
    print("\n--- Nested Comprehensions ---")

    # Flatten a 2-D matrix
    flat = [cell for row in MATRIX_A for cell in row]
    print(f"  Flatten matrix:    {flat}")

    # Transpose a matrix (rows become columns)
    rows, cols = len(MATRIX_A), len(MATRIX_A[0])
    transposed = [[MATRIX_A[r][c] for r in range(rows)] for c in range(cols)]
    print(f"  Transposed matrix:")
    for row in transposed:
        print(f"    {row}")

    # Multiplication table (5×5)
    table = [[i * j for j in range(1, 6)] for i in range(1, 6)]
    print("  5×5 multiplication table:")
    for row in table:
        print("    " + "  ".join(f"{v:3}" for v in row))

    # All (x, y) pairs where x ≠ y from two lists
    xs = [1, 2, 3]
    ys = [1, 2, 3]
    pairs = [(x, y) for x in xs for y in ys if x != y]
    print(f"  Pairs where x≠y:   {pairs}")

    # Flatten nested word lists and count length > 4
    chapters = [
        ["the", "quick", "brown", "fox"],
        ["jumps", "over", "lazy"],
        ["dog", "and", "cat", "elephant"],
    ]
    long_words = [w for chapter in chapters for w in chapter if len(w) > 4]
    print(f"  Words with len>4:  {long_words}")


# =========================================================================== #
#  5. Conditional Comprehensions (inline if/else)                               #
# =========================================================================== #

def demo_conditional_comprehensions() -> None:
    print("\n--- Conditional Comprehensions ---")

    # Ternary in the value position (transform-based condition)
    numbers = range(-5, 6)
    abs_values = [x if x >= 0 else -x for x in numbers]
    print(f"  Manual abs():      {abs_values}")

    # Grade letter mapping
    grades = [45, 55, 65, 75, 85, 95]
    letters = [
        "A" if g >= 90 else
        "B" if g >= 80 else
        "C" if g >= 70 else
        "D" if g >= 60 else
        "F"
        for g in grades
    ]
    print(f"  Grades {grades}")
    print(f"  Letters {letters}")

    # Normalise values: clamp to [0, 100]
    raw = [-10, 0, 50, 100, 150]
    clamped = [max(0, min(100, v)) for v in raw]
    print(f"  Clamped {raw} → {clamped}")

    # FizzBuzz in one line
    fizzbuzz = [
        "FizzBuzz" if i % 15 == 0 else
        "Fizz"     if i % 3  == 0 else
        "Buzz"     if i % 5  == 0 else
        str(i)
        for i in range(1, 21)
    ]
    print(f"  FizzBuzz(1-20): {fizzbuzz}")

    # Filter-then-transform: only transform items that pass the filter
    data = ["123", "abc", "456", "78x", "90"]
    numeric_doubled = [int(s) * 2 for s in data if s.isdigit()]
    print(f"  Numeric doubled:   {numeric_doubled}")


# =========================================================================== #
#  6. Walrus Operator (:=)                                                      #
# =========================================================================== #

def demo_walrus_operator() -> None:
    print("\n--- Walrus Operator (:=) ---")

    # Without walrus: must call expensive function twice
    import math
    numbers = [1, 4, 9, 16, 25, 36, 49]

    # BAD pattern (sqrt called twice per item):
    # large_roots_bad = [math.sqrt(x) for x in numbers if math.sqrt(x) > 4]

    # GOOD: compute once, assign, filter and use in the same expression
    large_roots = [root for x in numbers if (root := math.sqrt(x)) > 4]
    print(f"  Roots > 4 (walrus): {[round(r, 2) for r in large_roots]}")

    # String matching: avoid calling re.match twice
    patterns = ["foo123", "bar456", "baz", "qux789", "nope"]
    matches = [m.group() for s in patterns if (m := re.search(r"\d+", s))]
    print(f"  Numeric suffixes:  {matches}")

    # Word filtering: only include long words, capturing length
    words = "the quick brown fox jumps over the lazy dog".split()
    long = [(w, length) for w in words if (length := len(w)) >= 4]
    print(f"  Words with len≥4:  {long}")

    # Building running total inside a comprehension (side-effecting walrus)
    total = 0
    cumulative = [total := total + x for x in range(1, 6)]
    print(f"  Cumulative sums:   {cumulative}")

    # Walrus in while loop (classic pattern)
    import io
    fake_stream = io.StringIO("line one\nline two\nline three\n")
    lines = []
    while line := fake_stream.readline():
        lines.append(line.strip())
    print(f"  Lines read:        {lines}")


# =========================================================================== #
#  Bonus: Real-world comprehension patterns                                     #
# =========================================================================== #

def word_frequency(text: str) -> dict[str, int]:
    """Build a word-frequency dict using a dict comprehension."""
    words = re.findall(r"[a-z]+", text.lower())
    return {word: words.count(word) for word in set(words)}


def csv_to_dicts(csv_text: str) -> list[dict[str, str]]:
    """Parse a simple CSV into a list of dicts using comprehensions."""
    lines = [line.strip() for line in csv_text.strip().splitlines() if line.strip()]
    if not lines:
        return []
    headers = [h.strip() for h in lines[0].split(",")]
    return [
        {header: value.strip() for header, value in zip(headers, row.split(","))}
        for row in lines[1:]
    ]


def pivot_table(records: list[dict], key: str, value_key: str) -> dict[str, list[Any]]:
    """Group `value_key` values by `key` — pure comprehension version."""
    keys = {r[key] for r in records}
    return {k: [r[value_key] for r in records if r[key] == k] for k in keys}


# =========================================================================== #
#  Demo                                                                         #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Comprehension Demos")
    print("=" * 55)

    demo_list_comprehensions()
    demo_dict_comprehensions()
    demo_set_comprehensions()
    demo_nested_comprehensions()
    demo_conditional_comprehensions()
    demo_walrus_operator()

    print("\n--- Real-world patterns ---")

    text = "to be or not to be that is the question to be"
    freq = word_frequency(text)
    print(f"  Word freq: {dict(sorted(freq.items(), key=lambda x: -x[1])[:6])}")

    csv = """name, grade, subject
Alice, 92, Math
Bob, 78, Science
Charlie, 85, Math"""
    rows = csv_to_dicts(csv)
    print(f"  CSV rows: {rows}")

    pivot = pivot_table(STUDENTS, key="subject", value_key="name")
    print(f"  Pivot by subject: {dict(sorted(pivot.items()))}")
