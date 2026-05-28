"""Binary Search Tree with traversals, LCA, and balance check."""
from __future__ import annotations
from typing import Any, Optional
from collections import deque


class TreeNode:
    def __init__(self, val: Any):
        self.val = val
        self.left: Optional[TreeNode] = None
        self.right: Optional[TreeNode] = None


class BST:
    def __init__(self):
        self.root: Optional[TreeNode] = None

    # --- Insertion ---

    def insert(self, val: Any) -> None:
        self.root = self._insert(self.root, val)

    def _insert(self, node: Optional[TreeNode], val: Any) -> TreeNode:
        if not node:
            return TreeNode(val)
        if val < node.val:
            node.left = self._insert(node.left, val)
        elif val > node.val:
            node.right = self._insert(node.right, val)
        return node

    # --- Search ---

    def search(self, val: Any) -> bool:
        return self._search(self.root, val)

    def _search(self, node: Optional[TreeNode], val: Any) -> bool:
        if not node:
            return False
        if val == node.val:
            return True
        return self._search(node.left if val < node.val else node.right, val)

    # --- Delete ---

    def delete(self, val: Any) -> None:
        self.root = self._delete(self.root, val)

    def _delete(self, node: Optional[TreeNode], val: Any) -> Optional[TreeNode]:
        if not node:
            return None
        if val < node.val:
            node.left = self._delete(node.left, val)
        elif val > node.val:
            node.right = self._delete(node.right, val)
        else:
            if not node.left:
                return node.right
            if not node.right:
                return node.left
            # Replace with in-order successor (smallest in right subtree)
            successor = node.right
            while successor.left:
                successor = successor.left
            node.val = successor.val
            node.right = self._delete(node.right, successor.val)
        return node

    # --- Traversals ---

    def inorder(self) -> list:
        result = []
        def _inorder(node):
            if node:
                _inorder(node.left)
                result.append(node.val)
                _inorder(node.right)
        _inorder(self.root)
        return result

    def preorder(self) -> list:
        result = []
        def _pre(node):
            if node:
                result.append(node.val)
                _pre(node.left)
                _pre(node.right)
        _pre(self.root)
        return result

    def postorder(self) -> list:
        result = []
        def _post(node):
            if node:
                _post(node.left)
                _post(node.right)
                result.append(node.val)
        _post(self.root)
        return result

    def level_order(self) -> list[list]:
        if not self.root:
            return []
        result, queue = [], deque([self.root])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            result.append(level)
        return result

    # --- Height ---

    def height(self) -> int:
        def _height(node):
            if not node:
                return 0
            return 1 + max(_height(node.left), _height(node.right))
        return _height(self.root)

    # --- Lowest Common Ancestor ---

    def lca(self, p: Any, q: Any) -> Optional[Any]:
        node = self._lca(self.root, p, q)
        return node.val if node else None

    def _lca(self, node: Optional[TreeNode], p: Any, q: Any) -> Optional[TreeNode]:
        if not node:
            return None
        if p < node.val and q < node.val:
            return self._lca(node.left, p, q)
        if p > node.val and q > node.val:
            return self._lca(node.right, p, q)
        return node

    # --- Balance Check ---

    def is_balanced(self) -> bool:
        def _check(node) -> int:
            if not node:
                return 0
            left = _check(node.left)
            if left == -1:
                return -1
            right = _check(node.right)
            if right == -1:
                return -1
            if abs(left - right) > 1:
                return -1
            return 1 + max(left, right)
        return _check(self.root) != -1


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    bst = BST()
    for v in [5, 3, 7, 1, 4, 6, 8]:
        bst.insert(v)

    print("Inorder:", bst.inorder())
    print("Preorder:", bst.preorder())
    print("Level order:", bst.level_order())
    print("Height:", bst.height())
    print("Is balanced:", bst.is_balanced())
    print("LCA(1, 4):", bst.lca(1, 4))
    print("LCA(6, 8):", bst.lca(6, 8))

    bst.delete(3)
    print("After delete 3:", bst.inorder())
