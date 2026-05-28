"""
behavioral.py — Behavioral design patterns in Python.

Patterns covered:
1. Observer          — event notification with weakref to avoid memory leaks
2. Strategy          — swappable algorithms behind a common interface
3. Command           — encapsulate requests; undo/redo support
4. Template Method   — skeleton algorithm with overridable steps
5. Chain of Responsibility — pass request along a handler chain
6. Iterator protocol — custom __iter__/__next__
"""

from __future__ import annotations

import weakref
from abc import ABC, abstractmethod
from collections import deque
from typing import Any, Callable, Iterator


# =========================================================================== #
#  1. Observer (with weakref)                                                  #
# =========================================================================== #

class Event:
    """A typed event with a name and optional payload."""

    def __init__(self, name: str, data: Any = None) -> None:
        self.name = name
        self.data = data

    def __repr__(self) -> str:
        return f"Event({self.name!r}, data={self.data!r})"


class Observer(ABC):
    @abstractmethod
    def update(self, event: Event) -> None: ...


class EventBus:
    """
    Observable event bus.

    Uses weakref.ref so that observers are automatically removed
    when they are garbage-collected — no manual unsubscribe needed.
    """

    def __init__(self) -> None:
        # event_name → list of weak references to Observer instances
        self._subscribers: dict[str, list[weakref.ref[Observer]]] = {}

    def subscribe(self, event_name: str, observer: Observer) -> None:
        refs = self._subscribers.setdefault(event_name, [])
        refs.append(weakref.ref(observer))

    def unsubscribe(self, event_name: str, observer: Observer) -> None:
        refs = self._subscribers.get(event_name, [])
        self._subscribers[event_name] = [
            r for r in refs if r() is not None and r() is not observer
        ]

    def publish(self, event: Event) -> None:
        """Notify all live subscribers; prune dead weakrefs along the way."""
        live_refs: list[weakref.ref[Observer]] = []
        for ref in self._subscribers.get(event.name, []):
            obs = ref()
            if obs is not None:
                obs.update(event)
                live_refs.append(ref)
        if event.name in self._subscribers:
            self._subscribers[event.name] = live_refs


# Concrete observers
class Logger(Observer):
    def __init__(self, name: str) -> None:
        self.name = name
        self.log: list[str] = []

    def update(self, event: Event) -> None:
        entry = f"[{self.name}] {event}"
        print(f"  {entry}")
        self.log.append(entry)


class MetricsCollector(Observer):
    def __init__(self) -> None:
        self.counts: dict[str, int] = {}

    def update(self, event: Event) -> None:
        self.counts[event.name] = self.counts.get(event.name, 0) + 1


class AlertSystem(Observer):
    def __init__(self, threshold: int) -> None:
        self.threshold = threshold
        self.alerts: list[Event] = []

    def update(self, event: Event) -> None:
        if isinstance(event.data, dict) and event.data.get("value", 0) > self.threshold:
            self.alerts.append(event)
            print(f"  [ALERT] Threshold exceeded: {event}")


def demo_observer() -> None:
    print("\n--- Observer ---")

    bus = EventBus()
    app_logger = Logger("app")
    metrics    = MetricsCollector()
    alerts     = AlertSystem(threshold=90)

    bus.subscribe("user.login",  app_logger)
    bus.subscribe("user.login",  metrics)
    bus.subscribe("cpu.usage",   app_logger)
    bus.subscribe("cpu.usage",   alerts)
    bus.subscribe("user.logout", app_logger)

    bus.publish(Event("user.login",  {"user": "alice"}))
    bus.publish(Event("cpu.usage",   {"value": 45}))
    bus.publish(Event("cpu.usage",   {"value": 95}))   # triggers alert
    bus.publish(Event("user.logout", {"user": "alice"}))

    print(f"  Metrics: {metrics.counts}")
    print(f"  Alerts:  {len(alerts.alerts)}")

    # Demonstrate weakref GC
    temp_logger = Logger("temp")
    bus.subscribe("cpu.usage", temp_logger)
    bus.publish(Event("cpu.usage", {"value": 50}))
    del temp_logger   # GC'd — next publish will prune the dead weakref
    import gc; gc.collect()
    bus.publish(Event("cpu.usage", {"value": 60}))   # temp_logger not called


