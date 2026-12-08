"""Creates the database and tables on the MySQL server from .env.

    python database/setup_db.py            # create database + tables
    python database/setup_db.py --seed     # also insert demo items
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mysql.connector  # noqa: E402

from config.settings import settings  # noqa: E402

HERE = Path(__file__).resolve().parent


def _statements(sql_text):
    lines = [line for line in sql_text.splitlines() if not line.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main():
    seed = "--seed" in sys.argv
    print(f"Connecting to MySQL at {settings.db_host}:{settings.db_port} as {settings.db_user} ...")
    connection = mysql.connector.connect(
        host=settings.db_host, port=settings.db_port,
        user=settings.db_user, password=settings.db_password,
    )
    cursor = connection.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{settings.db_name}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cursor.execute(f"USE `{settings.db_name}`")

    for statement in _statements((HERE / "schema.sql").read_text(encoding="utf-8")):
        cursor.execute(statement)
    print("Tables are ready.")

    if seed:
        cursor.execute("SELECT COUNT(*) FROM items WHERE finder_uid LIKE 'demo-%'")
        if cursor.fetchone()[0] > 0:
            print("Demo data already present, skipping seed.")
        else:
            for statement in _statements((HERE / "seed.sql").read_text(encoding="utf-8")):
                cursor.execute(statement)
            print("Demo items inserted.")

    connection.commit()
    cursor.close()
    connection.close()
    print("Done.")


if __name__ == "__main__":
    main()
