from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Item:
    """A found item reported by a user."""
    item_id: Optional[int]
    finder_uid: str
    title: str
    category: str
    location_found: str
    date_found: date
    contact_info: str
    description: str = ""
    location_detail: str = ""
    image_key: str = ""          # S3 object key (or local/... when S3 is off)
    status: str = "available"
    created_at: Optional[datetime] = None
    finder_name: str = ""
    finder_email: str = ""
    pending_claims: int = 0

    @classmethod
    def from_row(cls, row):
        return cls(
            item_id=row["item_id"],
            finder_uid=row["finder_uid"],
            title=row["title"],
            category=row["category"],
            location_found=row["location_found"],
            date_found=row["date_found"],
            contact_info=row.get("contact_info") or "",
            description=row.get("description") or "",
            location_detail=row.get("location_detail") or "",
            image_key=row.get("image_key") or "",
            status=row.get("status") or "available",
            created_at=row.get("created_at"),
            finder_name=row.get("finder_name") or "",
            finder_email=row.get("finder_email") or "",
            pending_claims=int(row.get("pending_claims") or 0),
        )

    @property
    def full_location(self):
        if self.location_detail:
            return f"{self.location_found} - {self.location_detail}"
        return self.location_found

    @property
    def search_text(self):
        return f"{self.title} {self.description} {self.location_detail}"