# =========================================================================== #
#  2. Strategy                                                                 #
# =========================================================================== #

class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data: list[int]) -> list[int]: ...
    @property
    @abstractmethod
    def name(self) -> str: ...


class BubbleSort(SortStrategy):
    @property
    def name(self) -> str:
        return "bubble"

    def sort(self, data: list[int]) -> list[int]:
        arr = data[:]
        n = len(arr)
        for i in range(n):
            for j in range(n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr


class QuickSort(SortStrategy):
    @property
    def name(self) -> str:
        return "quicksort"

    def sort(self, data: list[int]) -> list[int]:
        if len(data) <= 1:
            return data[:]
        pivot = data[len(data) // 2]
        left   = [x for x in data if x < pivot]
        middle = [x for x in data if x == pivot]
        right  = [x for x in data if x > pivot]
        return self.sort(left) + middle + self.sort(right)


class MergeSort(SortStrategy):
    @property
    def name(self) -> str:
        return "mergesort"

    def sort(self, data: list[int]) -> list[int]:
        if len(data) <= 1:
            return data[:]
        mid = len(data) // 2
        left  = self.sort(data[:mid])
        right = self.sort(data[mid:])
        return self._merge(left, right)

    def _merge(self, left: list[int], right: list[int]) -> list[int]:
        result: list[int] = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i]); i += 1
            else:
                result.append(right[j]); j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result


class Sorter:
    """Context that uses a SortStrategy."""

    def __init__(self, strategy: SortStrategy | Callable[[list[int]], list[int]]) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy | Callable) -> None:
        self._strategy = strategy

    def sort(self, data: list[int]) -> list[int]:
        if callable(self._strategy) and not isinstance(self._strategy, SortStrategy):
            return self._strategy(data)
        return self._strategy.sort(data)  # type: ignore[union-attr]


def demo_strategy() -> None:
    print("\n--- Strategy ---")

    data = [64, 34, 25, 12, 22, 11, 90]

    for strategy in [BubbleSort(), QuickSort(), MergeSort()]:
        sorter = Sorter(strategy)
        result = sorter.sort(data)
        print(f"  {strategy.name:12}: {result}")

    # Python idiomatic: pass a callable as strategy
    sorter = Sorter(sorted)   # built-in sorted() as the strategy
    print(f"  {'built-in':12}: {sorter.sort(data)}")

    # Swap strategy at runtime
    sorter.set_strategy(lambda d: sorted(d, reverse=True))
    print(f"  {'reversed':12}: {sorter.sort(data)}")


# =========================================================================== #
#  3. Command (with undo/redo)                                                 #
# =========================================================================== #

class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...

    @property
    @abstractmethod
    def description(self) -> str: ...


class TextEditor:
    """Receiver: the object that actually performs operations."""

    def __init__(self) -> None:
        self._text = ""

    @property
    def text(self) -> str:
        return self._text

    def insert(self, pos: int, text: str) -> None:
        self._text = self._text[:pos] + text + self._text[pos:]

    def delete(self, pos: int, length: int) -> str:
        deleted = self._text[pos : pos + length]
        self._text = self._text[:pos] + self._text[pos + length :]
        return deleted

    def replace(self, old: str, new: str) -> None:
        self._text = self._text.replace(old, new)


class InsertCommand(Command):
    def __init__(self, editor: TextEditor, pos: int, text: str) -> None:
        self._editor = editor
        self._pos = pos
        self._text = text

    def execute(self) -> None:
        self._editor.insert(self._pos, self._text)

    def undo(self) -> None:
        self._editor.delete(self._pos, len(self._text))

    @property
    def description(self) -> str:
        return f"Insert {self._text!r} at pos {self._pos}"


