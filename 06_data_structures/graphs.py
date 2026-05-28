"""Graph with BFS, DFS, topological sort, cycle detection, and Dijkstra."""
from __future__ import annotations
from collections import defaultdict, deque
import heapq
from typing import Any


class Graph:
    def __init__(self, directed: bool = False):
        self.directed = directed
        self.adj: dict[Any, list[tuple[Any, int]]] = defaultdict(list)

    def add_edge(self, u: Any, v: Any, weight: int = 1) -> None:
        self.adj[u].append((v, weight))
        if not self.directed:
            self.adj[v].append((u, weight))

    def add_vertex(self, v: Any) -> None:
        if v not in self.adj:
            self.adj[v] = []

    def vertices(self) -> list:
        return list(self.adj.keys())

    # --- BFS ---

    def bfs(self, start: Any) -> list:
        visited = set()
        order = []
        queue = deque([start])
        visited.add(start)
        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor, _ in self.adj[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def shortest_path_unweighted(self, start: Any, end: Any) -> Optional[list]:
        """BFS shortest path (unweighted)."""
        parent = {start: None}
        queue = deque([start])
        while queue:
            node = queue.popleft()
            if node == end:
                path = []
                while node is not None:
                    path.append(node)
                    node = parent[node]
                return path[::-1]
            for neighbor, _ in self.adj[node]:
                if neighbor not in parent:
                    parent[neighbor] = node
                    queue.append(neighbor)
        return None

    # --- DFS ---

    def dfs(self, start: Any) -> list:
        visited = set()
        order = []

        def _dfs(node):
            visited.add(node)
            order.append(node)
            for neighbor, _ in self.adj[node]:
                if neighbor not in visited:
                    _dfs(neighbor)

        _dfs(start)
        return order

    def dfs_iterative(self, start: Any) -> list:
        visited = set()
        order = []
        stack = [start]
        while stack:
            node = stack.pop()
            if node not in visited:
                visited.add(node)
                order.append(node)
                for neighbor, _ in reversed(self.adj[node]):
                    if neighbor not in visited:
                        stack.append(neighbor)
        return order

    # --- Topological Sort (Kahn's algorithm, directed only) ---

    def topological_sort(self) -> list:
        if not self.directed:
            raise ValueError("Topological sort requires a directed graph")
        in_degree = defaultdict(int)
        for u in self.adj:
            for v, _ in self.adj[u]:
                in_degree[v] += 1
        queue = deque(v for v in self.adj if in_degree[v] == 0)
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor, _ in self.adj[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        if len(order) != len(self.adj):
            raise ValueError("Graph has a cycle — topological sort impossible")
        return order

    # --- Cycle Detection ---

    def has_cycle(self) -> bool:
        if self.directed:
            return self._has_cycle_directed()
        return self._has_cycle_undirected()

    def _has_cycle_directed(self) -> bool:
        WHITE, GRAY, BLACK = 0, 1, 2
        color = defaultdict(int)

        def _dfs(node) -> bool:
            color[node] = GRAY
            for neighbor, _ in self.adj[node]:
                if color[neighbor] == GRAY:
                    return True
                if color[neighbor] == WHITE and _dfs(neighbor):
                    return True
            color[node] = BLACK
            return False

        return any(_dfs(v) for v in self.adj if color[v] == WHITE)

    def _has_cycle_undirected(self) -> bool:
        visited = set()

        def _dfs(node, parent) -> bool:
            visited.add(node)
            for neighbor, _ in self.adj[node]:
                if neighbor not in visited:
                    if _dfs(neighbor, node):
                        return True
                elif neighbor != parent:
                    return True
            return False

        return any(_dfs(v, None) for v in self.adj if v not in visited)

    # --- Dijkstra ---

    def dijkstra(self, start: Any) -> dict[Any, int]:
        dist = defaultdict(lambda: float("inf"))
        dist[start] = 0
        heap = [(0, start)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in self.adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    heapq.heappush(heap, (dist[v], v))
        return dict(dist)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Undirected weighted graph
    g = Graph(directed=False)
    edges = [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5), ("C", "D", 8)]
    for u, v, w in edges:
        g.add_edge(u, v, w)

    print("BFS from A:", g.bfs("A"))
    print("DFS from A:", g.dfs("A"))
    print("Dijkstra from A:", g.dijkstra("A"))
    print("Has cycle:", g.has_cycle())

    # Directed graph — topological sort
    dag = Graph(directed=True)
    for u, v in [("A", "C"), ("B", "C"), ("B", "D"), ("C", "E"), ("D", "F"), ("E", "F")]:
        dag.add_edge(u, v)
    print("\nTopological order:", dag.topological_sort())
    print("Has cycle:", dag.has_cycle())
