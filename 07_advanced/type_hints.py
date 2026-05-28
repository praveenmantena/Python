"""Advanced type hints: TypeVar, Generic, Protocol, TypedDict, Literal, overload, ParamSpec."""
from __future__ import annotations
from typing import (
    TypeVar, Generic, Protocol, TypedDict, Literal,
    overload, runtime_checkable, ParamSpec, Concatenate,
    Callable, Any, NamedTuple, get_type_hints,
)
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# TypeVar and Generic classes
# ---------------------------------------------------------------------------

T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")
Num = TypeVar("Num", int, float)


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()

    def peek(self) -> T:
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        return f"Stack({self._items})"


class Pair(Generic[K, V]):
    def __init__(self, key: K, value: V) -> None:
        self.key = key
        self.value = value

    def swap(self) -> Pair[V, K]:
        return Pair(self.value, self.key)

    def __repr__(self) -> str:
        return f"Pair({self.key!r}, {self.value!r})"


def add(a: Num, b: Num) -> Num:
    return a + b


# ---------------------------------------------------------------------------
# Protocol — structural subtyping (duck typing with type checking)
# ---------------------------------------------------------------------------

@runtime_checkable
class Drawable(Protocol):
    def draw(self) -> str: ...
    def area(self) -> float: ...


@dataclass
class Circle:
    radius: float

    def draw(self) -> str:
        return f"○ r={self.radius}"

    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2


@dataclass
class Rectangle:
    width: float
    height: float

    def draw(self) -> str:
        return f"□ {self.width}×{self.height}"

    def area(self) -> float:
        return self.width * self.height


def render(shape: Drawable) -> str:
    return f"{shape.draw()} (area={shape.area():.2f})"


# ---------------------------------------------------------------------------
# TypedDict — typed dicts
# ---------------------------------------------------------------------------

class UserInfo(TypedDict):
    id: int
    name: str
    email: str


class UserInfoOptional(TypedDict, total=False):
    avatar: str
    bio: str


class FullUser(UserInfo, UserInfoOptional):
    pass


def greet_user(user: UserInfo) -> str:
    return f"Hello, {user['name']}!"


# ---------------------------------------------------------------------------
# Literal — constrained string/int values
# ---------------------------------------------------------------------------

Direction = Literal["north", "south", "east", "west"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR"]


def move(direction: Direction, steps: int) -> str:
    return f"Moving {direction} {steps} steps"


def log(message: str, level: LogLevel = "INFO") -> str:
    return f"[{level}] {message}"


# ---------------------------------------------------------------------------
# overload — multiple call signatures
# ---------------------------------------------------------------------------

@overload
def process(value: int) -> str: ...
@overload
def process(value: str) -> int: ...
@overload
def process(value: list[int]) -> float: ...


def process(value):
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return len(value)
    if isinstance(value, list):
        return sum(value) / len(value)
    raise TypeError(f"Unsupported type: {type(value)}")


# ---------------------------------------------------------------------------
# ParamSpec — preserve parameter types of higher-order functions
# ---------------------------------------------------------------------------

P = ParamSpec("P")
R = TypeVar("R")


def with_logging(func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[log] Calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[log] {func.__name__} returned {result!r}")
        return result
    return wrapper


@with_logging
def add_numbers(a: int, b: int) -> int:
    return a + b


# ---------------------------------------------------------------------------
# NamedTuple
# ---------------------------------------------------------------------------

class Point(NamedTuple):
    x: float
    y: float
    label: str = ""

    def distance_to(self, other: Point) -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    s: Stack[int] = Stack()
    s.push(1); s.push(2); s.push(3)
    print("Stack:", s)
    print("Pop:", s.pop())

    p = Pair("hello", 42)
    print(f"\nPair: {p}, swapped: {p.swap()}")

    shapes: list[Drawable] = [Circle(5), Rectangle(4, 3)]
    for shape in shapes:
        print(render(shape))

    user: FullUser = {"id": 1, "name": "Alice", "email": "alice@ex.com", "bio": "Dev"}
    print(f"\n{greet_user(user)}")

    print(f"\nprocess(42) = {process(42)!r}")
    print(f"process('hello') = {process('hello')!r}")
    print(f"process([1,2,3]) = {process([1, 2, 3])!r}")

    print()
    add_numbers(3, 4)

    pt1 = Point(0, 0, "origin")
    pt2 = Point(3, 4)
    print(f"\nDistance {pt1.label} to {pt2}: {pt1.distance_to(pt2)}")

    print(f"\nCircle is Drawable: {isinstance(Circle(1), Drawable)}")
