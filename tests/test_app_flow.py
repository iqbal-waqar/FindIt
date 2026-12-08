"""End-to-end service tests: post -> search -> claim queue -> history -> alerts."""
import pytest

from services import (alert_service, claim_service, feed_service, history_service,
                      index_service, match_service, post_service)
from utils.validators import ValidationError


def test_search_uses_keywords_category_and_location(users, post):
    wallet = post(users["ali"], "Black leather wallet", "Wallet & Money", "Restaurant / Cafe",
                  "has an ID card inside")
    charger = post(users["ali"], "Laptop charger", "Electronics", "Shopping Mall", "black Dell charger")
    keys = post(users["sara"], "Keys with red keychain", "Keys", "Market / Bazaar")

    results, info = feed_service.search("wallet")
    assert [i.item_id for i in results] == [wallet.item_id]
    assert info["lookups"] == 1

    # "black" is in two items; "black charger" ranks the charger first (2 hits)
    results, _ = feed_service.search("black charger")
    assert [i.item_id for i in results] == [charger.item_id, wallet.item_id]

    results, _ = feed_service.search("", category="Keys")
    assert [i.item_id for i in results] == [keys.item_id]

    results, _ = feed_service.search("black", location="Shopping Mall")
    assert [i.item_id for i in results] == [charger.item_id]

    # plural / case insensitive
    results, _ = feed_service.search("KEY")
    assert [i.item_id for i in results] == [keys.item_id]

    # no filters = everything, newest first
    results, _ = feed_service.search()
    assert [i.item_id for i in results] == [keys.item_id, charger.item_id, wallet.item_id]

    assert feed_service.search("umbrella")[0] == []


def test_validation_errors(users):
    with pytest.raises(ValidationError):
        post_service.create_found_item(users["ali"], "", "Keys", "Shopping Mall", "", "2026-12-01", "", "0300")
    with pytest.raises(ValidationError):
        post_service.create_found_item(users["ali"], "Keys", "Nope", "Shopping Mall", "", "2026-12-01", "", "0300")
    with pytest.raises(ValidationError):
        post_service.create_found_item(users["ali"], "Keys", "Keys", "Shopping Mall", "", "01/12/2026", "", "0300")
    with pytest.raises(ValidationError):
        post_service.create_found_item(users["ali"], "Keys", "Keys", "Shopping Mall", "", "2026-12-01", "", "")


def test_claim_queue_is_first_come_first_served(users, post, db):
    item = post(users["ali"], "Casio calculator", description="fx-991 grey")

    with pytest.raises(ValidationError):                      # finder cannot claim own item
        claim_service.submit_claim(users["ali"], item, "this is mine, grey casio")
    with pytest.raises(ValidationError):                      # proof too short
        claim_service.submit_claim(users["sara"], item, "mine")

    claim_service.submit_claim(users["sara"], item, "Grey Casio with my initials SN on the back")
    claim_service.submit_claim(users["omar"], item, "I lost my calculator at the mall yesterday")
    with pytest.raises(ValidationError):                      # only one claim per user
        claim_service.submit_claim(users["sara"], item, "Sending the same claim again here")

    queue = claim_service.get_claim_queue(item.item_id)
    assert len(queue) == 2
    assert queue.peek().claimer_uid == "u-sara"               # Sara asked first
    assert index_service.index.get_item(item.item_id).pending_claims == 2

    # Finder rejects Sara -> Omar moves to the front
    with pytest.raises(ValidationError):
        claim_service.reject_claim(users["omar"], item, queue.peek())   # not the finder
    claim_service.reject_claim(users["ali"], item, queue.dequeue())
    queue = claim_service.get_claim_queue(item.item_id)
    assert len(queue) == 1 and queue.peek().claimer_uid == "u-omar"

    claim_service.accept_claim(users["ali"], item, queue.dequeue())
    assert db.items[item.item_id].status == "claimed"
    assert claim_service.get_claim_queue(item.item_id).is_empty()
    assert claim_service.accepted_claim(item.item_id).claimer_uid == "u-omar"
    assert feed_service.search("casio", only_available=True)[0] == []
    assert len(feed_service.search("casio", only_available=False)[0]) == 1

    with pytest.raises(ValidationError):                      # closed for new claims
        claim_service.submit_claim(users["sara"], item, "Please, it really is my calculator")

    claim_service.mark_returned(users["ali"], item)
    assert db.items[item.item_id].status == "returned"

    timeline = history_service.get_timeline(item.item_id)
    assert [e.event_type for e in timeline] == [
        "posted", "claim_requested", "claim_requested", "claim_rejected", "claim_accepted", "returned",
    ]
    assert timeline.first().event_type == "posted"
    assert timeline.last().event_type == "returned"


