"""
conftest.py — Shared pytest fixtures available to all test files in this directory.

Fixtures defined here are automatically discovered by pytest — no imports needed.
"""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Generator
from unittest.mock import MagicMock, patch

import pytest


# =========================================================================== #
#  Domain models used across tests                                             #
# =========================================================================== #

@dataclass
class User:
    id: int
    name: str
    email: str
    role: str = "user"
    active: bool = True


@dataclass
class Product:
    id: int
    name: str
    price: float
    stock: int = 0
    tags: list[str] = field(default_factory=list)


@dataclass
class Order:
    id: int
    user_id: int
    items: list[dict]
    status: str = "pending"

    @property
    def total(self) -> float:
        return sum(item["price"] * item["qty"] for item in self.items)


# =========================================================================== #
#  Temporary directory fixtures                                                #
# =========================================================================== #

@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    """
    Provides a temporary directory that is automatically cleaned up after each test.
    Uses pytest's built-in tmp_path fixture under the hood.
    """
    return tmp_path


@pytest.fixture
def populated_temp_dir(tmp_path: Path) -> Path:
    """
    Temporary directory pre-populated with a realistic file structure.

    Layout:
        tmp/
          src/
            main.py
            utils.py
          tests/
            test_main.py
          config.json
          README.txt
    """
    src = tmp_path / "src"
    tests_dir = tmp_path / "tests"
    src.mkdir()
    tests_dir.mkdir()

    (src / "main.py").write_text('print("hello")\n')
    (src / "utils.py").write_text("def helper(): return 42\n")
    (tests_dir / "test_main.py").write_text("def test_placeholder(): pass\n")
    (tmp_path / "config.json").write_text('{"debug": false, "version": "1.0"}\n')
    (tmp_path / "README.txt").write_text("Sample project\n")

    return tmp_path


# =========================================================================== #
#  Mock database session                                                       #
# =========================================================================== #

class MockDatabase:
    """
    In-memory mock database that supports basic CRUD operations.
    Mimics a SQLAlchemy Session interface.
    """

    def __init__(self) -> None:
        self._store: dict[str, dict[int, Any]] = {}
        self._id_counter = 1
        self.committed = False
        self.rolled_back = False
        self.closed = False
        self.query_log: list[str] = []

    def _table(self, model_class: type) -> dict[int, Any]:
        key = model_class.__name__
        if key not in self._store:
            self._store[key] = {}
        return self._store[key]

    def add(self, obj: Any) -> None:
        table = self._table(type(obj))
        if not hasattr(obj, "id") or obj.id is None:
            obj.id = self._id_counter
            self._id_counter += 1
        table[obj.id] = obj
        self.query_log.append(f"INSERT {type(obj).__name__}(id={obj.id})")

    def get(self, model_class: type, id: int) -> Any | None:
        self.query_log.append(f"SELECT {model_class.__name__} WHERE id={id}")
        return self._table(model_class).get(id)

    def query(self, model_class: type) -> "MockQuery":
        return MockQuery(self._table(model_class), self.query_log, model_class.__name__)

    def delete(self, obj: Any) -> None:
        table = self._table(type(obj))
        table.pop(getattr(obj, "id", None), None)
        self.query_log.append(f"DELETE {type(obj).__name__}(id={obj.id})")

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True

    def close(self) -> None:
        self.closed = True

    def __enter__(self) -> "MockDatabase":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class MockQuery:
    def __init__(self, table: dict, log: list[str], name: str) -> None:
        self._table = table
        self._log = log
        self._name = name
        self._filters: list[Any] = []

    def filter_by(self, **kwargs: Any) -> "MockQuery":
        self._filters.append(kwargs)
        return self

    def all(self) -> list[Any]:
        self._log.append(f"SELECT ALL {self._name} WHERE {self._filters}")
        result = list(self._table.values())
        for flt in self._filters:
            result = [
                obj for obj in result
                if all(getattr(obj, k, None) == v for k, v in flt.items())
            ]
        return result

    def first(self) -> Any | None:
        items = self.all()
        return items[0] if items else None

    def count(self) -> int:
        return len(self.all())


