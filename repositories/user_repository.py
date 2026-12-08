from models import User
from repositories.db_connection import cursor


def upsert_on_login(uid, name, email, photo_url=""):
    """Create the user on first login, refresh name/photo on later logins."""
    with cursor(commit=True) as cur:
        cur.execute(
            """
            INSERT INTO users (uid, name, email, photo_url)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                name = VALUES(name), photo_url = VALUES(photo_url), last_login = NOW()
            """,
            (uid, name, email, photo_url),
        )
    return get_by_uid(uid)


def get_by_uid(uid):
    with cursor() as cur:
        cur.execute("SELECT * FROM users WHERE uid = %s", (uid,))
        row = cur.fetchone()
    return User.from_row(row) if row else None


def update_phone(uid, phone):
    with cursor(commit=True) as cur:
        cur.execute("UPDATE users SET phone = %s WHERE uid = %s", (phone, uid))


def stats(uid):
    with cursor() as cur:
        cur.execute(
            """
            SELECT
              (SELECT COUNT(*) FROM items  WHERE finder_uid = %s) AS posts,
              (SELECT COUNT(*) FROM items  WHERE finder_uid = %s AND status = 'returned') AS returned,
              (SELECT COUNT(*) FROM claims WHERE claimer_uid = %s) AS claims
            """,
            (uid, uid, uid),
        )
        return cur.fetchone()
