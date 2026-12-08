"""Singly linked list, written from scratch.

Used in FindIt for the history of an item. Each node is one event:
    Posted -> Claim requested -> Claim accepted -> Returned

append (with tail pointer) = O(1), traversal = O(n)
"""


class HistoryNode:
    __slots__ = ("event", "next")

    def __init__(self, event):
        self.event = event
        self.next = None


class HistoryLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, event):
        """Add the newest event at the end."""
        node = HistoryNode(event)
        if self.head is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

    def prepend(self, event):
        node = HistoryNode(event)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self._size += 1
        return node

    def first(self):
        return self.head.event if self.head else None

    def last(self):
        return self.tail.event if self.tail else None

    def find(self, predicate):
        """Return the first event for which predicate(event) is True."""
        node = self.head
        while node is not None:
            if predicate(node.event):
                return node.event
            node = node.next
        return None

    def to_list(self):
        return list(self)

    def to_reversed_list(self):
        """Newest first, built by walking the list once."""
        result = []
        node = self.head
        while node is not None:
            result.insert(0, node.event)
            node = node.next
        return result

    def is_empty(self):
        return self._size == 0

    def __len__(self):
        return self._size

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.event
            node = node.next
