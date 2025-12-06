"""
FILO (First-In-Last-Out) stack implementation for DNA Virtual Machine.
This is the core data structure used by the Darwinbots DNA execution system.
"""

from typing import Any, List, Optional


class Stack:
    """
    FILO stack for DNA VM operations.
    """
    
    def __init__(self, max_size: int = 1000):
        """
        Initialize the stack.
        
        Args:
            max_size: Maximum stack size to prevent overflow
        """
        self._items: List[float] = []
        self.max_size = max_size
        
    def push(self, value: float) -> bool:
        """
        Push a value onto the stack.
        
        Args:
            value: Value to push
            
        Returns:
            True if successful, False if stack is full
        """
        if len(self._items) >= self.max_size:
            return False
        self._items.append(float(value))
        return True
    
    def pop(self) -> float:
        """
        Pop a value from the stack.
        
        Returns:
            Popped value, or 0 if stack is empty
        """
        if self._items:
            return self._items.pop()
        return 0.0
    
    def peek(self, depth: int = 0) -> float:
        """
        Look at a value on the stack without removing it.
        
        Args:
            depth: How deep to look (0 = top of stack)
            
        Returns:
            Value at the given depth, or 0 if out of range
        """
        if 0 <= depth < len(self._items):
            return self._items[-(depth + 1)]
        return 0.0
    
    def size(self) -> int:
        """
        Get the current stack size.
        
        Returns:
            Number of items on the stack
        """
        return len(self._items)
    
    def clear(self) -> None:
        """
        Clear all items from the stack.
        """
        self._items.clear()
    
    def duplicate(self) -> bool:
        """
        Duplicate the top value on the stack.
        
        Returns:
            True if successful, False if stack is empty or full
        """
        if self._items and len(self._items) < self.max_size:
            self._items.append(self._items[-1])
            return True
        return False
    
    def swap(self) -> bool:
        """
        Swap the top two values on the stack.
        
        Returns:
            True if successful, False if less than 2 items
        """
        if len(self._items) >= 2:
            self._items[-1], self._items[-2] = self._items[-2], self._items[-1]
            return True
        return False
    
    def rotate(self, n: int = 3) -> bool:
        """
        Rotate the top n items on the stack.
        
        Args:
            n: Number of items to rotate
            
        Returns:
            True if successful, False if not enough items
        """
        if len(self._items) >= n and n > 0:
            # Rotate top n items (move top to n-th position)
            self._items[-n:] = [self._items[-1]] + self._items[-n:-1]
            return True
        return False
    
    def __repr__(self) -> str:
        """String representation of the stack."""
        return f"Stack({self._items})"
