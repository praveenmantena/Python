# Section 04 — Design Patterns

## What are Design Patterns?

Design patterns are reusable solutions to commonly occurring problems in software design.
Introduced by the "Gang of Four" (GoF) in *Design Patterns: Elements of Reusable
Object-Oriented Software* (1994), they fall into three categories:

| Category | Intent | Patterns covered |
|---|---|---|
| **Creational** | How objects are created | Singleton, Factory, Abstract Factory, Builder, Prototype |
| **Structural** | How objects are composed | Adapter, Decorator, Facade, Proxy, Composite |
| **Behavioral** | How objects communicate | Observer, Strategy, Command, Template Method, Chain of Responsibility, Iterator |

## Learning Objectives

### 1. creational.py
- **Singleton** — ensure only one instance exists (thread-safe with metaclass)
- **Factory Method** — delegate object creation to subclasses
- **Abstract Factory** — create families of related objects without specifying concrete classes
- **Builder** — construct complex objects step-by-step with method chaining
- **Prototype** — clone existing objects using `copy.deepcopy`

### 2. structural.py
- **Adapter** — convert an incompatible interface into the one clients expect
- **Decorator** — attach additional responsibilities to objects dynamically
- **Facade** — provide a simplified interface to a complex subsystem
- **Proxy** — control access to an object (lazy loading, caching, logging)
- **Composite** — treat individual objects and groups uniformly

### 3. behavioral.py
- **Observer** — notify dependents when state changes (with weakref to avoid leaks)
- **Strategy** — encapsulate interchangeable algorithms behind a common interface
- **Command** — encapsulate a request as an object; supports undo/redo
- **Template Method** — define algorithm skeleton; let subclasses fill in steps
- **Chain of Responsibility** — pass a request along a chain of handlers
- **Iterator** — sequential access without exposing internal structure

## Python-specific notes

Python often makes classic GoF patterns simpler or unnecessary:

| Pattern | Python idiom |
|---|---|
| Singleton | Module-level objects, `functools.lru_cache` |
| Iterator | `__iter__`/`__next__`, generators |
| Strategy | First-class functions (pass a callable) |
| Decorator | `@decorator` syntax, `functools.wraps` |
| Template Method | ABC with hook methods |
| Observer | `signal` libraries, `dataclasses` observers |

The implementations here show both the classic OOP approach and Python-idiomatic alternatives.

## Running

```bash
python 04_design_patterns/creational.py
python 04_design_patterns/structural.py
python 04_design_patterns/behavioral.py
```

## Further Reading

- [Refactoring.Guru — Design Patterns](https://refactoring.guru/design-patterns)
- [Python Patterns](https://python-patterns.guide/)
- [GoF book](https://en.wikipedia.org/wiki/Design_Patterns)
