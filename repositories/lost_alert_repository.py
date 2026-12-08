from models import AlertMatch, LostAlert
from repositories.db_connection import cursor


def create(alert):
    with cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO lost_alerts (user_uid, title, description, category, location_lost) "
            "VALUES (%s, %s, %s, %s, %s)",
            (alert.user_uid, alert.title, alert.description, alert.category,
             alert.location_lost or None),
        )
        return cur.lastrowid


def get_by_id(alert_id):
    with cursor() as cur:
        cur.execute("SELECT * FROM lost_alerts WHERE alert_id = %s", (alert_id,))
        row = cur.fetchone()
    return LostAlert.from_row(row) if row else None


def list_active():
    with cursor() as cur:
        cur.execute("SELECT * FROM lost_alerts WHERE status = 'active' ORDER BY created_at DESC")
        return [LostAlert.from_row(row) for row in cur.fetchall()]


def list_by_user(uid):
    with cursor() as cur:
        cur.execute(
            "SELECT * FROM lost_alerts WHERE user_uid = %s ORDER BY status ASC, created_at DESC",
            (uid,),
        )
        return [LostAlert.from_row(row) for row in cur.fetchall()]


def close(alert_id):
    with cursor(commit=True) as cur:
        cur.execute("UPDATE lost_alerts SET status = 'closed' WHERE alert_id = %s", (alert_id,))


def add_match(alert_id, item_id, score):
    """Returns True when a new match row was created (duplicates are ignored)."""
    with cursor(commit=True) as cur:
        cur.execute(
            "INSERT IGNORE INTO matches (alert_id, item_id, score) VALUES (%s, %s, %s)",
            (alert_id, item_id, score),
        )
        return cur.rowcount > 0


def list_matches_for_user(uid):
    with cursor() as cur:
        cur.execute(
            """
            SELECT m.*, i.title AS item_title, i.category AS item_category,
                   i.location_found AS item_location, i.status AS item_status,
                   i.image_key AS item_image_key
            FROM matches m
            JOIN lost_alerts a ON a.alert_id = m.alert_id
            JOIN items i ON i.item_id = m.item_id
            WHERE a.user_uid = %s
            ORDER BY m.score DESC, m.created_at DESC
            """,
            (uid,),
        )
        return [AlertMatch.from_row(row) for row in cur.fetchall()]


def count_unseen(uid):
    with cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) AS n FROM matches m JOIN lost_alerts a ON a.alert_id = m.alert_id "
            "WHERE a.user_uid = %s AND a.status = 'active' AND m.seen = 0",
            (uid,),
        )
        return int(cur.fetchone()["n"])


def mark_seen(uid):
    with cursor(commit=True) as cur:
        cur.execute(
            "UPDATE matches m JOIN lost_alerts a ON a.alert_id = m.alert_id "
            "SET m.seen = 1 WHERE a.user_uid = %s",
            (uid,),
        )
