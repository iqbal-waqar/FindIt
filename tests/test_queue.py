import pytest

from data_structures import Queue


def test_fifo_order():
    queue = Queue()
    for name in ("first", "second", "third"):
        queue.enqueue(name)
    assert len(queue) == 3
    assert queue.peek() == "first"
    assert queue.dequeue() == "first"
    assert queue.dequeue() == "second"
    assert queue.to_list() == ["third"]
    assert queue.dequeue() == "third"
    assert queue.is_empty()


def test_empty_queue_errors():
    queue = Queue()
    with pytest.raises(IndexError):
        queue.dequeue()
    with pytest.raises(IndexError):
        queue.peek()


def test_reuse_after_emptying():
    queue = Queue()
    queue.enqueue(1)
    queue.dequeue()
    queue.enqueue(2)
    queue.enqueue(3)
    assert list(queue) == [2, 3]
    queue.clear()
    assert len(queue) == 0