@pytest.fixture
def db() -> Generator[MockDatabase, None, None]:
    """
    Yields a fresh MockDatabase for each test.
    Automatically rolls back on failure.
    """
    database = MockDatabase()
    try:
        yield database
    except Exception:
        database.rollback()
        raise
    finally:
        database.close()


@pytest.fixture
def db_with_users(db: MockDatabase) -> MockDatabase:
    """Database pre-seeded with sample users."""
    db.add(User(id=1, name="Alice",   email="alice@example.com", role="admin"))
    db.add(User(id=2, name="Bob",     email="bob@example.com",   role="user"))
    db.add(User(id=3, name="Charlie", email="charlie@example.com", role="user", active=False))
    db.committed = False   # reset after seeding
    return db


# =========================================================================== #
#  Sample data factory                                                         #
# =========================================================================== #

class DataFactory:
    """
    Factory for generating test data.
    Auto-increments IDs to avoid collisions across tests.
    """

    _counters: dict[str, int] = {}

    @classmethod
    def _next_id(cls, name: str) -> int:
        cls._counters[name] = cls._counters.get(name, 0) + 1
        return cls._counters[name]

    @classmethod
    def reset(cls) -> None:
        cls._counters.clear()

    def user(self, **overrides: Any) -> User:
        n = self._next_id("user")
        defaults = dict(
            id=n,
            name=f"User-{n}",
            email=f"user{n}@example.com",
            role="user",
            active=True,
        )
        return User(**{**defaults, **overrides})

    def product(self, **overrides: Any) -> Product:
        n = self._next_id("product")
        defaults = dict(
            id=n,
            name=f"Product-{n}",
            price=round(9.99 + n * 5, 2),
            stock=10 * n,
            tags=["tag1", "tag2"],
        )
        return Product(**{**defaults, **overrides})

    def order(self, user_id: int = 1, n_items: int = 2, **overrides: Any) -> Order:
        n = self._next_id("order")
        items = [
            {"product_id": i, "name": f"Item-{i}", "price": 10.0 * i, "qty": 1}
            for i in range(1, n_items + 1)
        ]
        defaults = dict(id=n, user_id=user_id, items=items, status="pending")
        return Order(**{**defaults, **overrides})


@pytest.fixture
def factory() -> Generator[DataFactory, None, None]:
    """
    Provides a DataFactory instance with clean ID counters per test.
    """
    DataFactory.reset()
    yield DataFactory()
    DataFactory.reset()


# =========================================================================== #
#  Environment / configuration fixtures                                        #
# =========================================================================== #

@pytest.fixture
def env_vars(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """
    Set a standard set of environment variables for tests that need them.
    Automatically reverted after each test.
    """
    env = {
        "APP_ENV":     "test",
        "DB_URL":      "sqlite:///:memory:",
        "SECRET_KEY":  "test-secret-key-not-for-production",
        "DEBUG":       "true",
        "PORT":        "8080",
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return env


@pytest.fixture
def config_file(tmp_path: Path) -> Path:
    """Creates a temporary config.json file."""
    import json
    config = {
        "database": {"host": "localhost", "port": 5432, "name": "testdb"},
        "cache": {"ttl": 300, "max_size": 1000},
        "features": {"new_ui": True, "beta_api": False},
    }
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config, indent=2))
    return path


# =========================================================================== #
#  Misc utilities                                                              #
# =========================================================================== #

@pytest.fixture
def capture_logs():
    """
    Fixture that captures Python logging output during a test.
    Returns the list of captured LogRecord objects.
    """
    import logging
    records: list[logging.LogRecord] = []

    class ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record)

    handler = ListHandler()
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    yield records
    root_logger.removeHandler(handler)
