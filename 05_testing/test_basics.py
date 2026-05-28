"""
test_basics.py — pytest fundamentals.

Demonstrates:
- Plain test functions and test classes
- assert statements (pytest rewrites them for clear diffs)
- @pytest.fixture (setup/teardown, scope, yield)
- @pytest.mark.parametrize (table-driven tests)
- @pytest.mark.skip / skipif (conditional skipping)
- @pytest.mark.xfail (expected failures)
- tmp_path   (temporary filesystem paths)
- capsys     (capture stdout/stderr)
- monkeypatch (patch env vars, attributes, builtins)
- conftest fixtures (db, factory — defined in conftest.py)
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path
from typing import Any

import pytest

# Import our domain models (defined in conftest.py, shared via fixtures)
# We use them directly here for unit tests that don't need the db fixture.
from conftest import DataFactory, MockDatabase, Order, Product, User


# =========================================================================== #
#  Code Under Test (inline for demo — normally imported from your module)      #
# =========================================================================== #

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b


def parse_age(value: str) -> int:
    """Parse an age string; raises ValueError for non-positive or non-integer."""
    age = int(value)
    if age <= 0:
        raise ValueError(f"Age must be positive, got {age}")
    return age


def is_palindrome(s: str) -> bool:
    cleaned = "".join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]


def flatten(nested: list) -> list:
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result


class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance -= amount

    def transfer(self, target: "BankAccount", amount: float) -> None:
        self.withdraw(amount)
        target.deposit(amount)


# =========================================================================== #
#  1. Simple test functions                                                    #
# =========================================================================== #

def test_divide_basic():
    assert divide(10, 2) == 5.0


def test_divide_float_result():
    assert divide(7, 2) == 3.5


def test_divide_by_zero_raises():
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        divide(10, 0)


def test_divide_negative():
    assert divide(-10, 2) == -5.0
    assert divide(10, -2) == -5.0
    assert divide(-10, -2) == 5.0


def test_is_palindrome_simple():
    assert is_palindrome("racecar") is True
    assert is_palindrome("hello") is False


def test_is_palindrome_with_spaces():
    assert is_palindrome("A man a plan a canal Panama") is True


def test_is_palindrome_empty():
    assert is_palindrome("") is True


def test_flatten_shallow():
    assert flatten([1, 2, 3]) == [1, 2, 3]


def test_flatten_nested():
    assert flatten([1, [2, 3], [4, [5, 6]]]) == [1, 2, 3, 4, 5, 6]


def test_flatten_deeply_nested():
    assert flatten([[[1]], [[2]], [[[3]]]]) == [1, 2, 3]


# =========================================================================== #
#  2. Fixtures                                                                 #
# =========================================================================== #

@pytest.fixture
def account():
    """Local fixture: creates a fresh BankAccount for each test."""
    return BankAccount("Alice", balance=100.0)


@pytest.fixture
def funded_accounts():
    """Fixture with two accounts for transfer tests."""
    sender    = BankAccount("Alice", balance=500.0)
    recipient = BankAccount("Bob",   balance=100.0)
    return sender, recipient


@pytest.fixture(scope="module")
def expensive_resource():
    """
    Module-scoped fixture: created once for all tests in this file.
    Good for expensive setup (e.g., starting a server, loading a large file).
    """
    resource = {"data": list(range(1000)), "ready": True}
    yield resource
    # Teardown runs after all tests in the module
    resource["ready"] = False


def test_account_initial_balance(account: BankAccount):
    assert account.balance == 100.0


def test_account_deposit(account: BankAccount):
    account.deposit(50.0)
    assert account.balance == 150.0


def test_account_withdraw(account: BankAccount):
    account.withdraw(30.0)
    assert account.balance == 70.0


def test_account_withdraw_insufficient_funds(account: BankAccount):
    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(999.0)


def test_account_deposit_negative_raises(account: BankAccount):
    with pytest.raises(ValueError):
        account.deposit(-10.0)


def test_transfer(funded_accounts: tuple[BankAccount, BankAccount]):
    sender, recipient = funded_accounts
    sender.transfer(recipient, 200.0)
    assert sender.balance == 300.0
    assert recipient.balance == 300.0


def test_module_scoped_fixture(expensive_resource: dict):
    """Module-scoped fixture is the same object across all tests."""
    assert expensive_resource["ready"] is True
    assert len(expensive_resource["data"]) == 1000


# =========================================================================== #
#  3. @pytest.mark.parametrize                                                #
# =========================================================================== #

@pytest.mark.parametrize("a,b,expected", [
    (10, 2,  5.0),
    (7,  2,  3.5),
    (-6, 3, -2.0),
    (0,  5,  0.0),
    (1,  1,  1.0),
])
def test_divide_parametrized(a: float, b: float, expected: float):
    assert divide(a, b) == expected


@pytest.mark.parametrize("text,expected", [
    ("racecar",                    True),
    ("hello",                      False),
    ("A man a plan a canal Panama", True),
    ("Was it a car or a cat I saw", True),
    ("not a palindrome",           False),
    ("",                           True),
    ("a",                          True),
])
def test_palindrome_parametrized(text: str, expected: bool):
    assert is_palindrome(text) is expected


@pytest.mark.parametrize("value,expected", [
    ("25",  25),
    ("1",   1),
    ("100", 100),
])
def test_parse_age_valid(value: str, expected: int):
    assert parse_age(value) == expected


@pytest.mark.parametrize("value,error", [
    ("0",    ValueError),
    ("-5",   ValueError),
    ("abc",  ValueError),
    ("3.14", ValueError),
])
def test_parse_age_invalid(value: str, error: type[Exception]):
    with pytest.raises(error):
        parse_age(value)


# Parametrize with IDs for readable test names
@pytest.mark.parametrize("n,expected", [
    pytest.param(0,  1,   id="0!=1"),
    pytest.param(1,  1,   id="1!=1"),
    pytest.param(5,  120, id="5!=120"),
    pytest.param(10, 3628800, id="10!=3628800"),
])
def test_factorial(n: int, expected: int):
    assert math.factorial(n) == expected


# =========================================================================== #
#  4. Marks: skip, skipif, xfail                                              #
# =========================================================================== #

@pytest.mark.skip(reason="Feature not yet implemented")
def test_future_feature():
    assert False, "This should not run"


@pytest.mark.skipif(
    sys.platform == "win32",
    reason="POSIX path tests don't apply on Windows",
)
def test_posix_path():
    p = Path("/tmp/test")
    assert str(p).startswith("/")


@pytest.mark.skipif(
    sys.version_info < (3, 10),
    reason="match statement requires Python 3.10+",
)
def test_match_statement():
    command = "quit"
    match command:
        case "quit":
            result = "bye"
        case _:
            result = "unknown"
    assert result == "bye"


@pytest.mark.xfail(reason="Known bug: negative exponents not handled")
def test_known_bug():
    """This test is expected to fail — we track it as xfail."""
    result = divide(1, 0.0)   # ZeroDivisionError — known issue
    assert result == float("inf")


@pytest.mark.xfail(strict=True, reason="Must always fail until bug is fixed")
def test_strict_xfail():
    raise NotImplementedError("Not yet implemented")


# =========================================================================== #
#  5. tmp_path — temporary filesystem                                         #
# =========================================================================== #

def test_write_and_read_file(tmp_path: Path):
    """tmp_path is a Path to a unique temporary directory per test."""
    file = tmp_path / "hello.txt"
    file.write_text("Hello, pytest!")
    assert file.read_text() == "Hello, pytest!"


def test_directory_structure(tmp_path: Path):
    subdir = tmp_path / "subdir"
    subdir.mkdir()
    (subdir / "file.txt").write_text("content")

    assert subdir.is_dir()
    assert (subdir / "file.txt").exists()
    assert len(list(tmp_path.iterdir())) == 1


def test_multiple_files(tmp_path: Path):
    files = [tmp_path / f"file_{i}.txt" for i in range(5)]
    for f in files:
        f.write_text(f"content of {f.name}")

    all_files = list(tmp_path.glob("*.txt"))
    assert len(all_files) == 5

    contents = [f.read_text() for f in sorted(all_files)]
    assert all("content of" in c for c in contents)


def test_populated_temp_dir_fixture(populated_temp_dir: Path):
    """Uses the shared fixture from conftest.py."""
    assert (populated_temp_dir / "src" / "main.py").exists()
    assert (populated_temp_dir / "config.json").exists()
    assert (populated_temp_dir / "README.txt").read_text() == "Sample project\n"


# =========================================================================== #
#  6. capsys — capture stdout/stderr                                          #
# =========================================================================== #

def greet(name: str) -> None:
    print(f"Hello, {name}!")


def warn(message: str) -> None:
    import sys
    print(f"WARNING: {message}", file=sys.stderr)


def test_capsys_stdout(capsys: pytest.CaptureFixture):
    greet("World")
    captured = capsys.readouterr()
    assert captured.out == "Hello, World!\n"
    assert captured.err == ""


def test_capsys_stderr(capsys: pytest.CaptureFixture):
    warn("low disk space")
    captured = capsys.readouterr()
    assert "WARNING" in captured.err
    assert "low disk space" in captured.err


def test_capsys_multiple_prints(capsys: pytest.CaptureFixture):
    greet("Alice")
    greet("Bob")
    captured = capsys.readouterr()
    lines = captured.out.strip().split("\n")
    assert lines == ["Hello, Alice!", "Hello, Bob!"]


# =========================================================================== #
#  7. monkeypatch — patching environment, attributes, builtins                #
# =========================================================================== #

def get_api_url() -> str:
    return os.environ.get("API_URL", "https://api.example.com")


def get_config() -> dict:
    return {
        "url": get_api_url(),
        "debug": os.environ.get("DEBUG", "false").lower() == "true",
    }


def test_monkeypatch_env_var(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("API_URL", "https://staging.example.com")
    assert get_api_url() == "https://staging.example.com"


def test_monkeypatch_delete_env_var(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("API_URL", "https://should-be-deleted.com")
    monkeypatch.delenv("API_URL")
    assert get_api_url() == "https://api.example.com"


def test_monkeypatch_attribute(monkeypatch: pytest.MonkeyPatch):
    """Patch an attribute on an object."""
    account = BankAccount("Test", balance=100.0)
    monkeypatch.setattr(account, "_balance", 9999.0)
    assert account.balance == 9999.0


def test_monkeypatch_dict(monkeypatch: pytest.MonkeyPatch):
    config = {"timeout": 30, "retries": 3}
    monkeypatch.setitem(config, "timeout", 60)
    monkeypatch.setitem(config, "new_key", "new_value")
    assert config["timeout"] == 60
    assert config["new_key"] == "new_value"


def test_monkeypatch_with_env_fixture(env_vars: dict, monkeypatch: pytest.MonkeyPatch):
    """Combine conftest env_vars fixture with additional monkeypatching."""
    assert os.environ["APP_ENV"] == "test"
    assert os.environ["DEBUG"] == "true"

    # Override one more variable
    monkeypatch.setenv("CUSTOM_KEY", "custom_value")
    assert os.environ["CUSTOM_KEY"] == "custom_value"


# =========================================================================== #
#  8. conftest fixtures in action                                             #
# =========================================================================== #

def test_factory_creates_unique_users(factory: DataFactory):
    u1 = factory.user()
    u2 = factory.user()
    u3 = factory.user(name="Custom", role="admin")
    assert u1.id != u2.id
    assert u3.name == "Custom"
    assert u3.role == "admin"


def test_factory_creates_products(factory: DataFactory):
    p = factory.product(price=19.99, stock=100)
    assert p.price == 19.99
    assert p.stock == 100


def test_factory_creates_orders(factory: DataFactory):
    order = factory.order(user_id=42, n_items=3)
    assert order.user_id == 42
    assert len(order.items) == 3
    assert order.total > 0


def test_db_fixture_is_fresh(db: MockDatabase, factory: DataFactory):
    u = factory.user()
    db.add(u)
    db.commit()

    fetched = db.get(User, u.id)
    assert fetched is not None
    assert fetched.name == u.name
    assert db.committed is True


def test_db_with_users_fixture(db_with_users: MockDatabase):
    alice = db_with_users.get(User, 1)
    charlie = db_with_users.get(User, 3)
    assert alice.name == "Alice"
    assert alice.role == "admin"
    assert charlie.active is False


def test_db_query_filter(db_with_users: MockDatabase):
    active_users = db_with_users.query(User).filter_by(active=True).all()
    assert len(active_users) == 2   # Alice and Bob

    admins = db_with_users.query(User).filter_by(role="admin").all()
    assert len(admins) == 1
    assert admins[0].name == "Alice"


# =========================================================================== #
#  9. Test classes (grouping related tests)                                   #
# =========================================================================== #

class TestBankAccount:
    """Grouping BankAccount tests in a class — no need to inherit from TestCase."""

    def test_initial_balance_zero(self):
        acc = BankAccount("Test")
        assert acc.balance == 0.0

    def test_deposit_increases_balance(self):
        acc = BankAccount("Test", 100.0)
        acc.deposit(50.0)
        assert acc.balance == 150.0

    def test_withdraw_decreases_balance(self):
        acc = BankAccount("Test", 100.0)
        acc.withdraw(40.0)
        assert acc.balance == 60.0

    @pytest.mark.parametrize("amount,error", [
        (-10.0, ValueError),
        (0.0,   ValueError),
    ])
    def test_invalid_deposit(self, amount: float, error: type):
        acc = BankAccount("Test")
        with pytest.raises(error):
            acc.deposit(amount)
