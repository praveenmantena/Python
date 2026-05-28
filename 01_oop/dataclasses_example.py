"""
dataclasses_example.py — @dataclass for concise, validated data models.

Covers:
- @dataclass auto-generates __init__, __repr__, __eq__
- field() for default factories and metadata
- __post_init__ for validation
- frozen=True for immutable value objects
- Inheritance with dataclasses
- Comparison operators (order=True)
"""

from dataclasses import dataclass, field, fields, asdict, astuple
from datetime import date, datetime
from typing import ClassVar


# --------------------------------------------------------------------------- #
#  Base dataclass                                                               #
# --------------------------------------------------------------------------- #

@dataclass
class Person:
    """Basic person with validation in __post_init__."""

    name: str
    age: int
    email: str
    # field() lets us control default, repr, compare, etc.
    tags: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now, repr=False)

    # ClassVar is NOT included in __init__ or __repr__
    _registry: ClassVar[list["Person"]] = []

    def __post_init__(self) -> None:
        # Validation runs after __init__
        if not self.name.strip():
            raise ValueError("Name cannot be empty.")
        if not (0 <= self.age <= 150):
            raise ValueError(f"Age {self.age} is unrealistic.")
        if "@" not in self.email:
            raise ValueError(f"Invalid email: {self.email!r}")
        # Normalize
        self.name = self.name.strip().title()
        self.email = self.email.lower().strip()
        Person._registry.append(self)

    def greet(self) -> str:
        return f"Hi, I'm {self.name} and I'm {self.age} years old."

    @classmethod
    def get_registry(cls) -> list["Person"]:
        return list(cls._registry)


# --------------------------------------------------------------------------- #
#  Subclass dataclass                                                           #
# --------------------------------------------------------------------------- #

@dataclass
class Employee(Person):
    """Employee extends Person with work-related fields."""

    # These must come AFTER base fields with defaults (or have defaults themselves)
    salary: float = 0.0
    department: str = "General"
    hire_date: date = field(default_factory=date.today)
    # private-ish: excluded from comparisons
    _performance_score: float = field(default=0.0, compare=False, repr=False)

    def __post_init__(self) -> None:
        super().__post_init__()  # run Person validation first
        if self.salary < 0:
            raise ValueError(f"Salary cannot be negative, got {self.salary}.")
        if not self.department.strip():
            raise ValueError("Department cannot be empty.")

    def annual_bonus(self, percent: float = 0.10) -> float:
        return round(self.salary * percent, 2)

    def promote(self, new_salary: float, new_department: str | None = None) -> "Employee":
        """Return a new Employee with updated salary (dataclasses are mutable by default)."""
        self.salary = new_salary
        if new_department:
            self.department = new_department
        return self

    def __repr__(self) -> str:
        return (
            f"Employee(name={self.name!r}, department={self.department!r}, "
            f"salary={self.salary:.2f})"
        )


# --------------------------------------------------------------------------- #
#  Frozen (immutable) dataclass                                                 #
# --------------------------------------------------------------------------- #

@dataclass(frozen=True, order=True)
class Point:
    """Immutable 2-D point. frozen=True adds __hash__ and prevents mutation.
    order=True generates __lt__, __le__, __gt__, __ge__ from fields in order."""

    x: float
    y: float

    def distance_to(self, other: "Point") -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5

    def translate(self, dx: float, dy: float) -> "Point":
        """Return a NEW point (cannot mutate frozen instances)."""
        return Point(self.x + dx, self.y + dy)


# --------------------------------------------------------------------------- #
#  Dataclass with order=True for sorting                                        #
# --------------------------------------------------------------------------- #

@dataclass(order=True)
class Product:
    """sortable=True enables comparison by field order."""
    # sort_index is a computed field used ONLY for sorting
    sort_index: float = field(init=False, repr=False)
    name: str
    price: float
    stock: int = 0

    def __post_init__(self) -> None:
        self.sort_index = self.price  # sort by price

    def is_available(self) -> bool:
        return self.stock > 0


# --------------------------------------------------------------------------- #
#  Demo                                                                        #
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    print("=" * 60)
    print("Dataclasses Demo")
    print("=" * 60)

    # --- Person ---
    print("\n--- Person ---")
    alice = Person("  alice  ", 30, "ALICE@Example.COM", tags=["admin", "dev"])
    bob = Person("Bob", 25, "bob@example.com")
    print(alice)
    print(bob)
    print(f"  {alice.greet()}")
    # Auto-generated __eq__
    alice2 = Person("Alice", 30, "alice@example.com")
    print(f"  alice == alice2: {alice == alice2}")
    print(f"  alice == bob:    {alice == bob}")

    # --- Employee ---
    print("\n--- Employee ---")
    emp = Employee("carol", 35, "carol@corp.com", salary=80_000, department="Engineering")
    print(emp)
    print(f"  Annual bonus (10%): ${emp.annual_bonus():,.2f}")
    emp.promote(95_000, "Senior Engineering")
    print(f"  After promotion: {emp}")

    # --- Frozen Point ---
    print("\n--- Frozen Point ---")
    p1 = Point(0.0, 0.0)
    p2 = Point(3.0, 4.0)
    print(f"  p1={p1}  p2={p2}")
    print(f"  Distance p1->p2: {p1.distance_to(p2):.2f}")
    p3 = p1.translate(1.0, 1.0)
    print(f"  p1 translated by (1,1): {p3}")
    # Sorting points (order=True)
    points = [Point(3, 4), Point(1, 1), Point(2, 0), Point(0, 5)]
    print(f"  Sorted points: {sorted(points)}")
    # Frozen instances are hashable
    point_set = {p1, p2, p3}
    print(f"  Points in set: {point_set}")

    try:
        p1.x = 99  # type: ignore
    except Exception as e:
        print(f"  Cannot mutate frozen Point: {e}")

    # --- Product sorting ---
    print("\n--- Product sorting ---")
    products = [
        Product("Widget", 19.99, stock=100),
        Product("Gadget", 49.99, stock=0),
        Product("Doohickey", 9.99, stock=25),
        Product("Thingamajig", 99.99, stock=5),
    ]
    for p in sorted(products):
        avail = "in stock" if p.is_available() else "OUT OF STOCK"
        print(f"  {p.name:15s}  ${p.price:6.2f}  {avail}")

    # --- dataclasses utilities ---
    print("\n--- dataclasses utilities ---")
    print(f"  asdict(alice): {asdict(alice)}")
    print(f"  astuple(p2):   {astuple(p2)}")
    print(f"  fields(Person): {[f.name for f in fields(Person)]}")

    # --- Validation errors ---
    print("\n--- Validation errors ---")
    try:
        Person("", 30, "x@y.com")
    except ValueError as e:
        print(f"  {e}")
    try:
        Employee("Dan", 28, "dan@co.com", salary=-500)
    except ValueError as e:
        print(f"  {e}")
    try:
        Person("Eve", 200, "eve@y.com")
    except ValueError as e:
        print(f"  {e}")

    # Registry
    print(f"\n  Total Person instances created: {len(Person.get_registry())}")
