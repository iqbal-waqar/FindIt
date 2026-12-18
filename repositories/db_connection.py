"""MySQL connection pool (works the same for local MySQL and AWS RDS)."""
import threading
from contextlib import contextmanager

from config.settings import settings

POOL_SIZE = 5
_pool = None
_pool_lock = threading.Lock()
_slots = threading.BoundedSemaphore(POOL_SIZE)


def connection_kwargs(with_database=True):
    """Keyword arguments for mysql.connector, shared with database/setup_db.py."""
    kwargs = dict(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset="utf8mb4",
        connection_timeout=10,
    )
    if with_database:
        kwargs["database"] = settings.db_name
    if settings.db_ssl:
        kwargs["ssl_disabled"] = False
        kwargs["ssl_verify_cert"] = True
        if settings.db_ssl_ca:
            kwargs["ssl_ca"] = settings.db_ssl_ca
    return kwargs


def _get_pool():
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                from mysql.connector import pooling
                _pool = pooling.MySQLConnectionPool(
                    pool_name="findit_pool",
                    pool_size=POOL_SIZE,
                    autocommit=False,
                    **connection_kwargs(),
                )
    return _pool


@contextmanager
def cursor(commit=False):
    """Yield a dictionary cursor; commit on success, roll back on error."""
    with _slots:
        connection = _get_pool().get_connection()
        cur = None
        try:
            cur = connection.cursor(dictionary=True)
            yield cur
            if commit:
                connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()
            connection.close()


def test_connection():
    """Raises an exception if the database or its tables are not reachable."""
    with cursor() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM users")
        cur.fetchone()
    return True
