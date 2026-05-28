"""
creational.py — Creational design patterns in Python.

Patterns covered:
1. Singleton (thread-safe via metaclass)
2. Factory Method
3. Abstract Factory
4. Builder (with method chaining)
5. Prototype (via copy.deepcopy)
"""

from __future__ import annotations

import copy
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


# =========================================================================== #
#  1. Singleton — thread-safe metaclass implementation                         #
# =========================================================================== #

class SingletonMeta(type):
    """
    Thread-safe Singleton metaclass.

    Any class that uses SingletonMeta as its metaclass will only ever
    have one instance, regardless of how many times it is instantiated.
    """
    _instances: dict[type, Any] = {}
    _lock: threading.Lock = threading.Lock()

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        with cls._lock:
            if cls not in cls._instances:
                instance = super().__call__(*args, **kwargs)
                cls._instances[cls] = instance
        return cls._instances[cls]


class DatabaseConnection(metaclass=SingletonMeta):
    """
    Simulated database connection that should only be created once.

    In real code this would hold a connection pool, session, etc.
    """

    def __init__(self, dsn: str = "postgresql://localhost/mydb") -> None:
        self.dsn = dsn
        self._connected = False
        self.query_count = 0

    def connect(self) -> None:
        if not self._connected:
            print(f"  [DB] Connecting to {self.dsn}")
            self._connected = True

    def query(self, sql: str) -> list[dict]:
        self.query_count += 1
        print(f"  [DB] Query #{self.query_count}: {sql}")
        return [{"row": 1}]


class AppConfig(metaclass=SingletonMeta):
    """Application configuration singleton."""

    def __init__(self) -> None:
        self.settings: dict[str, Any] = {
            "debug": False,
            "max_connections": 10,
            "timeout": 30,
        }

    def get(self, key: str, default: Any = None) -> Any:
        return self.settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.settings[key] = value


def demo_singleton() -> None:
    print("\n--- Singleton ---")

    db1 = DatabaseConnection()
    db2 = DatabaseConnection()
    print(f"  db1 is db2: {db1 is db2}")   # True
    db1.connect()
    db2.query("SELECT 1")   # same instance, query_count increments
    print(f"  query_count via db1: {db1.query_count}")  # 1

    cfg1 = AppConfig()
    cfg2 = AppConfig()
    cfg1.set("debug", True)
    print(f"  cfg2.debug (set via cfg1): {cfg2.get('debug')}")   # True

    # Thread-safety: concurrent instantiation still yields one instance
    instances: list[DatabaseConnection] = []

    def get_instance() -> None:
        instances.append(DatabaseConnection())

    threads = [threading.Thread(target=get_instance) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    all_same = all(i is instances[0] for i in instances)
    print(f"  All 10 threads got same instance: {all_same}")


# =========================================================================== #
#  2. Factory Method                                                            #
# =========================================================================== #

class Notification(ABC):
    """Product base class."""

    @abstractmethod
    def send(self, message: str, recipient: str) -> None: ...

    @abstractmethod
    def format_message(self, text: str) -> str: ...


class EmailNotification(Notification):
    def send(self, message: str, recipient: str) -> None:
        print(f"  [Email] To: {recipient} | {self.format_message(message)}")

    def format_message(self, text: str) -> str:
        return f"Subject: Notification\n\n{text}"


class SMSNotification(Notification):
    def send(self, message: str, recipient: str) -> None:
        print(f"  [SMS] +{recipient}: {self.format_message(message)}")

    def format_message(self, text: str) -> str:
        return text[:160]   # SMS character limit


class SlackNotification(Notification):
    def __init__(self, channel: str = "#general") -> None:
        self.channel = channel

    def send(self, message: str, recipient: str) -> None:
        print(f"  [Slack] {self.channel} @{recipient}: {self.format_message(message)}")

    def format_message(self, text: str) -> str:
        return f"*{text}*"


class NotificationService(ABC):
    """Creator: defines the factory method interface."""

    @abstractmethod
    def create_notification(self) -> Notification:
        """Factory method — subclasses decide which Notification to create."""

    def notify(self, message: str, recipient: str) -> None:
        """Template method that uses the factory method."""
        notification = self.create_notification()
        formatted = notification.format_message(message)
        notification.send(message, recipient)


class EmailService(NotificationService):
    def create_notification(self) -> Notification:
        return EmailNotification()


class SMSService(NotificationService):
    def create_notification(self) -> Notification:
        return SMSNotification()


class SlackService(NotificationService):
    def __init__(self, channel: str = "#alerts") -> None:
        self._channel = channel

    def create_notification(self) -> Notification:
        return SlackNotification(channel=self._channel)


# Simple function-based factory (more Pythonic for straightforward cases)
def notification_factory(channel: str, **kwargs: Any) -> Notification:
    channels = {
        "email": EmailNotification,
        "sms":   SMSNotification,
        "slack": SlackNotification,
    }
    cls = channels.get(channel.lower())
    if cls is None:
        raise ValueError(f"Unknown channel: {channel!r}")
    return cls(**kwargs)


def demo_factory_method() -> None:
    print("\n--- Factory Method ---")

    services: list[NotificationService] = [
        EmailService(),
        SMSService(),
        SlackService("#ops"),
    ]
    for svc in services:
        svc.notify("Server CPU at 95%", "ops-team")

    print()
    # Simple factory
    for ch in ["email", "sms", "slack"]:
        n = notification_factory(ch)
        n.send("Hello!", "alice")


# =========================================================================== #
#  3. Abstract Factory                                                          #
# =========================================================================== #

# Products
class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...
    @abstractmethod
    def on_click(self) -> str: ...

class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: ...
    @abstractmethod
    def is_checked(self) -> bool: ...

# Concrete products — Light theme
class LightButton(Button):
    def render(self) -> str:
        return "[Light Button]"
    def on_click(self) -> str:
        return "light button clicked"

class LightCheckbox(Checkbox):
    def __init__(self) -> None:
        self._checked = False
    def render(self) -> str:
        return f"[Light {'☑' if self._checked else '☐'}]"
    def is_checked(self) -> bool:
        return self._checked

# Concrete products — Dark theme
class DarkButton(Button):
    def render(self) -> str:
        return "【Dark Button】"
    def on_click(self) -> str:
        return "dark button clicked"

class DarkCheckbox(Checkbox):
    def __init__(self) -> None:
        self._checked = True
    def render(self) -> str:
        return f"【Dark {'☑' if self._checked else '☐'}】"
    def is_checked(self) -> bool:
        return self._checked

# Abstract factory
class UIFactory(ABC):
    @abstractmethod
    def create_button(self) -> Button: ...
    @abstractmethod
    def create_checkbox(self) -> Checkbox: ...

class LightThemeFactory(UIFactory):
    def create_button(self) -> Button:
        return LightButton()
    def create_checkbox(self) -> Checkbox:
        return LightCheckbox()

class DarkThemeFactory(UIFactory):
    def create_button(self) -> Button:
        return DarkButton()
    def create_checkbox(self) -> Checkbox:
        return DarkCheckbox()


def render_ui(factory: UIFactory) -> None:
    """Client code — only depends on abstract interfaces."""
    btn = factory.create_button()
    chk = factory.create_checkbox()
    print(f"  {btn.render()}  |  {chk.render()}  |  click → {btn.on_click()}")


def demo_abstract_factory() -> None:
    print("\n--- Abstract Factory ---")

    for factory in [LightThemeFactory(), DarkThemeFactory()]:
        render_ui(factory)


# =========================================================================== #
#  4. Builder — method chaining                                                #
# =========================================================================== #

@dataclass
class QueryConfig:
    table: str
    columns: list[str] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)
    order_by: str | None = None
    limit: int | None = None
    offset: int = 0


