"""Singly and doubly linked list implementations."""
from __future__ import annotations
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Singly Linked List
# ---------------------------------------------------------------------------

class SNode:
    def __init__(self, data: Any):
        self.data = data
        self.next: Optional[SNode] = None


class SinglyLinkedList:
    def __init__(self):
        self.head: Optional[SNode] = None
        self._size = 0

    def append(self, data: Any) -> None:
        node = SNode(data)
        if not self.head:
            self.head = node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = node
        self._size += 1

    def prepend(self, data: Any) -> None:
        node = SNode(data)
        node.next = self.head
        self.head = node
        self._size += 1

    def delete(self, data: Any) -> bool:
        if not self.head:
            return False
        if self.head.data == data:
            self.head = self.head.next
            self._size -= 1
            return True
        cur = self.head
        while cur.next:
            if cur.next.data == data:
                cur.next = cur.next.next
                self._size -= 1
                return True
            cur = cur.next
        return False

    def reverse(self) -> None:
        prev, cur = None, self.head
        while cur:
            nxt = cur.next
            cur.next = prev
            prev = cur
            cur = nxt
        self.head = prev

    def find_middle(self) -> Optional[Any]:
        """Floyd's slow/fast pointer — O(n), O(1)."""
        slow = fast = self.head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        return slow.data if slow else None

    def has_cycle(self) -> bool:
        """Floyd's cycle detection."""
        slow = fast = self.head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False

    def to_list(self) -> list:
        result, cur = [], self.head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        return " -> ".join(str(x) for x in self.to_list())


# ---------------------------------------------------------------------------
# Doubly Linked List
# ---------------------------------------------------------------------------

class DNode:
    def __init__(self, data: Any):
        self.data = data
        self.prev: Optional[DNode] = None
        self.next: Optional[DNode] = None


class DoublyLinkedList:
    def __init__(self):
        self.head: Optional[DNode] = None
        self.tail: Optional[DNode] = None
        self._size = 0

    def append(self, data: Any) -> None:
        node = DNode(data)
        if not self.tail:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1

    def prepend(self, data: Any) -> None:
        node = DNode(data)
        if not self.head:
            self.head = self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self._size += 1

    def delete(self, data: Any) -> bool:
        cur = self.head
        while cur:
            if cur.data == data:
                if cur.prev:
                    cur.prev.next = cur.next
                else:
                    self.head = cur.next
                if cur.next:
                    cur.next.prev = cur.prev
                else:
                    self.tail = cur.prev
                self._size -= 1
                return True
            cur = cur.next
        return False

    def reverse(self) -> None:
        cur = self.head
        while cur:
            cur.prev, cur.next = cur.next, cur.prev
            cur = cur.prev  # moved forward (was next)
        self.head, self.tail = self.tail, self.head

    def to_list(self) -> list:
        result, cur = [], self.head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def to_list_reversed(self) -> list:
        result, cur = [], self.tail
        while cur:
            result.append(cur.data)
            cur = cur.prev
        return result

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        return " <-> ".join(str(x) for x in self.to_list())


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    sll = SinglyLinkedList()
    for v in [1, 2, 3, 4, 5]:
        sll.append(v)
    print("Original:", sll)
    print("Middle:", sll.find_middle())
    sll.reverse()
    print("Reversed:", sll)

    dll = DoublyLinkedList()
    for v in [10, 20, 30]:
        dll.append(v)
    dll.prepend(5)
    print("\nDoubly:", dll)
    print("Reversed:", dll.to_list_reversed())
    dll.delete(20)
    print("After delete 20:", dll)
