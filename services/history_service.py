"""Item history as a linked list."""
from config.constants import EVENT_LABELS
from data_structures import HistoryLinkedList
from repositories import history_repository


def record(item_id, event_type, message):
    history_repository.add_event(item_id, event_type, message)


def get_timeline(item_id):
    """Build the HistoryLinkedList for an item: oldest event at the head."""
    timeline = HistoryLinkedList()
    for event in history_repository.list_for_item(item_id):
        timeline.append(event)
    return timeline


def label_for(event_type):
    return EVENT_LABELS.get(event_type, event_type.replace("_", " ").title())