class SQLQueryBuilder:
    """
    Builder for SQL SELECT queries.

    Each method returns `self` to enable fluent method chaining:
        query = SQLQueryBuilder("users").select("id","name").where("age>18").limit(10).build()
    """

    def __init__(self, table: str) -> None:
        self._config = QueryConfig(table=table)

    def select(self, *columns: str) -> "SQLQueryBuilder":
        self._config.columns.extend(columns)
        return self

    def where(self, condition: str) -> "SQLQueryBuilder":
        self._config.conditions.append(condition)
        return self

    def order_by(self, column: str) -> "SQLQueryBuilder":
        self._config.order_by = column
        return self

    def limit(self, n: int) -> "SQLQueryBuilder":
        self._config.limit = n
        return self

    def offset(self, n: int) -> "SQLQueryBuilder":
        self._config.offset = n
        return self

    def build(self) -> str:
        cols = ", ".join(self._config.columns) if self._config.columns else "*"
        sql = f"SELECT {cols} FROM {self._config.table}"
        if self._config.conditions:
            sql += " WHERE " + " AND ".join(self._config.conditions)
        if self._config.order_by:
            sql += f" ORDER BY {self._config.order_by}"
        if self._config.limit is not None:
            sql += f" LIMIT {self._config.limit}"
        if self._config.offset:
            sql += f" OFFSET {self._config.offset}"
        return sql


@dataclass
class Pizza:
    size: str = "medium"
    crust: str = "thin"
    sauce: str = "tomato"
    toppings: list[str] = field(default_factory=list)
    extra_cheese: bool = False

    def __str__(self) -> str:
        toppings = ", ".join(self.toppings) or "none"
        cheese = " + extra cheese" if self.extra_cheese else ""
        return f"{self.size} {self.crust}-crust pizza, {self.sauce} sauce, toppings: {toppings}{cheese}"


