"""MinHeap, MaxHeap, heap sort, k-largest, and merge k sorted lists."""
import heapq
from typing import Any


# ---------------------------------------------------------------------------
# MinHeap — manual implementation
# ---------------------------------------------------------------------------

class MinHeap:
    def __init__(self):
        self._data: list[Any] = []

    def push(self, val: Any) -> None:
        self._data.append(val)
        self._sift_up(len(self._data) - 1)

    def pop(self) -> Any:
        if not self._data:
            raise IndexError("pop from empty heap")
        self._swap(0, len(self._data) - 1)
        val = self._data.pop()
        if self._data:
            self._sift_down(0)
        return val

    def peek(self) -> Any:
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def _sift_up(self, i: int) -> None:
        while i > 0:
            parent = (i - 1) // 2
            if self._data[i] < self._data[parent]:
                self._swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self._data)
        while True:
            smallest = i
            left, right = 2 * i + 1, 2 * i + 2
            if left < n and self._data[left] < self._data[smallest]:
                smallest = left
            if right < n and self._data[right] < self._data[smallest]:
                smallest = right
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest

    def _swap(self, i: int, j: int) -> None:
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"MinHeap({self._data})"


# ---------------------------------------------------------------------------
# MaxHeap — wraps MinHeap by negating values
# ---------------------------------------------------------------------------

class MaxHeap:
    def __init__(self):
        self._heap = MinHeap()

    def push(self, val: Any) -> None:
        self._heap.push(-val)

    def pop(self) -> Any:
        return -self._heap.pop()

    def peek(self) -> Any:
        return -self._heap.peek()

    def __len__(self) -> int:
        return len(self._heap)


# ---------------------------------------------------------------------------
# Heap sort
# ---------------------------------------------------------------------------

def heap_sort(arr: list) -> list:
    """In-place heap sort using heapq (ascending)."""
    heapq.heapify(arr)
    return [heapq.heappop(arr) for _ in range(len(arr))]


# ---------------------------------------------------------------------------
# K largest / K smallest
# ---------------------------------------------------------------------------

def k_largest(nums: list[int], k: int) -> list[int]:
    """Return k largest elements using a min-heap of size k — O(n log k)."""
    heap: list[int] = []
    for num in nums:
        heapq.heappush(heap, num)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap, reverse=True)


def k_smallest(nums: list[int], k: int) -> list[int]:
    """Return k smallest using a max-heap of size k — O(n log k)."""
    heap: list[int] = []
    for num in nums:
        heapq.heappush(heap, -num)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(-x for x in heap)


# ---------------------------------------------------------------------------
# Merge k sorted lists
# ---------------------------------------------------------------------------

def merge_k_sorted(lists: list[list[int]]) -> list[int]:
    """Merge k sorted lists into one sorted list — O(n log k)."""
    result: list[int] = []
    # heap entries: (value, list_index, element_index)
    heap: list[tuple[int, int, int]] = []
    for i, lst in enumerate(lists):
        if lst:
            heapq.heappush(heap, (lst[0], i, 0))

    while heap:
        val, i, j = heapq.heappop(heap)
        result.append(val)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))

    return result


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mh = MinHeap()
    for v in [5, 3, 8, 1, 9, 2]:
        mh.push(v)
    print("MinHeap:", mh)
    print("Pop sequence:", [mh.pop() for _ in range(len(mh))])

    mx = MaxHeap()
    for v in [5, 3, 8, 1, 9, 2]:
        mx.push(v)
    print("\nMaxHeap pop sequence:", [mx.pop() for _ in range(len(mx))])

    arr = [5, 3, 8, 1, 9, 2, 7, 4, 6]
    print("\nHeap sort:", heap_sort(arr[:]))
    print("K=3 largest:", k_largest(arr, 3))
    print("K=3 smallest:", k_smallest(arr, 3))

    lists = [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
    print("\nMerge k sorted:", merge_k_sorted(lists))
