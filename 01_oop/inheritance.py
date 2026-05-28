"""
inheritance.py — Animal hierarchy demonstrating inheritance and polymorphism.

Covers:
- Base class definition
- Single inheritance with super()
- Method overriding (polymorphism)
- Abstract methods via abc
- isinstance() / issubclass() checks
- Method Resolution Order (MRO)
"""

from abc import ABC, abstractmethod


# --------------------------------------------------------------------------- #
#  Abstract Base Class                                                         #
# --------------------------------------------------------------------------- #

class Animal(ABC):
    """Abstract base class for all animals."""

    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age
        self._energy: int = 100  # starts fully energised

    # Abstract methods MUST be implemented by subclasses
    @abstractmethod
    def speak(self) -> str:
        """Return the sound the animal makes."""

    @abstractmethod
    def eat(self, food: str) -> str:
        """Consume food and restore energy."""

    # Concrete method shared by all subclasses
    def sleep(self) -> str:
        self._energy = min(100, self._energy + 30)
        return f"{self.name} is sleeping... (energy: {self._energy})"

    def describe(self) -> str:
        return (
            f"{type(self).__name__} named {self.name!r}, "
            f"age {self.age}, energy {self._energy}"
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, age={self.age})"


# --------------------------------------------------------------------------- #
#  Concrete subclasses                                                         #
# --------------------------------------------------------------------------- #

class Dog(Animal):
    """A loyal, energetic dog."""

    def __init__(self, name: str, age: int, breed: str) -> None:
        super().__init__(name, age)  # delegate to Animal.__init__
        self.breed = breed
        self._tricks: list[str] = []

    def speak(self) -> str:
        return f"{self.name} says: Woof! Woof!"

    def eat(self, food: str) -> str:
        self._energy = min(100, self._energy + 20)
        return f"{self.name} devours {food!r} enthusiastically. (energy: {self._energy})"

    def learn_trick(self, trick: str) -> None:
        self._tricks.append(trick)
        print(f"{self.name} learned a new trick: {trick!r}")

    def show_tricks(self) -> str:
        if not self._tricks:
            return f"{self.name} doesn't know any tricks yet."
        return f"{self.name} can: {', '.join(self._tricks)}"

    def __repr__(self) -> str:
        return f"Dog(name={self.name!r}, age={self.age}, breed={self.breed!r})"


class Cat(Animal):
    """An independent, graceful cat."""

    def __init__(self, name: str, age: int, indoor: bool = True) -> None:
        super().__init__(name, age)
        self.indoor = indoor
        self._lives_remaining: int = 9

    def speak(self) -> str:
        return f"{self.name} says: Meow~"

    def eat(self, food: str) -> str:
        self._energy = min(100, self._energy + 15)
        return f"{self.name} sniffs {food!r} and eats a little. (energy: {self._energy})"

    def purr(self) -> str:
        return f"{self.name} purrs contentedly..."

    @property
    def lives_remaining(self) -> int:
        return self._lives_remaining

    def __repr__(self) -> str:
        return f"Cat(name={self.name!r}, age={self.age}, indoor={self.indoor})"


class Bird(Animal):
    """A bird that can also fly."""

    def __init__(self, name: str, age: int, can_fly: bool = True) -> None:
        super().__init__(name, age)
        self.can_fly = can_fly

    def speak(self) -> str:
        return f"{self.name} says: Tweet! Tweet!"

    def eat(self, food: str) -> str:
        self._energy = min(100, self._energy + 10)
        return f"{self.name} pecks at {food!r}. (energy: {self._energy})"

    def fly(self) -> str:
        if not self.can_fly:
            return f"{self.name} cannot fly."
        if self._energy < 20:
            return f"{self.name} is too tired to fly."
        self._energy -= 15
        return f"{self.name} soars through the sky! (energy: {self._energy})"

    def __repr__(self) -> str:
        return f"Bird(name={self.name!r}, age={self.age}, can_fly={self.can_fly})"


# --------------------------------------------------------------------------- #
#  Parrot: multi-level inheritance                                              #
# --------------------------------------------------------------------------- #

