"""Test setup: the services run against an in-memory fake database,
so the tests need neither MySQL nor AWS."""
import copy
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models import AlertMatch, Claim, HistoryEvent, Item, LostAlert, User  # noqa: E402


class FakeDatabase:
    def __init__(self):
        self.users, self.items, self.claims = {}, {}, {}
        self.history, self.alerts, self.matches = [], {}, []
        self._ids = {"item": 0, "claim": 0, "alert": 0, "match": 0}
        self._clock = datetime(2026, 12, 1, 9, 0, 0)

    def _next(self, kind):
        self._ids[kind] += 1
        return self._ids[kind]

    def _now(self):
        self._clock += timedelta(minutes=1)
        return self._clock

    # users
    def upsert_on_login(self, uid, name, email, photo_url=""):
        self.users[uid] = User(uid, name, email, photo_url)
        return self.users[uid]

    def get_user(self, uid):
        return self.users.get(uid)

    # items
    def _decorate(self, item):
        item = copy.copy(item)
        user = self.users[item.finder_uid]
        item.finder_name, item.finder_email = user.name, user.email
        item.pending_claims = sum(
            1 for c in self.claims.values() if c.item_id == item.item_id and c.status == "pending"
        )
        return item

    def create_item(self, item):
        item = copy.copy(item)
        item.item_id = self._next("item")
        item.created_at = self._now()
        self.items[item.item_id] = item
        return item.item_id

    def list_all(self, limit=1000):
        return [self._decorate(i) for i in sorted(self.items.values(), key=lambda i: -i.item_id)]

    def get_item(self, item_id):
        return self._decorate(self.items[item_id]) if item_id in self.items else None

    def list_by_finder(self, uid):
        return [i for i in self.list_all() if i.finder_uid == uid]

    def update_status(self, item_id, status):
        self.items[item_id].status = status

    def delete_item(self, item_id):
        self.items.pop(item_id, None)

    # claims
    def _claim_view(self, claim):
        claim = copy.copy(claim)
        claim.claimer_name = self.users[claim.claimer_uid].name
        return claim

    def create_claim(self, item_id, claimer_uid, proof):
        claim = Claim(self._next("claim"), item_id, claimer_uid, proof, created_at=self._now())
        self.claims[claim.claim_id] = claim
        return claim.claim_id

    def claim_for_user(self, item_id, uid):
        for claim in self.claims.values():
            if claim.item_id == item_id and claim.claimer_uid == uid:
                return self._claim_view(claim)
        return None

    def pending_claims(self, item_id):
        rows = [c for c in self.claims.values() if c.item_id == item_id and c.status == "pending"]
        return [self._claim_view(c) for c in sorted(rows, key=lambda c: c.claim_id)]

    def accepted_claim(self, item_id):
        for claim in self.claims.values():
            if claim.item_id == item_id and claim.status == "accepted":
                return self._claim_view(claim)
        return None

    def claims_by_user(self, uid):
        return [self._claim_view(c) for c in self.claims.values() if c.claimer_uid == uid]

    def set_claim_status(self, claim_id, status):
        self.claims[claim_id].status = status

    def reject_other_pending(self, item_id, except_claim_id):
        for claim in self.claims.values():
            if claim.item_id == item_id and claim.status == "pending" and claim.claim_id != except_claim_id:
                claim.status = "rejected"

    def reopen_accepted(self, item_id):
        for claim in self.claims.values():
            if claim.item_id == item_id and claim.status == "accepted":
                claim.status = "rejected"

    # history
    def add_event(self, item_id, event_type, message):
        self.history.append(HistoryEvent(event_type, message, self._now(), len(self.history) + 1, item_id))

    def events_for(self, item_id):
        return [e for e in self.history if e.item_id == item_id]

    # alerts
    def create_alert(self, alert):
        alert = copy.copy(alert)
        alert.alert_id = self._next("alert")
        alert.created_at = self._now()
        self.alerts[alert.alert_id] = alert
        return alert.alert_id

    def get_alert(self, alert_id):
        return self.alerts.get(alert_id)

    def active_alerts(self):
        return [a for a in self.alerts.values() if a.status == "active"]

    def alerts_by_user(self, uid):
        return [a for a in self.alerts.values() if a.user_uid == uid]

    def close_alert(self, alert_id):
        self.alerts[alert_id].status = "closed"

    def add_match(self, alert_id, item_id, score):
        if any(m.alert_id == alert_id and m.item_id == item_id for m in self.matches):
            return False
        self.matches.append(AlertMatch(self._next("match"), alert_id, item_id, score))
        return True

    def matches_for_user(self, uid):
        mine = {a.alert_id for a in self.alerts_by_user(uid)}
        return [m for m in self.matches if m.alert_id in mine]

    def count_unseen(self, uid):
        return sum(1 for m in self.matches_for_user(uid) if not m.seen)

    def mark_seen(self, uid):
        for match in self.matches_for_user(uid):
            match.seen = True


@pytest.fixture
def db(monkeypatch):
    """Replace every repository function with the in-memory fake."""
    from repositories import (claim_repository, history_repository, item_repository,
                              lost_alert_repository, user_repository)
    from services import index_service, match_service

    fake = FakeDatabase()
    patches = {
        user_repository: {"upsert_on_login": fake.upsert_on_login, "get_by_uid": fake.get_user},
        item_repository: {
            "create": fake.create_item, "list_all": fake.list_all, "get_by_id": fake.get_item,
            "list_by_finder": fake.list_by_finder, "update_status": fake.update_status,
            "delete": fake.delete_item,
        },
        claim_repository: {
            "create": fake.create_claim, "get_for_user": fake.claim_for_user,
            "list_pending_for_item": fake.pending_claims,
            "get_accepted_for_item": fake.accepted_claim, "list_by_claimer": fake.claims_by_user,
            "set_status": fake.set_claim_status, "reject_other_pending": fake.reject_other_pending,
            "reopen_accepted": fake.reopen_accepted,
        },
        history_repository: {"add_event": fake.add_event, "list_for_item": fake.events_for},
        lost_alert_repository: {
            "create": fake.create_alert, "get_by_id": fake.get_alert,
            "list_active": fake.active_alerts, "list_by_user": fake.alerts_by_user,
            "close": fake.close_alert, "add_match": fake.add_match,
            "list_matches_for_user": fake.matches_for_user, "count_unseen": fake.count_unseen,
            "mark_seen": fake.mark_seen,
        },
    }
    for module, functions in patches.items():
        for name, function in functions.items():
            monkeypatch.setattr(module, name, function)

    index_service.index.rebuild([])
    match_service._queue.clear()
    return fake


@pytest.fixture
def users(db):
    return {
        "ali": db.upsert_on_login("u-ali", "Ali Raza", "ali@example.com"),
        "sara": db.upsert_on_login("u-sara", "Sara Noor", "sara@example.com"),
        "omar": db.upsert_on_login("u-omar", "Omar Sheikh", "omar@example.com"),
    }


@pytest.fixture
def post(db):
    from services import post_service

    def _post(user, title, category="Electronics", location="Shopping Mall", description="", detail=""):
        return post_service.create_found_item(
            user, title, category, location, detail, "2026-12-01", description, "0300-1234567"
        )
    return _post
