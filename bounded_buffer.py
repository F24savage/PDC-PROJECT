"""Bounded buffer protected by one lock and two condition variables."""
import threading
from collections import deque


class BufferClosed(Exception):
    """Raised by put() on a closed buffer, or by get() on a closed and empty one."""


class BoundedBuffer:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self._items = deque()
        self._closed = False
        # One lock guards all shared state; both conditions use this same lock.
        self._lock = threading.Lock()
        self._not_full = threading.Condition(self._lock)    # producers wait here
        self._not_empty = threading.Condition(self._lock)   # consumers wait here
        # Statistics (also protected by the lock)
        self.max_size = 0
        self.producer_waits = 0
        self.consumer_waits = 0

    def put(self, item):
        with self._lock:
            # 'while', not 'if': the condition must be checked again after waking.
            while len(self._items) >= self.capacity and not self._closed:
                self.producer_waits += 1
                self._not_full.wait()          # releases the lock while sleeping
            if self._closed:
                raise BufferClosed()
            self._items.append(item)
            self.max_size = max(self.max_size, len(self._items))
            self._not_empty.notify()           # wake one waiting consumer

    def get(self):
        with self._lock:
            while not self._items and not self._closed:
                self.consumer_waits += 1
                self._not_empty.wait()
            if not self._items:                # closed and fully drained
                raise BufferClosed()
            item = self._items.popleft()
            self._not_full.notify()            # wake one waiting producer
            return item

    def close(self):
        """No more items will be added. Wakes every sleeper so nobody hangs."""
        with self._lock:
            self._closed = True
            self._not_empty.notify_all()
            self._not_full.notify_all()

    def __len__(self):
        with self._lock:
            return len(self._items)
