import os
from contextlib import contextmanager

from dotenv import load_dotenv
from psycopg2.pool import ThreadedConnectionPool


load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]


_pool = ThreadedConnectionPool(
    minconn=1,
    maxconn=10,
    dsn=DATABASE_URL,
    sslmode="require",
    keepalives=1,
    keepalives_idle=30,
    keepalives_interval=10,
    keepalives_count=5,
)


def _is_connection_alive(conn) -> bool:
    if conn.closed:
        return False

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")

        return True

    except Exception:
        return False


@contextmanager
def get_connection():

    # Get connection from pool
    conn = _pool.getconn()

    try:

        # If connection is dead, return it to the pool
        # and ask the pool for a fresh connection.
        if not _is_connection_alive(conn):

            _pool.putconn(
                conn,
                close=True,
            )

            conn = _pool.getconn()

        yield conn

        conn.commit()

    except Exception:

        conn.rollback()

        raise

    finally:

        # IMPORTANT:
        # conn always comes from the pool now.
        _pool.putconn(conn)