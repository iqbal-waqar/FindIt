"""In-memory search index built on the custom HashTable.

Two hash tables:
    _items : item_id -> Item                      (cache of every item)
    _index : "kw:wallet" / "cat:keys" / "loc:railway-station" -> [item_id, ...]

Searching "black wallet" in category Keys means three O(1) lookups instead of
scanning every row in MySQL.
"""
import threading
import time
from datetime import datetime

from config.constants import STATUS_AVAILABLE
from data_structures import HashTable
from repositories import item_repository
from utils.text_utils import slug, tokenize


def keyword_key(word):
    return "kw:" + word


def category_key(category):
    return "cat:" + slug(category)


def location_key(location):
    return "loc:" + slug(location)


class SearchIndex:
    def __init__(self):
        self._items = HashTable(256)
        self._index = HashTable(1024)
        self._lock = threading.RLock()
        self.loaded = False

    # ---------- building ----------
    def _keys_for(self, item):
        keys = [keyword_key(word) for word in tokenize(item.search_text)]
        keys.append(category_key(item.category))
        keys.append(location_key(item.location_found))
        return keys

    def rebuild(self, items):
        with self._lock:
            self._items.clear()
            self._index.clear()
            for item in items:
                self.add(item)
            self.loaded = True

    def add(self, item):
        with self._lock:
            if self._items.contains(item.item_id):
                self.remove(item.item_id)
            self._items.put(item.item_id, item)
            for key in self._keys_for(item):
                bucket = self._index.get(key)
                if bucket is None:
                    self._index.put(key, [item.item_id])
                elif item.item_id not in bucket:
                    bucket.append(item.item_id)

    def remove(self, item_id):
        with self._lock:
            item = self._items.get(item_id)
            if item is None:
                return
            for key in self._keys_for(item):
                bucket = self._index.get(key)
                if bucket and item_id in bucket:
                    bucket.remove(item_id)
                    if not bucket:
                        self._index.remove(key)
            self._items.remove(item_id)

    # ---------- reading ----------
    def get_item(self, item_id):
        with self._lock:
            return self._items.get(item_id)

    def ids_for(self, key):
        with self._lock:
            return list(self._index.get(key) or [])

    def search(self, query="", category="", location="", only_available=False):
        """Returns (items, info). info has the lookup count and time for the demo."""
        started = time.perf_counter()
        lookups = 0
        with self._lock:
            words = tokenize(query)
            scores = None                      # item_id -> number of matching words
            if words:
                scores = {}
                for word in words:
                    lookups += 1
                    for item_id in self._index.get(keyword_key(word)) or []:
                        scores[item_id] = scores.get(item_id, 0) + 1
                candidates = set(scores)
            else:
                candidates = set(self._items.keys())

            if category:
                lookups += 1
                candidates &= set(self._index.get(category_key(category)) or [])
            if location:
                lookups += 1
                candidates &= set(self._index.get(location_key(location)) or [])

            results = []
            for item_id in candidates:
                item = self._items.get(item_id)
                if item is None:
                    continue
                if only_available and item.status != STATUS_AVAILABLE:
                    continue
                results.append(item)

        def sort_key(item):
            hits = scores.get(item.item_id, 0) if scores else 0
            return (-hits, -(item.created_at or datetime.min).timestamp(), -item.item_id)

        results.sort(key=sort_key)
        info = {
            "lookups": lookups,
            "milliseconds": round((time.perf_counter() - started) * 1000, 3),
            "total_items": len(self._items),
        }
        return results, info

    def candidates(self, category="", location="", words=()):
        """Items sharing the category, the location or any keyword (for matching)."""
        with self._lock:
            ids = set()
            if category:
                ids |= set(self._index.get(category_key(category)) or [])
            if location:
                ids |= set(self._index.get(location_key(location)) or [])
            for word in words:
                ids |= set(self._index.get(keyword_key(word)) or [])
            return [self._items.get(i) for i in ids if self._items.get(i) is not None]

    def stats(self):
        with self._lock:
            return {"items": self._items.stats(), "index": self._index.stats()}


index = SearchIndex()


def refresh_from_db():
    """Reload all items from MySQL and rebuild the hash tables."""
    items = item_repository.list_all()
    index.rebuild(items)
    return items


def ensure_loaded():
    if not index.loaded:
        refresh_from_db()
