from models import Item
from repositories.db_connection import cursor

_SELECT = """
    SELECT i.*, u.name AS finder_name, u.email AS finder_email,
           (SELECT COUNT(*) FROM claims c
             WHERE c.item_id = i.item_id AND c.status = 'pending') AS pending_claims
    FROM items i
    JOIN users u ON u.uid = i.finder_uid
"""


def create(item):
    with cursor(commit=True) as cur:
        cur.execute(
            """
            INSERT INTO items (finder_uid, title, description, category, location_found,
                               location_detail, date_found, contact_info, image_key, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (item.finder_uid, item.title, item.description, item.category, item.location_found,
             item.location_detail, item.date_found, item.contact_info, item.image_key or None,
             item.status),
        )
        return cur.lastrowid


def list_all(limit=1000):
    """Newest first. The feed and the hash-table index are built from this."""
    with cursor() as cur:
        cur.execute(_SELECT + " ORDER BY i.created_at DESC, i.item_id DESC LIMIT %s", (limit,))
        return [Item.from_row(row) for row in cur.fetchall()]


def get_by_id(item_id):
    with cursor() as cur:
        cur.execute(_SELECT + " WHERE i.item_id = %s", (item_id,))
        row = cur.fetchone()
    return Item.from_row(row) if row else None


def list_by_finder(uid):
    with cursor() as cur:
        cur.execute(_SELECT + " WHERE i.finder_uid = %s ORDER BY i.created_at DESC", (uid,))
        return [Item.from_row(row) for row in cur.fetchall()]


def update_status(item_id, status):
    with cursor(commit=True) as cur:
        cur.execute("UPDATE items SET status = %s WHERE item_id = %s", (status, item_id))


def delete(item_id):
    with cursor(commit=True) as cur:
        cur.execute("DELETE FROM items WHERE item_id = %s", (item_id,))
