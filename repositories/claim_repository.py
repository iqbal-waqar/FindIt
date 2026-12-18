from models import Claim
from repositories.db_connection import cursor

_SELECT = """
    SELECT c.*, u.name AS claimer_name, u.email AS claimer_email, u.phone AS claimer_phone,
           i.title AS item_title, i.status AS item_status,
           i.category AS item_category, i.image_key AS item_image_key,
           i.location_found AS item_location
    FROM claims c
    JOIN users u ON u.uid = c.claimer_uid
    JOIN items i ON i.item_id = c.item_id
"""


def create(item_id, claimer_uid, proof_message):
    with cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO claims (item_id, claimer_uid, proof_message) VALUES (%s, %s, %s)",
            (item_id, claimer_uid, proof_message),
        )
        return cur.lastrowid


def get_for_user(item_id, claimer_uid):
    with cursor() as cur:
        cur.execute(_SELECT + " WHERE c.item_id = %s AND c.claimer_uid = %s", (item_id, claimer_uid))
        row = cur.fetchone()
    return Claim.from_row(row) if row else None


def list_pending_for_item(item_id):
    """Oldest first - this order is what the claim Queue is built from."""
    with cursor() as cur:
        cur.execute(
            _SELECT + " WHERE c.item_id = %s AND c.status = 'pending' "
                      "ORDER BY c.created_at ASC, c.claim_id ASC",
            (item_id,),
        )
        return [Claim.from_row(row) for row in cur.fetchall()]


def get_accepted_for_item(item_id):
    with cursor() as cur:
        cur.execute(_SELECT + " WHERE c.item_id = %s AND c.status = 'accepted' LIMIT 1", (item_id,))
        row = cur.fetchone()
    return Claim.from_row(row) if row else None


def list_by_claimer(uid):
    with cursor() as cur:
        cur.execute(_SELECT + " WHERE c.claimer_uid = %s ORDER BY c.created_at DESC", (uid,))
        return [Claim.from_row(row) for row in cur.fetchall()]


def set_status(claim_id, status):
    with cursor(commit=True) as cur:
        cur.execute(
            "UPDATE claims SET status = %s, resolved_at = NOW() WHERE claim_id = %s",
            (status, claim_id),
        )


def reject_other_pending(item_id, except_claim_id):
    with cursor(commit=True) as cur:
        cur.execute(
            "UPDATE claims SET status = 'rejected', resolved_at = NOW() "
            "WHERE item_id = %s AND status = 'pending' AND claim_id <> %s",
            (item_id, except_claim_id),
        )


def reopen_accepted(item_id):
    """Used when a hand-over fails: the accepted claim becomes rejected."""
    with cursor(commit=True) as cur:
        cur.execute(
            "UPDATE claims SET status = 'rejected', resolved_at = NOW() "
            "WHERE item_id = %s AND status = 'accepted'",
            (item_id,),
        )
