"""
magic_methods.py — Vector class demonstrating Python's data model (dunder methods).

Covers:
- __repr__ and __str__
- __add__, __sub__, __mul__ (scalar & dot product)
- __truediv__ (scalar division)
- __neg__ (unary negation)
- __abs__ (magnitude)
- __len__ (dimensionality)
- __eq__ and __lt__ (for sorting by magnitude)
- __iter__ and __getitem__ (iteration and indexing)
- __bool__ (truthiness — zero vector is falsy)
- __hash__ (so Vector can be used in sets/dicts)
- __format__ for format spec support
"""

import math
from typing import Iterator


class Vector:
    """An n-dimensional mathematical vector."""

    def __init__(self, *components: float) -> None:
        if not components:
            raise ValueError("Vector must have at least one component.")
        self._components: tuple[float, ...] = tuple(float(c) for c in components)

    # ------------------------------------------------------------------ #
    #  Representation                                                     #
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        """Machine-readable: can be eval'd back to a Vector."""
        comp_str = ", ".join(str(c) for c in self._components)
        return f"Vector({comp_str})"

    def __str__(self) -> str:
        """Human-readable: mathematical notation."""
        comp_str = ", ".join(f"{c:.2f}" for c in self._components)
        return f"<{comp_str}>"

    def __format__(self, spec: str) -> str:
        """Support format specifications like :.4f."""
        if spec == "":
            return str(self)
        comp_str = ", ".join(format(c, spec) for c in self._components)
        return f"<{comp_str}>"

    # ------------------------------------------------------------------ #
    #  Container protocol                                                 #
    # ------------------------------------------------------------------ #

    def __len__(self) -> int:
        """Number of dimensions."""
        return len(self._components)

    def __getitem__(self, index: int) -> float:
        return self._components[index]

    def __iter__(self) -> Iterator[float]:
        return iter(self._components)

    def __bool__(self) -> bool:
        """Zero vector is falsy."""
        return any(c != 0 for c in self._components)

    # ------------------------------------------------------------------ #
    #  Comparison                                                         #
    # ------------------------------------------------------------------ #

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return len(self) == len(other) and all(
            math.isclose(a, b) for a, b in zip(self._components, other._components)
        )

    def __lt__(self, other: "Vector") -> bool:
        """Sort vectors by magnitude."""
        return abs(self) < abs(other)

    def __hash__(self) -> int:
        return hash(self._components)

    # ------------------------------------------------------------------ #
    #  Arithmetic                                                         #
    # ------------------------------------------------------------------ #

    def _check_same_dim(self, other: "Vector") -> None:
        if len(self) != len(other):
            raise ValueError(
                f"Vectors must have the same dimension: "
                f"{len(self)} vs {len(other)}."
            )

    def __add__(self, other: "Vector") -> "Vector":
        self._check_same_dim(other)
        return Vector(*(a + b for a, b in zip(self, other)))

    def __sub__(self, other: "Vector") -> "Vector":
        self._check_same_dim(other)
        return Vector(*(a - b for a, b in zip(self, other)))

    def __mul__(self, other: "Vector | float") -> "Vector | float":
        """Scalar multiplication or dot product."""
        if isinstance(other, (int, float)):
            return Vector(*(c * other for c in self))
        if isinstance(other, Vector):
            self._check_same_dim(other)
            return sum(a * b for a, b in zip(self, other))  # dot product → float
        return NotImplemented

    def __rmul__(self, scalar: float) -> "Vector":
        """Support scalar * vector (right-hand side)."""
        return self.__mul__(scalar)

    def __truediv__(self, scalar: float) -> "Vector":
        if scalar == 0:
            raise ZeroDivisionError("Cannot divide vector by zero.")
        return Vector(*(c / scalar for c in self))

    def __neg__(self) -> "Vector":
        return Vector(*(-c for c in self))

    def __abs__(self) -> float:
        """Euclidean magnitude (L2 norm)."""
        return math.sqrt(sum(c ** 2 for c in self))

    # ------------------------------------------------------------------ #
    #  Mathematical operations                                            #
    # ------------------------------------------------------------------ #

    def normalize(self) -> "Vector":
        """Return the unit vector in the same direction."""
        magnitude = abs(self)
        if magnitude == 0:
            raise ValueError("Cannot normalize the zero vector.")
        return self / magnitude

    def dot(self, other: "Vector") -> float:
        """Explicit dot product method."""
        return self * other  # type: ignore[return-value]

    def cross(self, other: "Vector") -> "Vector":
        """Cross product for 3-D vectors only."""
        if len(self) != 3 or len(other) != 3:
            raise ValueError("Cross product is only defined for 3-D vectors.")
        a, b = self._components, other._components
        return Vector(
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )

    def angle_to(self, other: "Vector") -> float:
        """Return angle between two vectors in radians."""
        cos_theta = self.dot(other) / (abs(self) * abs(other))
        cos_theta = max(-1.0, min(1.0, cos_theta))  # numerical clamp
        return math.acos(cos_theta)


