from dataclasses import dataclass


@dataclass
class User:
    uid: str                 # Firebase user id
    name: str
    email: str
    photo_url: str = ""
    phone: str = ""

    @classmethod
    def from_row(cls, row):
        return cls(
            uid=row["uid"],
            name=row.get("name") or "",
            email=row.get("email") or "",
            photo_url=row.get("photo_url") or "",
            phone=row.get("phone") or "",
        )

    @property
    def first_name(self):
        return (self.name or self.email).split(" ")[0].split("@")[0]

    @property
    def initials(self):
        parts = [p for p in (self.name or self.email).replace("@", " ").split(" ") if p]
        return "".join(p[0] for p in parts[:2]).upper() or "?"
