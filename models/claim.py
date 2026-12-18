from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Claim:
    """A "this is mine" request sent by a user for a found item."""
    claim_id: Optional[int]
    item_id: int
    claimer_uid: str
    proof_message: str
    status: str = "pending"
    created_at: Optional[datetime] = None
    claimer_name: str = ""
    claimer_email: str = ""
    claimer_phone: str = ""
    item_title: str = ""
    item_status: str = ""
    item_category: str = ""
    item_image_key: str = ""
    item_location: str = ""

    @classmethod
    def from_row(cls, row):
        return cls(
            claim_id=row["claim_id"],
            item_id=row["item_id"],
            claimer_uid=row["claimer_uid"],
            proof_message=row.get("proof_message") or "",
            status=row.get("status") or "pending",
            created_at=row.get("created_at"),
            claimer_name=row.get("claimer_name") or "",
            claimer_email=row.get("claimer_email") or "",
            claimer_phone=row.get("claimer_phone") or "",
            item_title=row.get("item_title") or "",
            item_status=row.get("item_status") or "",
            item_category=row.get("item_category") or "",
            item_image_key=row.get("item_image_key") or "",
            item_location=row.get("item_location") or "",
        )
