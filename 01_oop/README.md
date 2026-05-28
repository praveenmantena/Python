# Section 01 — Object-Oriented Programming

## Learning Objectives

By the end of this section you will be able to:

1. **classes_basics.py** — Define classes with `__init__`, instance methods, class variables, and properties. Understand the difference between instance and class state.

2. **inheritance.py** — Create class hierarchies with single and multi-level inheritance. Use `super()` correctly. Understand method resolution order (MRO). Apply polymorphism.

3. **abstract_classes.py** — Use `abc.ABC` and `@abstractmethod` to define interfaces. Understand why abstract classes prevent direct instantiation and enforce contracts.

4. **dataclasses_example.py** — Replace boilerplate `__init__`/`__repr__`/`__eq__` with `@dataclass`. Use `field()` for defaults and metadata. Validate data in `__post_init__`. Use `frozen=True` for immutable value objects.

5. **magic_methods.py** — Implement dunder methods to make objects behave like built-in types: arithmetic, comparisons, length, string representation, and iteration.

## Key Concepts

| Concept | File | Key Methods/Decorators |
|---|---|---|
| Encapsulation | classes_basics.py | `@property`, `__init__` |
| Inheritance | inheritance.py | `super()`, `isinstance()` |
| Abstraction | abstract_classes.py | `@abstractmethod`, `ABC` |
| Value Objects | dataclasses_example.py | `@dataclass`, `field()` |
| Operator Overloading | magic_methods.py | `__add__`, `__eq__`, `__lt__` |

## Running

```bash
python 01_oop/classes_basics.py
python 01_oop/inheritance.py
python 01_oop/abstract_classes.py
python 01_oop/dataclasses_example.py
python 01_oop/magic_methods.py
```

## Further Reading

- [Python Data Model](https://docs.python.org/3/reference/datamodel.html)
- [abc module](https://docs.python.org/3/library/abc.html)
- [dataclasses module](https://docs.python.org/3/library/dataclasses.html)
