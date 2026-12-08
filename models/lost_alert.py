from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class LostAlert:
    """An "I lost ..." post. New found items are matched against it."""
    alert_id: Optional[int]
    user_uid: str
    title: str
    category: str
    location_lost: str = ""
    description: str = ""
    status: str = "active"
    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row):
        return cls(
            alert_id=row["alert_id"],
            user_uid=row["user_uid"],
            title=row["title"],
            category=row["category"],
            location_lost=row.get("location_lost") or "",
            description=row.get("description") or "",
            status=row.get("status") or "active",
            created_at=row.get("created_at"),
        )

    @property
    def search_text(self):
        return f"{self.title} {self.description}"


@dataclass
class AlertMatch:
    """A found item suggested for a lost alert."""
    match_id: int
    alert_id: int
    item_id: int
    score: int
    seen: bool = False
    created_at: Optional[datetime] = None
    item_title: str = ""
    item_category: str = ""
    item_location: str = ""
    item_status: str = ""
    item_image_key: str = ""

    @classmethod
    def from_row(cls, row):
        return cls(
            match_id=row["match_id"],
            alert_id=row["alert_id"],
            item_id=row["item_id"],
            score=int(row.get("score") or 0),
            seen=bool(row.get("seen")),
            created_at=row.get("created_at"),
            item_title=row.get("item_title") or "",
            item_category=row.get("item_category") or "",
            item_location=row.get("item_location") or "",
            item_status=row.get("item_status") or "",
            item_image_key=row.get("item_image_key") or "",
        )
