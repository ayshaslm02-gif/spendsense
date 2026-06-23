"""
SpendSense - ShaktiDB Connection Manager
Handles connection pooling and database access using psycopg2.
"""

import os
import logging
from contextlib import contextmanager
from dotenv import load_dotenv
import psycopg2
from psycopg2 import pool, OperationalError, DatabaseError
from psycopg2.extras import RealDictCursor

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 5432)),
    "dbname":   os.getenv("DB_NAME", "spendsense"),
    "user":     os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

MIN_CONN = int(os.getenv("DB_MIN_CONNECTIONS", 1))
MAX_CONN = int(os.getenv("DB_MAX_CONNECTIONS", 10))


class ShaktiDBPool:
    _pool = None

    @classmethod
    def initialize(cls):
        if cls._pool is not None:
            logger.info("Connection pool already initialized.")
            return
        try:
            cls._pool = pool.ThreadedConnectionPool(MIN_CONN, MAX_CONN, **DB_CONFIG)
            logger.info(
                f"✅ ShaktiDB pool initialized (min={MIN_CONN}, max={MAX_CONN}) → "
                f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}"
            )
        except OperationalError as e:
            logger.error(f"❌ Failed to connect to ShaktiDB: {e}")
            raise

    @classmethod
    def close(cls):
        if cls._pool:
            cls._pool.closeall()
            cls._pool = None
            logger.info("ShaktiDB pool closed.")

    @classmethod
    def _get_pool(cls):
        if cls._pool is None:
            cls.initialize()
        return cls._pool


@contextmanager
def get_connection():
    conn = ShaktiDBPool._get_pool().getconn()
    try:
        yield conn
        conn.commit()
    except DatabaseError as e:
        conn.rollback()
        logger.error(f"Database error (rolled back): {e}")
        raise
    finally:
        ShaktiDBPool._get_pool().putconn(conn)


@contextmanager
def get_cursor(dict_cursor=True):
    cursor_factory = RealDictCursor if dict_cursor else None
    with get_connection() as conn:
        with conn.cursor(cursor_factory=cursor_factory) as cur:
            yield cur


def ping():
    try:
        with get_cursor() as cur:
            cur.execute("SELECT version();")
            row = cur.fetchone()
            logger.info(f"ShaktiDB version: {row['version']}")
            return True
    except Exception as e:
        logger.error(f"Ping failed: {e}")
        return False