class DeleteCommand(Command):
    def __init__(self, editor: TextEditor, pos: int, length: int) -> None:
        self._editor = editor
        self._pos = pos
        self._length = length
        self._deleted = ""

    def execute(self) -> None:
        self._deleted = self._editor.delete(self._pos, self._length)

    def undo(self) -> None:
        self._editor.insert(self._pos, self._deleted)

    @property
    def description(self) -> str:
        return f"Delete {self._length} chars at pos {self._pos}"


class ReplaceCommand(Command):
    def __init__(self, editor: TextEditor, old: str, new: str) -> None:
        self._editor = editor
        self._old = old
        self._new = new

    def execute(self) -> None:
        self._editor.replace(self._old, self._new)

    def undo(self) -> None:
        self._editor.replace(self._new, self._old)

    @property
    def description(self) -> str:
        return f"Replace {self._old!r} → {self._new!r}"


class CommandHistory:
    """Invoker: maintains undo/redo stacks."""

    def __init__(self) -> None:
        self._undo_stack: deque[Command] = deque()
        self._redo_stack: deque[Command] = deque()

    def execute(self, command: Command) -> None:
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()   # new command invalidates redo history

    def undo(self) -> str | None:
        if not self._undo_stack:
            return None
        cmd = self._undo_stack.pop()
        cmd.undo()
        self._redo_stack.append(cmd)
        return cmd.description

    def redo(self) -> str | None:
        if not self._redo_stack:
            return None
        cmd = self._redo_stack.pop()
        cmd.execute()
        self._undo_stack.append(cmd)
        return cmd.description


def demo_command() -> None:
    print("\n--- Command (undo/redo) ---")

    editor  = TextEditor()
    history = CommandHistory()

    history.execute(InsertCommand(editor, 0, "Hello"))
    print(f"  After insert: {editor.text!r}")

    history.execute(InsertCommand(editor, 5, ", World"))
    print(f"  After insert: {editor.text!r}")

    history.execute(ReplaceCommand(editor, "World", "Python"))
    print(f"  After replace: {editor.text!r}")

    undone = history.undo()
    print(f"  Undo [{undone}]: {editor.text!r}")

    undone = history.undo()
    print(f"  Undo [{undone}]: {editor.text!r}")

    redone = history.redo()
    print(f"  Redo [{redone}]: {editor.text!r}")

    history.execute(DeleteCommand(editor, 0, 5))
    print(f"  After delete: {editor.text!r}")

    history.undo()
    print(f"  After undo delete: {editor.text!r}")


# =========================================================================== #
#  4. Template Method                                                          #
# =========================================================================== #

class DataPipeline(ABC):
    """
    Template Method: defines the skeleton of a data processing pipeline.
    Subclasses override the abstract 'hook' methods.
    """

    def run(self, source: str) -> Any:
        """
        Template method — do not override this in subclasses.
        Steps are: extract → validate → transform → load → report
        """
        print(f"  [{self.__class__.__name__}] pipeline starting")
        raw  = self.extract(source)
        if not self.validate(raw):
            print(f"  [{self.__class__.__name__}] validation failed, aborting")
            return None
        data = self.transform(raw)
        self.load(data)
        self.report(data)
        return data

    @abstractmethod
    def extract(self, source: str) -> Any: ...

    @abstractmethod
    def validate(self, raw: Any) -> bool: ...

    @abstractmethod
    def transform(self, raw: Any) -> Any: ...

    @abstractmethod
    def load(self, data: Any) -> None: ...

    def report(self, data: Any) -> None:
        """Optional hook — subclasses can override for custom reporting."""
        print(f"  [{self.__class__.__name__}] pipeline completed")


