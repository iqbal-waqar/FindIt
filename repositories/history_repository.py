from models import HistoryEvent
from repositories.db_connection import cursor


def add_event(item_id, event_type, message):
    with cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO item_history (item_id, event_type, message) VALUES (%s, %s, %s)",
            (item_id, event_type, message[:300]),
        )


def list_for_item(item_id):
    """Oldest first - the order the linked list is built in."""
    with cursor() as cur:
        cur.execute(
            "SELECT * FROM item_history WHERE item_id = %s ORDER BY history_id ASC",
            (item_id,),
        )
        return [HistoryEvent.from_row(row) for row in cur.fetchall()]
