# Section 05 — Testing

## Why Test?

Tests give you confidence that your code does what you intend, and that
changes don't break existing behaviour. Good tests act as living documentation.

## Testing Stack

| Tool | Purpose |
|---|---|
| `pytest` | Test runner, fixtures, parametrize, marks |
| `unittest.mock` | Mocking, patching, spying |
| `pytest-asyncio` | Testing async/await code |
| `coverage` | Measure which lines are tested |

## Learning Objectives

### 1. test_basics.py — pytest fundamentals
- Writing test functions (no class required, but class-based works too)
- `@pytest.fixture` — reusable setup/teardown
- `@pytest.mark.parametrize` — table-driven tests
- `@pytest.mark.skip` / `skipif` — conditional skipping
- `@pytest.mark.xfail` — expected failures
- `tmp_path` — pytest built-in fixture for temporary directories
- `capsys` — capture stdout/stderr
- `monkeypatch` — patch environment variables, attributes, builtins

### 2. test_mocking.py — unittest.mock
- `Mock` vs `MagicMock` — when to use each
- `@patch` decorator — replace attributes for the duration of a test
- `patch.object` — patch a specific object's attribute
- `side_effect` — raise exceptions or return sequences of values
- `return_value` — set what a mock returns
- `assert_called_with` / `assert_called_once_with`
- `call_count`, `call_args_list`
- `spec=` — constrain a mock to a real interface

### 3. test_async.py — pytest-asyncio
- `@pytest.mark.asyncio` — mark an async test
- `async` fixtures
- Mocking `async` functions with `AsyncMock`
- Testing coroutines, tasks, and timeouts

### 4. conftest.py — shared fixtures
- Project-scoped fixtures available to all test files
- Database session mock
- Sample data factory
- Temporary file structure

## Testing Best Practices

1. **Arrange-Act-Assert (AAA)** — separate setup, execution, and verification
2. **One assertion per logical unit** — don't test multiple things in one test
3. **Test behaviour, not implementation** — test what, not how
4. **Fast tests** — mock external dependencies (DB, network, filesystem)
5. **Deterministic** — tests should not depend on order or external state
6. **Descriptive names** — `test_user_login_with_invalid_password_returns_401`
7. **Coverage** — aim for high coverage, but don't blindly chase 100%

## Running

```bash
# Run all tests
pytest 05_testing/

# Verbose output
pytest 05_testing/ -v

# Run specific file
pytest 05_testing/test_basics.py

# Run tests matching a name pattern
pytest 05_testing/ -k "login"

# Show coverage
pytest 05_testing/ --cov=. --cov-report=term-missing

# Run only fast tests (no slow mark)
pytest 05_testing/ -m "not slow"
```

## Further Reading

- [pytest docs](https://docs.pytest.org/)
- [unittest.mock docs](https://docs.python.org/3/library/unittest.mock.html)
- [pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [Real Python: pytest guide](https://realpython.com/pytest-python-testing/)
