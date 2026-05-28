# Python Learning Repository

A comprehensive, hands-on Python learning resource covering modern Python 3.10+ features with real, runnable examples.

## Prerequisites

- Python 3.10 or higher
- pip (for installing dependencies)

Check your version:
```bash
python --version
```

## Setup

```bash
# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Learning Path

Work through the sections in order for a structured learning experience, or jump to any section based on your interests.

### Section 01 — Object-Oriented Programming
Core OOP concepts: classes, inheritance, abstract classes, dataclasses, and magic methods.

```bash
python 01_oop/classes_basics.py
python 01_oop/inheritance.py
python 01_oop/abstract_classes.py
python 01_oop/dataclasses_example.py
python 01_oop/magic_methods.py
```

### Section 02 — Functional Programming
Decorators, generators, lambdas, map/filter, and comprehensions.

```bash
python 02_functional/decorators.py
python 02_functional/generators.py
python 02_functional/lambdas_map_filter.py
python 02_functional/comprehensions.py
```

### Section 03 — Async / Await
asyncio fundamentals, concurrent HTTP requests, task management.

```bash
python 03_async/asyncio_basics.py
python 03_async/async_http.py       # requires aiohttp
python 03_async/concurrent_tasks.py
```

### Section 04 — Design Patterns
Singleton, Factory, Observer, and Strategy patterns in Python.

```bash
python 04_design_patterns/singleton.py
python 04_design_patterns/factory.py
python 04_design_patterns/observer.py
python 04_design_patterns/strategy.py
```

### Section 05 — Testing with pytest
Unit tests, fixtures, mocking, and parametrize.

```bash
pytest 05_testing/ -v
pytest 05_testing/test_basics.py -v
pytest 05_testing/test_mocking.py -v
```

### Section 06 — Data Structures
Python's collections module and classic algorithms.

```bash
python 06_data_structures/collections_examples.py
python 06_data_structures/algorithms.py
```

### Section 07 — Advanced Python
Metaclasses, context managers, and type hints (Python 3.10+).

```bash
python 07_advanced/metaclasses.py
python 07_advanced/context_managers.py
python 07_advanced/type_hints.py
```

## Repository Structure

```
Python/
├── README.md
├── requirements.txt
├── .gitignore
├── 01_oop/
│   ├── README.md
│   ├── classes_basics.py
│   ├── inheritance.py
│   ├── abstract_classes.py
│   ├── dataclasses_example.py
│   └── magic_methods.py
├── 02_functional/
│   ├── README.md
│   ├── decorators.py
│   ├── generators.py
│   ├── lambdas_map_filter.py
│   └── comprehensions.py
├── 03_async/
│   ├── README.md
│   ├── asyncio_basics.py
│   ├── async_http.py
│   └── concurrent_tasks.py
├── 04_design_patterns/
│   ├── README.md
│   ├── singleton.py
│   ├── factory.py
│   ├── observer.py
│   └── strategy.py
├── 05_testing/
│   ├── README.md
│   ├── conftest.py
│   ├── test_basics.py
│   └── test_mocking.py
├── 06_data_structures/
│   ├── README.md
│   ├── collections_examples.py
│   └── algorithms.py
└── 07_advanced/
    ├── README.md
    ├── metaclasses.py
    ├── context_managers.py
    └── type_hints.py
```

## Key Python 3.10+ Features Covered

- `X | Y` union type syntax
- Structural pattern matching (`match`/`case`)
- `TypeAlias`, `ParamSpec`, `TypeVarTuple`
- Improved error messages
- `@dataclass` with `slots=True`
- `tomllib` standard library module reference

## Running All Examples

```bash
# Run all runnable scripts
for f in $(find . -name "*.py" ! -path "*/test_*" ! -name "conftest.py"); do
    echo "=== $f ==="
    python "$f"
done

# Run all tests
pytest -v
```
