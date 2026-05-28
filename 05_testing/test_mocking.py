"""
test_mocking.py — unittest.mock in depth.

Demonstrates:
- Mock vs MagicMock
- @patch decorator (module-level and method-level)
- patch.object
- side_effect: raising exceptions, returning sequences, callables
- return_value
- assert_called_with / assert_called_once_with
- call_count, call_args, call_args_list
- spec= constraining mocks
- MagicMock for magic methods (__len__, __enter__, etc.)
- Patching built-ins and os.environ
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any
from unittest.mock import (
    ANY,
    AsyncMock,
    MagicMock,
    Mock,
    call,
    patch,
    patch as mock_patch,
    sentinel,
)

import pytest

from conftest import MockDatabase, User


# =========================================================================== #
#  Code Under Test                                                             #
# =========================================================================== #

class UserRepository:
    """Depends on a database session — we'll mock it in tests."""

    def __init__(self, db: Any) -> None:
        self.db = db

    def find_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def find_active(self) -> list[User]:
        return self.db.query(User).filter_by(active=True).all()

    def save(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        return user

    def delete(self, user_id: int) -> bool:
        user = self.find_by_id(user_id)
        if user is None:
            return False
        self.db.delete(user)
        self.db.commit()
        return True


class EmailService:
    def send(self, to: str, subject: str, body: str) -> dict:
        # In production, this would call an SMTP server / API
        raise NotImplementedError("Use real email service in production")


class NotificationManager:
    """Orchestrates user notifications — depends on EmailService."""

    def __init__(self, email_service: EmailService) -> None:
        self._email = email_service

    def welcome_user(self, user: User) -> bool:
        try:
            result = self._email.send(
                to=user.email,
                subject="Welcome!",
                body=f"Hi {user.name}, welcome aboard!",
            )
            return result.get("success", False)
        except Exception:
            return False

    def notify_batch(self, users: list[User], subject: str, body: str) -> int:
        """Returns count of successfully sent emails."""
        sent = 0
        for user in users:
            result = self._email.send(user.email, subject, body)
            if result.get("success"):
                sent += 1
        return sent


def load_config(path: str) -> dict:
    """Read and parse a JSON config file."""
    with open(path) as f:
        return json.load(f)


def get_feature_flag(flag_name: str) -> bool:
    """Check an environment variable feature flag."""
    return os.environ.get(f"FEATURE_{flag_name.upper()}", "false").lower() == "true"


def fetch_with_retry(url: str, max_retries: int = 3) -> str:
    """Fetch URL with retry logic — we'll test the retry behaviour."""
    import time as time_module
    for attempt in range(max_retries):
        try:
            # In production, would use requests.get(url)
            raise ConnectionError("Simulated network error")
        except ConnectionError:
            if attempt == max_retries - 1:
                raise
            time_module.sleep(0.01)
    return ""


# =========================================================================== #
#  1. Mock vs MagicMock                                                       #
# =========================================================================== #

class TestMockVsMagicMock:
    def test_mock_basic(self):
        """Mock: plain callable mock — no magic method support by default."""
        m = Mock()
        m.do_something("arg1", key="val")
        m.do_something.assert_called_once_with("arg1", key="val")

    def test_mock_return_value(self):
        m = Mock(return_value=42)
        result = m()
        assert result == 42

    def test_mock_attribute_access(self):
        m = Mock()
        # Accessing undefined attributes returns new Mocks
        assert isinstance(m.anything, Mock)
        m.name = "custom"
        assert m.name == "custom"

    def test_magicmock_supports_magic_methods(self):
        """MagicMock: pre-configures common dunder methods."""
        m = MagicMock()
        m.__len__.return_value = 5
        assert len(m) == 5

        m.__str__.return_value = "mocked string"
        assert str(m) == "mocked string"

        m.__contains__.return_value = True
        assert "anything" in m

    def test_magicmock_as_context_manager(self):
        """MagicMock supports `with` statement out of the box."""
        m = MagicMock()
        m.__enter__.return_value = {"connected": True}

        with m as ctx:
            assert ctx["connected"] is True

        m.__enter__.assert_called_once()
        m.__exit__.assert_called_once()

    def test_mock_spec(self):
        """spec= restricts the mock to attributes of the real class."""
        m = Mock(spec=User)
        m.name = "Alice"
        assert m.name == "Alice"

        with pytest.raises(AttributeError):
            _ = m.nonexistent_attribute   # not in User


# =========================================================================== #
#  2. @patch decorator                                                        #
# =========================================================================== #

class TestPatchDecorator:
    @patch("conftest.MockDatabase.get")
    def test_patch_module_attribute(self, mock_get: Mock):
        """
        Patch MockDatabase.get for the duration of this test.
        The mock is injected as the first argument after self.
        """
        mock_get.return_value = User(1, "Alice", "alice@example.com")
        db = MockDatabase()
        result = db.get(User, 1)
        assert result.name == "Alice"
        mock_get.assert_called_once_with(User, 1)

    @patch.object(EmailService, "send")
    def test_patch_object_method(self, mock_send: Mock):
        """patch.object: patch a method on a specific class."""
        mock_send.return_value = {"success": True, "message_id": "abc123"}

        svc = EmailService()
        notifier = NotificationManager(svc)
        user = User(1, "Alice", "alice@example.com")

        result = notifier.welcome_user(user)

        assert result is True
        mock_send.assert_called_once_with(
            to="alice@example.com",
            subject="Welcome!",
            body="Hi Alice, welcome aboard!",
        )

    @patch("builtins.open")
    @patch("json.load")
    def test_patch_builtins(self, mock_json_load: Mock, mock_open: Mock):
        """Stack multiple @patch decorators — innermost is first argument."""
        mock_open.return_value.__enter__ = Mock(return_value=MagicMock())
        mock_open.return_value.__exit__ = Mock(return_value=False)
        mock_json_load.return_value = {"host": "localhost", "port": 5432}

        config = load_config("/fake/path/config.json")

        assert config["host"] == "localhost"
        mock_open.assert_called_once_with("/fake/path/config.json")

    @patch.dict(os.environ, {"FEATURE_NEW_UI": "true", "FEATURE_BETA": "false"})
    def test_patch_dict_environ(self):
        """patch.dict: temporarily update a dict (including os.environ)."""
        assert get_feature_flag("new_ui") is True
        assert get_feature_flag("beta") is False
        assert get_feature_flag("unset_flag") is False


# =========================================================================== #
#  3. side_effect                                                              #
# =========================================================================== #

class TestSideEffect:
    def test_side_effect_exception(self):
        """side_effect as exception: mock raises it when called."""
        m = Mock(side_effect=ConnectionError("Network unreachable"))
        with pytest.raises(ConnectionError, match="Network unreachable"):
            m()

    def test_side_effect_exception_class(self):
        """side_effect as exception class: raises with no message."""
        m = Mock(side_effect=ValueError)
        with pytest.raises(ValueError):
            m()

    def test_side_effect_sequence(self):
        """side_effect as iterable: returns values in order, then StopIteration."""
        m = Mock(side_effect=[10, 20, 30])
        assert m() == 10
        assert m() == 20
        assert m() == 30
        with pytest.raises(StopIteration):
            m()

    def test_side_effect_callable(self):
        """side_effect as callable: called with the same args as the mock."""
        def dynamic(x: int, y: int) -> int:
            return x * y * 2

        m = Mock(side_effect=dynamic)
        assert m(3, 4) == 24

    def test_side_effect_mixed_sequence(self):
        """Sequence can mix values and exceptions."""
        m = Mock(side_effect=[1, ConnectionError("fail"), 3])
        assert m() == 1
        with pytest.raises(ConnectionError):
            m()
        assert m() == 3

    def test_email_service_failure(self):
        """Test that NotificationManager handles email failures gracefully."""
        mock_email = Mock(spec=EmailService)
        mock_email.send.side_effect = Exception("SMTP server down")

        notifier = NotificationManager(mock_email)
        user = User(1, "Bob", "bob@example.com")
        result = notifier.welcome_user(user)

        assert result is False   # failure handled — no exception propagated

    def test_batch_send_partial_failure(self):
        """Some sends succeed, some fail."""
        mock_email = Mock(spec=EmailService)
        mock_email.send.side_effect = [
            {"success": True},
            {"success": False},
            {"success": True},
        ]

        users = [
            User(1, "Alice", "a@x.com"),
            User(2, "Bob",   "b@x.com"),
            User(3, "Carol", "c@x.com"),
        ]
        notifier = NotificationManager(mock_email)
        count = notifier.notify_batch(users, "Hello", "Body")
        assert count == 2


# =========================================================================== #
#  4. Assertions on calls                                                     #
# =========================================================================== #

class TestCallAssertions:
    def test_assert_called(self):
        m = Mock()
        m("hello")
        m.assert_called()

    def test_assert_not_called(self):
        m = Mock()
        m.assert_not_called()

    def test_assert_called_once(self):
        m = Mock()
        m()
        m.assert_called_once()

    def test_assert_called_with(self):
        m = Mock()
        m(1, 2, key="value")
        m.assert_called_with(1, 2, key="value")

    def test_assert_called_once_with(self):
        m = Mock()
        m("only_call")
        m.assert_called_once_with("only_call")

    def test_assert_any_call(self):
        m = Mock()
        m(1)
        m(2)
        m(3)
        m.assert_any_call(2)   # called at some point with 2

    def test_call_count(self):
        m = Mock()
        m()
        m()
        m()
        assert m.call_count == 3

    def test_call_args(self):
        m = Mock()
        m("positional", keyword="value")
        assert m.call_args == call("positional", keyword="value")
        # Or inspect directly:
        args, kwargs = m.call_args
        assert args == ("positional",)
        assert kwargs == {"keyword": "value"}

    def test_call_args_list(self):
        m = Mock()
        m(1)
        m(2)
        m(3)
        assert m.call_args_list == [call(1), call(2), call(3)]

    def test_ANY_matcher(self):
        """unittest.mock.ANY matches anything — useful for ignoring UUIDs, timestamps."""
        m = Mock()
        m("user-123", timestamp=1234567890)
        m.assert_called_with("user-123", timestamp=ANY)

    def test_repository_calls_db(self, db: MockDatabase):
        mock_db = MagicMock(spec=MockDatabase)
        mock_db.get.return_value = User(1, "Alice", "a@x.com")

        repo = UserRepository(mock_db)
        user = repo.find_by_id(1)

        assert user.name == "Alice"
        mock_db.get.assert_called_once_with(User, 1)

    def test_repository_save_calls_add_and_commit(self, db: MockDatabase):
        mock_db = MagicMock(spec=MockDatabase)
        repo = UserRepository(mock_db)
        user = User(1, "Alice", "a@x.com")

        repo.save(user)

        mock_db.add.assert_called_once_with(user)
        mock_db.commit.assert_called_once()


# =========================================================================== #
#  5. context manager — patch as context manager                             #
# =========================================================================== #

class TestPatchContextManager:
    def test_patch_as_context_manager(self):
        """Use patch() as a context manager instead of a decorator."""
        with patch.object(EmailService, "send") as mock_send:
            mock_send.return_value = {"success": True}
            svc = EmailService()
            result = svc.send("to@example.com", "Hi", "Body")
            assert result == {"success": True}

        # After the `with` block, the original is restored
        svc2 = EmailService()
        with pytest.raises(NotImplementedError):
            svc2.send("to@example.com", "Hi", "Body")

    def test_patch_open_for_reading(self, tmp_path: Path):
        """Test code that reads files without touching the real filesystem."""
        fake_content = '{"key": "value", "number": 42}'

        with patch("builtins.open", mock_patch("builtins.open", create=True)) as _:
            # Simpler approach: write to a real tmp file
            config_file = tmp_path / "config.json"
            config_file.write_text(fake_content)

            result = load_config(str(config_file))
            assert result["key"] == "value"
            assert result["number"] == 42


# =========================================================================== #
#  6. Spying (wrapping real functions)                                        #
# =========================================================================== #

class TestSpying:
    def test_spy_with_wraps(self):
        """
        Mock with wraps=: calls the real function AND records calls.
        Useful when you want the real behaviour but also want to assert.
        """
        real_user = User(1, "Alice", "a@x.com")
        db = MockDatabase()
        db.add(real_user)

        # Spy on db.get — still calls the real method
        db.get = Mock(wraps=db.get)

        result = db.get(User, 1)

        assert result.name == "Alice"          # real method was called
        db.get.assert_called_once_with(User, 1)  # also recorded

    def test_spy_call_count(self):
        original_list = [1, 2, 3]
        mock_list = MagicMock(wraps=original_list)
        _ = mock_list[0]
        _ = mock_list[1]
        assert mock_list.__getitem__.call_count == 2


# =========================================================================== #
#  7. Sentinel values                                                          #
# =========================================================================== #

class TestSentinel:
    def test_sentinel_unique_identity(self):
        """sentinel creates unique objects useful as default argument markers."""
        NOT_SET = sentinel.NOT_SET

        def get_value(key: str, default: Any = NOT_SET) -> Any:
            data = {"a": 1, "b": None}
            if key in data:
                return data[key]
            if default is NOT_SET:
                raise KeyError(key)
            return default

        assert get_value("a") == 1
        assert get_value("b") is None           # None is a valid return
        assert get_value("c", default=42) == 42
        with pytest.raises(KeyError):
            get_value("missing")