class Parrot(Bird):
    """A talking parrot — extends Bird with mimicry."""

    def __init__(self, name: str, age: int, vocabulary: list[str] | None = None) -> None:
        super().__init__(name, age, can_fly=True)
        self.vocabulary: list[str] = vocabulary or []

    def speak(self) -> str:
        if self.vocabulary:
            import random
            phrase = random.choice(self.vocabulary)
            return f"{self.name} says: {phrase!r}"
        return f"{self.name} mimics: Squawk!"

    def learn_phrase(self, phrase: str) -> None:
        self.vocabulary.append(phrase)


# --------------------------------------------------------------------------- #
#  Helper functions demonstrating polymorphism                                 #
# --------------------------------------------------------------------------- #

def make_all_speak(animals: list[Animal]) -> None:
    """Polymorphic call — each animal uses its own speak()."""
    print("\n--- All animals speak ---")
    for animal in animals:
        print(f"  {animal.speak()}")


def feed_all(animals: list[Animal], food: str) -> None:
    """Feed every animal in the list."""
    print(f"\n--- Feeding all animals with {food!r} ---")
    for animal in animals:
        print(f"  {animal.eat(food)}")


def isinstance_demo(animals: list[Animal]) -> None:
    print("\n--- isinstance() checks ---")
    for animal in animals:
        label = type(animal).__name__
        checks = {
            "Animal":   isinstance(animal, Animal),
            "Dog":      isinstance(animal, Dog),
            "Cat":      isinstance(animal, Cat),
            "Bird":     isinstance(animal, Bird),
            "Parrot":   isinstance(animal, Parrot),
        }
        true_checks = [k for k, v in checks.items() if v]
        print(f"  {label:8s} {animal.name:10s} is a: {', '.join(true_checks)}")


# --------------------------------------------------------------------------- #
#  Demo                                                                        #
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    print("=" * 55)
    print("Animal Hierarchy Demo")
    print("=" * 55)

    # Create instances
    rex = Dog("Rex", 3, breed="German Shepherd")
    whiskers = Cat("Whiskers", 5, indoor=True)
    tweety = Bird("Tweety", 2, can_fly=True)
    polly = Parrot("Polly", 4, vocabulary=["Polly wants a cracker", "Hello there!", "Pretty bird"])
    penguin = Bird("Tux", 6, can_fly=False)

    animals: list[Animal] = [rex, whiskers, tweety, polly, penguin]

    # Polymorphism
    make_all_speak(animals)
    feed_all(animals, "seed mix")

    # Dog-specific behaviour
    print("\n--- Dog tricks ---")
    rex.learn_trick("sit")
    rex.learn_trick("shake")
    rex.learn_trick("roll over")
    print(f"  {rex.show_tricks()}")

    # Cat-specific behaviour
    print(f"\n--- Cat behaviour ---")
    print(f"  {whiskers.purr()}")
    print(f"  {whiskers.describe()}")
    print(f"  Lives remaining: {whiskers.lives_remaining}")

    # Bird flight
    print("\n--- Bird flight ---")
    print(f"  {tweety.fly()}")
    print(f"  {penguin.fly()}")

    # Parrot learns new phrase
    polly.learn_phrase("Who's a pretty bird?")
    print(f"\n--- Parrot speaks ---")
    for _ in range(3):
        print(f"  {polly.speak()}")

    # isinstance checks
    isinstance_demo(animals)

    # MRO
    print("\n--- Method Resolution Order (MRO) ---")
    for cls in [Dog, Cat, Bird, Parrot]:
        mro_names = [c.__name__ for c in cls.__mro__]
        print(f"  {cls.__name__:8s}: {' -> '.join(mro_names)}")

    # issubclass
    print("\n--- issubclass() checks ---")
    print(f"  Parrot is subclass of Bird:   {issubclass(Parrot, Bird)}")
    print(f"  Parrot is subclass of Animal: {issubclass(Parrot, Animal)}")
    print(f"  Dog    is subclass of Cat:    {issubclass(Dog, Cat)}")

    # Abstract class cannot be instantiated
    print("\n--- Abstract class protection ---")
    try:
        _ = Animal("Ghost", 0)  # type: ignore
    except TypeError as e:
        print(f"  Cannot instantiate Animal directly: {e}")

    print("\nDone.")
