"""Data/non-data descriptors, validated attributes, lazy property."""
from __future__ import annotations
from typing import Any, Callable, TypeVar, overload
import weakref

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Non-data descriptor (read-only)
# ---------------------------------------------------------------------------

class UpperStr:
    """Non-data descriptor: uppercases string attribute on access."""

    def __set_name__(self, owner, name):
        self._name = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return obj.__dict__.get(self._name, "").upper()


class Greeting:
    message = UpperStr()

    def __init__(self, message: str):
        self.__dict__["message"] = message


# ---------------------------------------------------------------------------
# Data descriptor — validated attribute
# ---------------------------------------------------------------------------

class Validator:
    """Base data descriptor for validated attributes."""

    def __set_name__(self, owner, name):
        self._public_name = name
        self._private_name = f"_{name}"

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self._private_name, None)

    def __set__(self, obj, value):
        self.validate(value)
        setattr(obj, self._private_name, value)

    def __delete__(self, obj):
        delattr(obj, self._private_name)

    def validate(self, value: Any) -> None: ...


class PositiveNumber(Validator):
    def validate(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError(f"Expected number, got {type(value).__name__}")
        if value <= 0:
            raise ValueError(f"Expected positive number, got {value}")


class NonEmptyString(Validator):
    def validate(self, value):
        if not isinstance(value, str):
            raise TypeError(f"Expected str, got {type(value).__name__}")
        if not value.strip():
            raise ValueError("String cannot be empty or whitespace")


class Product:
    name = NonEmptyString()
    price = PositiveNumber()
    quantity = PositiveNumber()

    def __init__(self, name: str, price: float, quantity: int):
        self.name = name
        self.price = price
        self.quantity = quantity

    @property
    def total(self) -> float:
        return self.price * self.quantity

    def __repr__(self):
        return f"Product({self.name!r}, {self.price}, {self.quantity})"


# ---------------------------------------------------------------------------
# Lazy property descriptor (computed once, cached in instance __dict__)
# ---------------------------------------------------------------------------

class lazy_property:
    """Descriptor that computes the value once and caches it on the instance."""

    def __init__(self, func: Callable):
        self._func = func
        self.__doc__ = func.__doc__
        self.__name__ = func.__name__

    def __set_name__(self, owner, name):
        self._name = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        value = self._func(obj)
        # Cache directly on the instance — shadows this descriptor on next access
        obj.__dict__[self._name] = value
        return value


class DataProcessor:
    def __init__(self, data: list[int]):
        self._data = data

    @lazy_property
    def stats(self) -> dict:
        print("  [computing stats...]")
        return {
            "min": min(self._data),
            "max": max(self._data),
            "mean": sum(self._data) / len(self._data),
        }


# ---------------------------------------------------------------------------
# Descriptor with weak reference (for owner instances)
# ---------------------------------------------------------------------------

class WeakRefDescriptor:
    """Stores a weak reference to avoid memory leaks."""

    def __set_name__(self, owner, name):
        self._name = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        ref = obj.__dict__.get(self._name)
        return ref() if ref else None

    def __set__(self, obj, value):
        obj.__dict__[self._name] = weakref.ref(value) if value is not None else None


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    g = Greeting("hello world")
    print("UpperStr descriptor:", g.message)

    p = Product("Widget", 9.99, 5)
    print(f"\nProduct: {p}, total={p.total:.2f}")
    try:
        p.price = -1
    except ValueError as e:
        print(f"Validation caught: {e}")

    dp = DataProcessor(list(range(1, 101)))
    print("\nFirst access (computes):")
    print(dp.stats)
    print("Second access (cached, no recompute):")
    print(dp.stats)
