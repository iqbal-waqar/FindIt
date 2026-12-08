from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class HistoryEvent:
    """One step in an item's life. Stored as a node of HistoryLinkedList."""
    event_type: str
    message: str
    created_at: Optional[datetime] = None
    history_id: Optional[int] = None
    item_id: Optional[int] = None

    @classmethod
    def from_row(cls, row):
        return cls(
            event_type=row["event_type"],
            message=row.get("message") or "",
            created_at=row.get("created_at"),
            history_id=row.get("history_id"),
            item_id=row.get("item_id"),
        )
