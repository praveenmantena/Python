# Data Structures

Pure Python implementations of fundamental data structures, covering linked lists, trees, graphs, and heaps.

## Files

| File | Contents |
|------|----------|
| `linked_list.py` | Singly & doubly linked list, reverse, cycle detection, find middle |
| `trees.py` | BST insert/search/delete, traversals, height, LCA, balance check |
| `graphs.py` | Adjacency list graph, BFS, DFS, topological sort, Dijkstra |
| `heaps.py` | MinHeap/MaxHeap, heap sort, k-largest, merge k sorted lists |

## Usage

```python
from linked_list import SinglyLinkedList
ll = SinglyLinkedList()
ll.append(1); ll.append(2); ll.append(3)
ll.reverse()
print(ll)  # 3 -> 2 -> 1

from trees import BST
bst = BST()
for v in [5, 3, 7, 1, 4]: bst.insert(v)
print(bst.inorder())  # [1, 3, 4, 5, 7]
```