class CSVPipeline(DataPipeline):
    def extract(self, source: str) -> list[str]:
        print(f"  [CSV] Extracting from {source}")
        return source.split("\n")

    def validate(self, raw: list[str]) -> bool:
        return len(raw) > 0

    def transform(self, raw: list[str]) -> list[dict]:
        if not raw:
            return []
        headers = [h.strip() for h in raw[0].split(",")]
        rows = []
        for line in raw[1:]:
            if line.strip():
                values = [v.strip() for v in line.split(",")]
                rows.append(dict(zip(headers, values)))
        return rows

    def load(self, data: list[dict]) -> None:
        print(f"  [CSV] Loading {len(data)} records to database")


class JSONPipeline(DataPipeline):
    def extract(self, source: str) -> str:
        print(f"  [JSON] Extracting from {source}")
        return '{"records": [{"id": 1}, {"id": 2}]}'

    def validate(self, raw: str) -> bool:
        return raw.startswith("{")

    def transform(self, raw: str) -> dict:
        import json
        return json.loads(raw)

    def load(self, data: dict) -> None:
        print(f"  [JSON] Loading {len(data.get('records', []))} records")

    def report(self, data: dict) -> None:
        print(f"  [JSON] Custom report: {data}")


def demo_template_method() -> None:
    print("\n--- Template Method ---")

    csv_data = "name,age,city\nAlice,30,London\nBob,25,Paris"
    CSVPipeline().run(csv_data)

    print()
    JSONPipeline().run("api.example.com/data")


# =========================================================================== #
#  5. Chain of Responsibility                                                  #
# =========================================================================== #

class Handler(ABC):
    """
    Abstract handler in the chain.
    Each handler has a reference to the next handler and can either
    handle a request or forward it to the next link.
    """

    def __init__(self) -> None:
        self._next: Handler | None = None

    def set_next(self, handler: "Handler") -> "Handler":
        """Set the next handler and return it to enable fluent chaining."""
        self._next = handler
        return handler

    @abstractmethod
    def handle(self, request: dict) -> str | None: ...

    def _forward(self, request: dict) -> str | None:
        if self._next:
            return self._next.handle(request)
        return None


class AuthenticationHandler(Handler):
    """Checks that the request has a valid token."""

    def handle(self, request: dict) -> str | None:
        token = request.get("token")
        if not token:
            return "REJECTED: No authentication token"
        if token == "invalid":
            return "REJECTED: Invalid token"
        print(f"  [Auth] Token {token!r} is valid")
        return self._forward(request)


class AuthorizationHandler(Handler):
    """Checks that the user has permission for the requested action."""

    PERMISSIONS = {"admin": ["read", "write", "delete"], "user": ["read"]}

    def handle(self, request: dict) -> str | None:
        role   = request.get("role", "user")
        action = request.get("action", "read")
        if action not in self.PERMISSIONS.get(role, []):
            return f"REJECTED: Role {role!r} cannot {action!r}"
        print(f"  [Authz] Role {role!r} may {action!r}")
        return self._forward(request)


class RateLimitHandler(Handler):
    """Enforces a per-user rate limit."""

    def __init__(self, max_requests: int = 5) -> None:
        super().__init__()
        self._counts: dict[str, int] = {}
        self._max = max_requests

    def handle(self, request: dict) -> str | None:
        user = request.get("user", "anonymous")
        self._counts[user] = self._counts.get(user, 0) + 1
        if self._counts[user] > self._max:
            return f"REJECTED: Rate limit exceeded for {user!r}"
        print(f"  [RateLimit] {user!r} request #{self._counts[user]}")
        return self._forward(request)


class BusinessLogicHandler(Handler):
    """The actual business logic — only reached if all guards pass."""

    def handle(self, request: dict) -> str | None:
        print(f"  [BizLogic] Processing {request.get('action')} for {request.get('user')}")
        return f"OK: Processed {request.get('action')}"