class PizzaBuilder:
    def __init__(self) -> None:
        self._pizza = Pizza()

    def size(self, s: str) -> "PizzaBuilder":
        self._pizza.size = s
        return self

    def crust(self, c: str) -> "PizzaBuilder":
        self._pizza.crust = c
        return self

    def sauce(self, s: str) -> "PizzaBuilder":
        self._pizza.sauce = s
        return self

    def add_topping(self, t: str) -> "PizzaBuilder":
        self._pizza.toppings.append(t)
        return self

    def extra_cheese(self) -> "PizzaBuilder":
        self._pizza.extra_cheese = True
        return self

    def build(self) -> Pizza:
        return copy.copy(self._pizza)

    def reset(self) -> "PizzaBuilder":
        self._pizza = Pizza()
        return self


def demo_builder() -> None:
    print("\n--- Builder ---")

    # SQL builder
    query = (
        SQLQueryBuilder("users")
        .select("id", "name", "email")
        .where("age > 18")
        .where("active = true")
        .order_by("name")
        .limit(25)
        .offset(50)
        .build()
    )
    print(f"  SQL: {query}")

    simple = SQLQueryBuilder("products").build()
    print(f"  Simple SQL: {simple}")

    # Pizza builder
    margherita = (
        PizzaBuilder()
        .size("large")
        .crust("thin")
        .sauce("tomato")
        .add_topping("mozzarella")
        .add_topping("basil")
        .build()
    )
    print(f"  Pizza: {margherita}")

    meat_feast = (
        PizzaBuilder()
        .size("extra-large")
        .crust("thick")
        .add_topping("pepperoni")
        .add_topping("sausage")
        .add_topping("bacon")
        .extra_cheese()
        .build()
    )
    print(f"  Pizza: {meat_feast}")


# =========================================================================== #
#  5. Prototype — clone via copy.deepcopy                                      #
# =========================================================================== #

class Prototype:
    """Mixin that adds clone() to any class."""

    def clone(self) -> "Prototype":
        """Return a deep copy of this object."""
        return copy.deepcopy(self)


@dataclass
class DocumentTemplate(Prototype):
    """
    A document template that can be cloned and then customised.

    Cloning is much cheaper than re-initialising if the template
    setup is expensive (e.g., loading fonts, stylesheets, metadata).
    """
    title: str
    sections: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)
    styles: dict[str, Any] = field(default_factory=dict)

    def add_section(self, name: str) -> None:
        self.sections.append(name)


class ShapeRegistry:
    """
    Prototype registry: stores master prototypes by name.
    Clients clone from the registry instead of constructing from scratch.
    """

    def __init__(self) -> None:
        self._prototypes: dict[str, Prototype] = {}

    def register(self, name: str, prototype: Prototype) -> None:
        self._prototypes[name] = prototype

    def clone(self, name: str) -> Prototype:
        proto = self._prototypes.get(name)
        if proto is None:
            raise KeyError(f"No prototype registered for {name!r}")
        return proto.clone()


def demo_prototype() -> None:
    print("\n--- Prototype ---")

    # DocumentTemplate prototype
    base_template = DocumentTemplate(
        title="Quarterly Report",
        sections=["Executive Summary", "Financials"],
        metadata={"author": "template", "version": "1.0"},
        styles={"font": "Arial", "size": 12},
    )

    # Clone and customise — mutations don't affect the original
    q1_report = base_template.clone()
    q1_report.title = "Q1 2024 Report"
    q1_report.metadata["author"] = "finance-team"
    q1_report.add_section("Q1 Highlights")

    q2_report = base_template.clone()
    q2_report.title = "Q2 2024 Report"
    q2_report.add_section("Q2 Highlights")

    print(f"  Base template sections: {base_template.sections}")   # unchanged
    print(f"  Q1 sections: {q1_report.sections}")
    print(f"  Q2 sections: {q2_report.sections}")
    print(f"  Q1 author: {q1_report.metadata['author']}")
    print(f"  Base author: {base_template.metadata['author']}")    # unchanged

    # Prototype registry
    registry = ShapeRegistry()
    registry.register("invoice", DocumentTemplate(
        title="Invoice",
        sections=["Bill To", "Line Items", "Total"],
        metadata={"type": "invoice"},
    ))
    registry.register("receipt", DocumentTemplate(
        title="Receipt",
        sections=["Items Purchased", "Payment Method"],
        metadata={"type": "receipt"},
    ))

    inv1 = registry.clone("invoice")
    inv1.title = "Invoice #1001"   # type: ignore[attr-defined]
    rec1 = registry.clone("receipt")
    rec1.title = "Receipt #5042"   # type: ignore[attr-defined]

    print(f"  Invoice clone: {inv1.title}")   # type: ignore[attr-defined]
    print(f"  Receipt clone: {rec1.title}")   # type: ignore[attr-defined]

    # Verify independence
    base_inv = registry.clone("invoice")
    print(f"  Fresh registry clone: {base_inv.title}")   # type: ignore[attr-defined]


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Creational Patterns Demo")
    print("=" * 55)

    demo_singleton()
    demo_factory_method()
    demo_abstract_factory()
    demo_builder()
    demo_prototype()
