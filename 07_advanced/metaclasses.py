"""Metaclass patterns: singleton, registry, __init_subclass__, __class_getitem__."""
from __future__ import annotations
import threading
from typing import Any


# ---------------------------------------------------------------------------
# Metaclass basics
# ---------------------------------------------------------------------------

class Meta(type):
    """Custom metaclass that logs class creation."""

    def __new__(mcs, name, bases, namespace):
        print(f"[Meta] Creating class: {name}")
        cls = super().__new__(mcs, name, bases, namespace)
        return cls

    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)

    def __call__(cls, *args, **kwargs):
        print(f"[Meta] Instantiating {cls.__name__}")
        return super().__call__(*args, **kwargs)


class MyClass(metaclass=Meta):
    def __init__(self, x: int):
        self.x = x


# ---------------------------------------------------------------------------
# Thread-safe Singleton via metaclass
# ---------------------------------------------------------------------------

class SingletonMeta(type):
    _instances: dict[type, Any] = {}
    _lock: threading.Lock = threading.Lock()

    def __call__(cls, *args, **kwargs):
        with cls._lock:
            if cls not in cls._instances:
                cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class DatabaseConnection(metaclass=SingletonMeta):
    def __init__(self, url: str = "sqlite:///default.db"):
        self.url = url

    def __repr__(self):
        return f"DatabaseConnection({self.url!r})"


# ---------------------------------------------------------------------------
# Plugin Registry via metaclass
# ---------------------------------------------------------------------------

class PluginMeta(type):
    registry: dict[str, type] = {}

    def __init_subclass__(cls, plugin_name: str = "", **kwargs):
        super().__init_subclass__(**kwargs)
        if plugin_name:
            PluginMeta.registry[plugin_name] = cls


class BasePlugin(metaclass=PluginMeta):
    def run(self): ...


class CSVPlugin(BasePlugin, plugin_name="csv"):
    def run(self): return "Running CSV plugin"


class JSONPlugin(BasePlugin, plugin_name="json"):
    def run(self): return "Running JSON plugin"


def get_plugin(name: str) -> BasePlugin:
    cls = PluginMeta.registry.get(name)
    if not cls:
        raise ValueError(f"Unknown plugin: {name}")
    return cls()


# ---------------------------------------------------------------------------
# __init_subclass__ for validation
# ---------------------------------------------------------------------------

class StrictModel:
    """Subclasses must declare `fields`."""

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "fields"):
            raise TypeError(f"{cls.__name__} must define `fields`")

    def __init__(self, **kwargs):
        for field in self.fields:
            if field not in kwargs:
                raise ValueError(f"Missing required field: {field}")
            setattr(self, field, kwargs[field])


class UserModel(StrictModel):
    fields = ["id", "name", "email"]


# ---------------------------------------------------------------------------
# __class_getitem__ for generic-like syntax
# ---------------------------------------------------------------------------

class TypedList:
    def __class_getitem__(cls, item_type):
        class _TypedList(list):
            _type = item_type
            def append(self, item):
                if not isinstance(item, self._type):
                    raise TypeError(f"Expected {self._type.__name__}, got {type(item).__name__}")
                super().append(item)
        _TypedList.__name__ = f"TypedList[{item_type.__name__}]"
        return _TypedList


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    obj = MyClass(10)
    print()

    db1 = DatabaseConnection("postgresql://localhost/mydb")
    db2 = DatabaseConnection("different-url")
    print("Singleton:", db1 is db2, db1)

    print("\nPlugin registry:", list(PluginMeta.registry.keys()))
    print(get_plugin("csv").run())

    user = UserModel(id=1, name="Alice", email="alice@example.com")
    print(f"\nUser: {user.name}")

    IntList = TypedList[int]
    il = IntList()
    il.append(1)
    il.append(2)
    try:
        il.append("oops")
    except TypeError as e:
        print(f"\nTypedList caught: {e}")