# --------------------------------------------------------------------------- #
#  Demo                                                                        #
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    print("=" * 55)
    print("Vector Magic Methods Demo")
    print("=" * 55)

    v1 = Vector(1, 2, 3)
    v2 = Vector(4, 5, 6)
    v3 = Vector(0, 0, 0)

    print(f"\nv1 = {v1}")
    print(f"v2 = {v2}")
    print(f"v3 (zero) = {v3}")

    # repr vs str
    print(f"\nrepr(v1) = {repr(v1)}")
    print(f"str(v1)  = {str(v1)}")
    print(f"format   = {v1:.4f}")

    # Arithmetic
    print(f"\nv1 + v2 = {v1 + v2}")
    print(f"v1 - v2 = {v1 - v2}")
    print(f"v1 * 3  = {v1 * 3}")
    print(f"3 * v1  = {3 * v1}")
    print(f"v1 / 2  = {v1 / 2}")
    print(f"-v1     = {-v1}")

    # Dot product
    dot = v1 * v2
    print(f"\nv1 · v2 (dot) = {dot}")
    print(f"v1.dot(v2)    = {v1.dot(v2)}")

    # Cross product
    cross = v1.cross(v2)
    print(f"\nv1 × v2 (cross) = {cross}")

    # Magnitude
    print(f"\n|v1| = {abs(v1):.4f}")
    print(f"|v2| = {abs(v2):.4f}")

    # Normalize
    unit = v1.normalize()
    print(f"\nv1 normalized  = {unit:.4f}")
    print(f"|unit| = {abs(unit):.6f}  (should be 1.0)")

    # Angle
    angle_rad = v1.angle_to(v2)
    print(f"\nAngle between v1 and v2: {math.degrees(angle_rad):.2f}°")

    # Container protocol
    print(f"\nlen(v1) = {len(v1)}   (dimensions)")
    print(f"v1[0]   = {v1[0]}")
    print(f"List from v1: {list(v1)}")

    # bool
    print(f"\nbool(v1) = {bool(v1)}   (non-zero)")
    print(f"bool(v3) = {bool(v3)}   (zero vector)")

    # Equality and hashing
    v1_copy = Vector(1, 2, 3)
    print(f"\nv1 == v1_copy: {v1 == v1_copy}")
    print(f"v1 == v2:      {v1 == v2}")
    print(f"Vectors in set: {len({v1, v2, v1_copy})} unique (v1 and v1_copy are same)")

    # Sorting by magnitude
    vectors = [Vector(3, 4), Vector(1, 1), Vector(5, 5, 5), Vector(0, 2)]
    print(f"\nVectors sorted by magnitude:")
    for v in sorted(vectors):
        print(f"  {str(v):20s}  |v| = {abs(v):.4f}")

    # Error cases
    print("\nError cases:")
    try:
        v1 + Vector(1, 2)  # different dimensions
    except ValueError as e:
        print(f"  {e}")

    try:
        v3.normalize()
    except ValueError as e:
        print(f"  {e}")

    try:
        v1 / 0
    except ZeroDivisionError as e:
        print(f"  {e}")
