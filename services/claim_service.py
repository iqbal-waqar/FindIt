"""Claims ("This is mine!") and the hand-over flow.

Pending claims for an item are loaded into the custom Queue, oldest first,
so the finder always reviews the person who asked first.
"""
from config.constants import (CLAIM_ACCEPTED, CLAIM_REJECTED, EVENT_CLAIM_ACCEPTED,
                              EVENT_CLAIM_REJECTED, EVENT_CLAIM_REQUESTED, EVENT_REOPENED,
                              EVENT_RETURNED, STATUS_AVAILABLE, STATUS_CLAIMED,
                              STATUS_RETURNED)
from data_structures import Queue
from repositories import claim_repository, item_repository
from services import history_service, index_service
from utils.validators import ValidationError, require


def _set_item_status(item, status):
    item_repository.update_status(item.item_id, status)
    item.status = status
    fresh = item_repository.get_by_id(item.item_id)
    if fresh is not None:
        index_service.index.add(fresh)


def submit_claim(user, item, proof_message):
    proof = require(proof_message, "Proof", 1000)
    if len(proof) < 10:
        raise ValidationError("Please describe the item in a little more detail (10+ characters).")
    if item.finder_uid == user.uid:
        raise ValidationError("You posted this item, so you cannot claim it.")
    fresh = item_repository.get_by_id(item.item_id)
    if fresh is None:
        raise ValidationError("This item was removed by the finder.")
    if fresh.status != STATUS_AVAILABLE:
        raise ValidationError("This item is no longer open for claims.")
    if claim_repository.get_for_user(item.item_id, user.uid) is not None:
        raise ValidationError("You have already sent a claim for this item.")
    claim_repository.create(item.item_id, user.uid, proof)
    history_service.record(item.item_id, EVENT_CLAIM_REQUESTED, f"{user.name} says this item is theirs")
    updated = item_repository.get_by_id(item.item_id)
    index_service.index.add(updated)
    return updated


def get_claim_queue(item_id):
    """Pending claims as a FIFO Queue. peek() is the claim to review next."""
    queue = Queue()
    for claim in claim_repository.list_pending_for_item(item_id):
        queue.enqueue(claim)
    return queue


def my_claim(user, item_id):
    return claim_repository.get_for_user(item_id, user.uid)


def my_claims(user):
    return claim_repository.list_by_claimer(user.uid)


def accepted_claim(item_id):
    return claim_repository.get_accepted_for_item(item_id)


def _check_owner(user, item):
    if item.finder_uid != user.uid:
        raise ValidationError("Only the person who posted this item can do that.")


def accept_claim(user, item, claim):
    """Accept the claim at the front of the queue; everyone behind it is rejected."""
    _check_owner(user, item)
    claim_repository.set_status(claim.claim_id, CLAIM_ACCEPTED)
    claim_repository.reject_other_pending(item.item_id, claim.claim_id)
    _set_item_status(item, STATUS_CLAIMED)
    history_service.record(
        item.item_id, EVENT_CLAIM_ACCEPTED, f"Claim by {claim.claimer_name} accepted - hand-over pending"
    )


def reject_claim(user, item, claim):
    """Reject the front claim; the next one in the queue moves up."""
    _check_owner(user, item)
    claim_repository.set_status(claim.claim_id, CLAIM_REJECTED)
    history_service.record(item.item_id, EVENT_CLAIM_REJECTED, f"Claim by {claim.claimer_name} was not accepted")
    fresh = item_repository.get_by_id(item.item_id)
    if fresh is not None:
        index_service.index.add(fresh)


def mark_returned(user, item):
    _check_owner(user, item)
    _set_item_status(item, STATUS_RETURNED)
    history_service.record(item.item_id, EVENT_RETURNED, "Item handed back to its owner")


def reopen_item(user, item):
    """Hand-over did not happen: the item goes back to the feed."""
    _check_owner(user, item)
    claim_repository.reopen_accepted(item.item_id)
    _set_item_status(item, STATUS_AVAILABLE)
    history_service.record(item.item_id, EVENT_REOPENED, "Item is open for claims again")