def demo_chain_of_responsibility() -> None:
    print("\n--- Chain of Responsibility ---")

    # Build the chain
    auth     = AuthenticationHandler()
    authz    = AuthorizationHandler()
    rate     = RateLimitHandler(max_requests=3)
    business = BusinessLogicHandler()

    auth.set_next(authz).set_next(rate).set_next(business)

    requests = [
        {"token": None,    "role": "user",  "action": "read",   "user": "anon"},
        {"token": "invalid","role": "user", "action": "read",   "user": "bob"},
        {"token": "tok123","role": "user",  "action": "delete", "user": "alice"},
        {"token": "tok123","role": "admin", "action": "delete", "user": "admin"},
        {"token": "tok123","role": "admin", "action": "read",   "user": "admin"},
        {"token": "tok123","role": "admin", "action": "write",  "user": "admin"},
        {"token": "tok123","role": "admin", "action": "read",   "user": "admin"},  # rate limit
    ]
    for req in requests:
        result = auth.handle(req)
        print(f"    → {result}\n")


# =========================================================================== #
#  6. Iterator Protocol                                                        #
# =========================================================================== #

class NumberRange:
    """
    Custom iterator: walks a numeric range with a step.
    Implements __iter__ and __next__ directly.
    """

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        self._start = start
        self._stop  = stop
        self._step  = step
        self._current = start

    def __iter__(self) -> "NumberRange":
        self._current = self._start   # reset on each iter() call
        return self

    def __next__(self) -> int:
        if self._current >= self._stop:
            raise StopIteration
        value = self._current
        self._current += self._step
        return value


class BinaryTree:
    """
    Binary tree with an in-order iterator.

    Demonstrates Iterator pattern for non-linear data structures.
    """

    def __init__(self, value: int, left: "BinaryTree | None" = None,
                 right: "BinaryTree | None" = None) -> None:
        self.value = value
        self.left  = left
        self.right = right

    def __iter__(self) -> Iterator[int]:
        """In-order traversal using a generator (left → root → right)."""
        if self.left:
            yield from self.left
        yield self.value
        if self.right:
            yield from self.right


class InfiniteSpiral:
    """
    Iterator that yields coordinates of an outward spiral.
    Demonstrates iterators for custom sequences.
    """

    def __init__(self) -> None:
        self._x = 0
        self._y = 0
        self._step = 1
        self._direction = 0   # 0=right, 1=up, 2=left, 3=down
        self._moves_left = 1
        self._leg_count = 0

    def __iter__(self) -> "InfiniteSpiral":
        return self

    def __next__(self) -> tuple[int, int]:
        coord = (self._x, self._y)
        dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][self._direction]
        self._x += dx
        self._y += dy
        self._moves_left -= 1
        if self._moves_left == 0:
            self._direction = (self._direction + 1) % 4
            self._leg_count += 1
            if self._leg_count % 2 == 0:
                self._step += 1
            self._moves_left = self._step
        return coord


def demo_iterator() -> None:
    print("\n--- Iterator Protocol ---")

    # NumberRange
    r = NumberRange(0, 10, 2)
    print(f"  NumberRange(0,10,2): {list(r)}")
    print(f"  Iterate again:       {list(r)}")   # __iter__ resets state

    # BinaryTree in-order
    tree = BinaryTree(
        4,
        left=BinaryTree(2, BinaryTree(1), BinaryTree(3)),
        right=BinaryTree(6, BinaryTree(5), BinaryTree(7)),
    )
    print(f"  BinaryTree in-order: {list(tree)}")
    print(f"  Sum of tree nodes:   {sum(tree)}")

    # InfiniteSpiral (use itertools.islice to limit)
    import itertools
    spiral = list(itertools.islice(InfiniteSpiral(), 9))
    print(f"  Spiral first 9 coords: {spiral}")


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Behavioral Patterns Demo")
    print("=" * 55)

    demo_observer()
    demo_strategy()
    demo_command()
    demo_template_method()
    demo_chain_of_responsibility()
    demo_iterator()
