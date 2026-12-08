import pytest

from data_structures import HashTable


def test_put_get_update():
    table = HashTable()
    table.put("kw:wallet", [1, 2])
    table.put("kw:key", [3])
    assert table.get("kw:wallet") == [1, 2]
    table.put("kw:wallet", [9])
    assert table.get("kw:wallet") == [9]
    assert len(table) == 2
    assert table.get("missing") is None
    assert table.get("missing", "x") == "x"


def test_remove_and_contains():
    table = HashTable()
    table["a"] = 1
    assert "a" in table
    assert table.remove("a") is True
    assert table.remove("a") is False
    assert "a" not in table
    assert len(table) == 0
    with pytest.raises(KeyError):
        table["a"]


def test_collisions_are_chained():
    table = HashTable(capacity=8)
    # Integer keys 0, 8, 16 all land in bucket 0 of an 8-bucket table
    for key in (0, 8, 16):
        table.put(key, f"value-{key}")
    assert table.longest_chain() == 3
    assert [table.get(k) for k in (0, 8, 16)] == ["value-0", "value-8", "value-16"]
    assert table.remove(8)
    assert table.get(8) is None
    assert table.get(0) == "value-0" and table.get(16) == "value-16"


def test_resize_keeps_everything():
    table = HashTable(capacity=8)
    for i in range(500):
        table.put(f"key-{i}", i)
    assert len(table) == 500
    assert table.capacity() > 8
    assert table.load_factor() <= HashTable.MAX_LOAD_FACTOR
    assert all(table.get(f"key-{i}") == i for i in range(500))
    assert sorted(table.values()) == list(range(500))


def test_matches_python_dict_on_random_operations():
    import random
    rng = random.Random(7)
    table, reference = HashTable(8), {}
    for _ in range(5000):
        key = rng.randint(0, 300)
        action = rng.random()
        if action < 0.6:
            table.put(key, key * 2)
            reference[key] = key * 2
        elif action < 0.85:
            assert table.remove(key) == (reference.pop(key, None) is not None)
        else:
            assert table.get(key) == reference.get(key)
    assert len(table) == len(reference)
    assert dict(table.items()) == reference
