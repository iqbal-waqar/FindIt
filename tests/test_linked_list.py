from data_structures import HistoryLinkedList


def test_append_keeps_order():
    history = HistoryLinkedList()
    assert history.is_empty() and history.first() is None and history.last() is None
    for event in ("posted", "claim_requested", "claim_accepted", "returned"):
        history.append(event)
    assert len(history) == 4
    assert history.first() == "posted"
    assert history.last() == "returned"
    assert history.to_list() == ["posted", "claim_requested", "claim_accepted", "returned"]
    assert history.to_reversed_list() == ["returned", "claim_accepted", "claim_requested", "posted"]


def test_prepend_and_find():
    history = HistoryLinkedList()
    history.append("b")
    history.prepend("a")
    history.append("c")
    assert list(history) == ["a", "b", "c"]
    assert history.find(lambda e: e == "b") == "b"
    assert history.find(lambda e: e == "z") is None


def test_nodes_are_linked():
    history = HistoryLinkedList()
    first = history.append(1)
    second = history.append(2)
    assert first.next is second
    assert second.next is None
    assert history.head is first and history.tail is second