def test_accept_rejects_everyone_behind_and_reopen(users, post, db):
    item = post(users["ali"], "Blue water bottle", "Bottles & Lunch", "Park / Playground")
    claim_service.submit_claim(users["sara"], item, "Blue steel bottle with a sticker on it")
    claim_service.submit_claim(users["omar"], item, "My blue bottle, left it at the ground")
    queue = claim_service.get_claim_queue(item.item_id)
    claim_service.accept_claim(users["ali"], item, queue.dequeue())
    assert {c.claimer_uid: c.status for c in db.claims.values()} == {
        "u-sara": "accepted", "u-omar": "rejected"}

    claim_service.reopen_item(users["ali"], item)
    assert db.items[item.item_id].status == "available"
    assert claim_service.accepted_claim(item.item_id) is None
    assert history_service.get_timeline(item.item_id).last().event_type == "reopened"


def test_lost_alert_matches_existing_and_future_items(users, post, db):
    # An item that is already in the feed when the alert is created
    old = post(users["ali"], "Black leather wallet", "Wallet & Money", "Restaurant / Cafe", "ID card inside")
    post(users["ali"], "Grey hoodie", "Clothing", "Cinema / Stadium / Event")

    alert, new_matches = alert_service.create_alert(
        users["sara"], "Lost my black wallet", "Wallet & Money", "Restaurant / Cafe", "leather, has my card")
    assert new_matches == 1
    assert match_service.queue_size() == 0                    # queue fully processed
    assert alert_service.unseen_count(users["sara"]) == 1

    # A new found item posted later is matched through the queue as well
    new = post(users["omar"], "Brown wallet", "Wallet & Money", "Shopping Mall", "leather wallet with cash")
    listing = alert_service.my_alerts_with_matches(users["sara"])
    assert len(listing) == 1
    matched_ids = {m.item_id for m in listing[0][1]}
    assert matched_ids == {old.item_id, new.item_id}
    scores = {m.item_id: m.score for m in listing[0][1]}
    assert scores[old.item_id] > scores[new.item_id]          # same place scores higher
    assert alert_service.unseen_count(users["sara"]) == 0     # viewing marks them seen

    # Your own found items never match your own alert
    post(users["sara"], "Black wallet", "Wallet & Money", "Restaurant / Cafe")
    assert len(db.matches) == 2

    # Closed alerts stop matching
    alert_service.close_alert(users["sara"], db.alerts[alert.alert_id])
    post(users["ali"], "Another black leather wallet", "Wallet & Money", "Restaurant / Cafe")
    assert len(db.matches) == 2


def test_delete_removes_item_from_index(users, post):
    item = post(users["ali"], "USB flash drive", description="32GB sandisk")
    with pytest.raises(ValidationError):
        post_service.delete_item(users["sara"], item)
    post_service.delete_item(users["ali"], item)
    assert feed_service.search("sandisk")[0] == []
    assert index_service.index.get_item(item.item_id) is None
    assert index_service.index.ids_for("kw:sandisk") == []
