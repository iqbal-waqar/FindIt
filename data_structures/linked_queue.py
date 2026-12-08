"""FIFO queue built on linked nodes, written from scratch.

Used in FindIt for:
    1. Claim requests on an item - the finder reviews them first come, first served.
    2. Match requests - every new found item / lost alert waits here until the
       matcher processes it.

enqueue, dequeue, peek = O(1)
"""


class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    def __init__(self):
        self._front = None   # dequeue from here
        self._rear = None    # enqueue here
        self._size = 0

    def enqueue(self, data):
        node = _Node(data)
        if self._rear is None:
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self):
        if self._front is None:
            raise IndexError("dequeue from an empty queue")
        node = self._front
        self._front = node.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return node.data

    def peek(self):
        if self._front is None:
            raise IndexError("peek at an empty queue")
        return self._front.data

    def is_empty(self):
        return self._size == 0

    def clear(self):
        self._front = self._rear = None
        self._size = 0

    def to_list(self):
        return list(self)

    def __len__(self):
        return self._size

    def __iter__(self):
        node = self._front
        while node is not None:
            yield node.data
            node = node.next
