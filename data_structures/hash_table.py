"""Hash table with separate chaining, written from scratch.

Used in FindIt for fast searching:
    "kw:wallet"        -> [item ids whose text contains "wallet"]
    "cat:electronics"  -> [item ids in that category]
    "loc:railway-station" -> [item ids found at a railway station]
and as an id -> Item cache.

Average time:  put / get / remove = O(1)
Worst case (all keys in one bucket) = O(n)
"""


class _Entry:
    """One key/value pair. Entries in the same bucket form a chain."""

    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, next_entry=None):
        self.key = key
        self.value = value
        self.next = next_entry


class HashTable:
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity=64):
        self._capacity = max(8, capacity)
        self._buckets = [None] * self._capacity
        self._size = 0

    # ---------- hashing ----------
    def _hash(self, key):
        """Polynomial rolling hash for strings; integers hash to themselves."""
        if isinstance(key, int):
            return key % self._capacity
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h % self._capacity

    # ---------- core operations ----------
    def put(self, key, value):
        """Insert a new key or overwrite the value of an existing key."""
        index = self._hash(key)
        entry = self._buckets[index]
        while entry is not None:
            if entry.key == key:
                entry.value = value
                return
            entry = entry.next
        # Not found: add to the front of the chain
        self._buckets[index] = _Entry(key, value, self._buckets[index])
        self._size += 1
        if self.load_factor() > self.MAX_LOAD_FACTOR:
            self._resize(self._capacity * 2)

    def get(self, key, default=None):
        entry = self._buckets[self._hash(key)]
        while entry is not None:
            if entry.key == key:
                return entry.value
            entry = entry.next
        return default

    def contains(self, key):
        entry = self._buckets[self._hash(key)]
        while entry is not None:
            if entry.key == key:
                return True
            entry = entry.next
        return False

    def remove(self, key):
        """Delete a key. Returns True if it was present."""
        index = self._hash(key)
        entry = self._buckets[index]
        previous = None
        while entry is not None:
            if entry.key == key:
                if previous is None:
                    self._buckets[index] = entry.next
                else:
                    previous.next = entry.next
                self._size -= 1
                return True
            previous = entry
            entry = entry.next
        return False

    def clear(self):
        self._buckets = [None] * self._capacity
        self._size = 0

    # ---------- resizing ----------
    def _resize(self, new_capacity):
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [None] * new_capacity
        self._size = 0
        for head in old_buckets:
            entry = head
            while entry is not None:
                self.put(entry.key, entry.value)
                entry = entry.next

    # ---------- iteration ----------
    def items(self):
        for head in self._buckets:
            entry = head
            while entry is not None:
                yield entry.key, entry.value
                entry = entry.next

    def keys(self):
        for key, _ in self.items():
            yield key

    def values(self):
        for _, value in self.items():
            yield value

    # ---------- statistics (shown on the Profile screen) ----------
    def load_factor(self):
        return self._size / self._capacity

    def capacity(self):
        return self._capacity

    def longest_chain(self):
        longest = 0
        for head in self._buckets:
            length = 0
            entry = head
            while entry is not None:
                length += 1
                entry = entry.next
            longest = max(longest, length)
        return longest

    def stats(self):
        used = sum(1 for head in self._buckets if head is not None)
        return {
            "keys": self._size,
            "buckets": self._capacity,
            "used_buckets": used,
            "load_factor": round(self.load_factor(), 3),
            "longest_chain": self.longest_chain(),
        }

    # ---------- python conveniences ----------
    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self.contains(key)

    def __getitem__(self, key):
        sentinel = object()
        value = self.get(key, sentinel)
        if value is sentinel:
            raise KeyError(key)
        return value

    def __setitem__(self, key, value):
        self.put(key, value)
