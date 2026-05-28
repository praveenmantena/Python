"""
abstract_classes.py — Shape ABC with Circle, Rectangle, Triangle implementations.

Covers:
- abc.ABC and @abstractmethod
- Enforcing interface contracts
- Sorting objects by computed property
- @property in abstract classes
"""

import math
from abc import ABC, abstractmethod


# --------------------------------------------------------------------------- #
#  Abstract Base Class                                                         #
# --------------------------------------------------------------------------- #

class Shape(ABC):
    """Abstract base for all 2-D shapes."""

    @abstractmethod
    def area(self) -> float:
        """Return the area of the shape."""

    @abstractmethod
    def perimeter(self) -> float:
        """Return the perimeter (circumference) of the shape."""

    # Concrete method available to all subclasses
    def describe(self) -> str:
        return (
            f"{type(self).__name__:>12s} | "
            f"area={self.area():>10.4f} | "
            f"perimeter={self.perimeter():>10.4f}"
        )

    def is_larger_than(self, other: "Shape") -> bool:
        return self.area() > other.area()

    # Support sorting via standard operators
    def __lt__(self, other: "Shape") -> bool:
        return self.area() < other.area()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Shape):
            return NotImplemented
        return math.isclose(self.area(), other.area())

    def __repr__(self) -> str:
        return f"{type(self).__name__}(area={self.area():.4f})"


# --------------------------------------------------------------------------- #
#  Concrete Implementations                                                    #
# --------------------------------------------------------------------------- #

class Circle(Shape):
    """A circle defined by its radius."""

    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError(f"Radius must be positive, got {radius}.")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self.radius

    def __repr__(self) -> str:
        return f"Circle(radius={self.radius})"


class Rectangle(Shape):
    """A rectangle defined by width and height."""

    def __init__(self, width: float, height: float) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive.")
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

    @property
    def is_square(self) -> bool:
        return math.isclose(self.width, self.height)

    def __repr__(self) -> str:
        return f"Rectangle(width={self.width}, height={self.height})"


class Triangle(Shape):
    """A triangle defined by three side lengths (Heron's formula)."""

    def __init__(self, a: float, b: float, c: float) -> None:
        sides = (a, b, c)
        if any(s <= 0 for s in sides):
            raise ValueError("All sides must be positive.")
        # Triangle inequality
        if not (a + b > c and a + c > b and b + c > a):
            raise ValueError(
                f"Sides {a}, {b}, {c} do not form a valid triangle."
            )
        self.a = a
        self.b = b
        self.c = c

    def area(self) -> float:
        s = self.perimeter() / 2  # semi-perimeter
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

    def perimeter(self) -> float:
        return self.a + self.b + self.c

    @property
    def kind(self) -> str:
        sides = sorted([self.a, self.b, self.c])
        if math.isclose(sides[0], sides[1]) and math.isclose(sides[1], sides[2]):
            return "equilateral"
        if math.isclose(sides[0], sides[1]) or math.isclose(sides[1], sides[2]):
            return "isosceles"
        return "scalene"

    def __repr__(self) -> str:
        return f"Triangle(a={self.a}, b={self.b}, c={self.c})"


class Square(Rectangle):
    """A square — specialisation of Rectangle."""

    def __init__(self, side: float) -> None:
        super().__init__(side, side)

    def __repr__(self) -> str:
        return f"Square(side={self.width})"


# --------------------------------------------------------------------------- #
#  Utility functions                                                           #
# --------------------------------------------------------------------------- #

def print_shapes_table(shapes: list[Shape]) -> None:
    print(f"\n{'Shape':>12s} | {'Area':>10s} | {'Perimeter':>10s}")
    print("-" * 40)
    for shape in shapes:
        print(shape.describe())


def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)


# --------------------------------------------------------------------------- #
#  Demo                                                                        #
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    print("=" * 55)
    print("Shape Hierarchy Demo")
    print("=" * 55)

    shapes: list[Shape] = [
        Circle(5),
        Circle(3),
        Rectangle(4, 6),
        Rectangle(10, 2),
        Square(4),
        Triangle(3, 4, 5),
        Triangle(6, 6, 6),
        Triangle(5, 12, 13),
    ]

    # Print table
    print_shapes_table(shapes)

    # Sort by area (uses __lt__)
    sorted_shapes = sorted(shapes)
    print("\nShapes sorted by area (ascending):")
    for i, s in enumerate(sorted_shapes, 1):
        print(f"  {i}. {s!r:40s}  area={s.area():.4f}")

    # Total area
    print(f"\nTotal area of all shapes: {total_area(shapes):.4f}")

    # Largest and smallest
    print(f"\nLargest shape:  {max(shapes)!r}")
    print(f"Smallest shape: {min(shapes)!r}")

    # Comparisons
    c = Circle(5)
    r = Rectangle(4, 6)
    print(f"\nCircle(r=5).area()     = {c.area():.4f}")
    print(f"Rectangle(4,6).area()  = {r.area():.4f}")
    print(f"Circle > Rectangle?    {c.is_larger_than(r)}")

    # Square is_square check
    sq = Square(4)
    rect = Rectangle(4, 5)
    print(f"\nSquare(4).is_square:      {sq.is_square}")
    print(f"Rectangle(4,5).is_square: {rect.is_square}")

    # Triangle kinds
    print("\nTriangle kinds:")
    for tri in [Triangle(6, 6, 6), Triangle(5, 5, 8), Triangle(3, 4, 5)]:
        print(f"  {tri!r}  -> {tri.kind}")

    # Abstract class protection
    print("\n--- Abstract class protection ---")
    try:
        _ = Shape()  # type: ignore
    except TypeError as e:
        print(f"  Cannot instantiate Shape: {e}")

    # Invalid shapes
    print("\n--- Invalid shape detection ---")
    try:
        Triangle(1, 2, 10)
    except ValueError as e:
        print(f"  {e}")

    try:
        Circle(-3)
    except ValueError as e:
        print(f"  {e}")
