"""
SpendSense - Database Initializer
Run this script once to create the 'spendsense' database in ShaktiDB.
"""

import os
import psycopg2
from psycopg2 import OperationalError
from dotenv import load_dotenv

load_dotenv()


def create_database():
    """
    Connect to ShaktiDB's default 'postgres' database and
    create the 'spendsense' database if it doesn't exist.
    """
    db_name   = os.getenv("DB_NAME", "spendsense")
    db_user   = os.getenv("DB_USER")
    db_pass   = os.getenv("DB_PASSWORD")
    db_host   = os.getenv("DB_HOST", "localhost")
    db_port   = int(os.getenv("DB_PORT", 5432))

    conn = psycopg2.connect(
        host=db_host,
        port=db_port,
        dbname="postgres",
        user=db_user,
        password=db_pass,
    )
    conn.autocommit = True

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s;", (db_name,)
            )
            exists = cur.fetchone()

            if exists:
                print(f"✅ Database '{db_name}' already exists — nothing to do.")
            else:
                cur.execute(f'CREATE DATABASE "{db_name}";')
                print(f"🎉 Database '{db_name}' created successfully in ShaktiDB.")
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        create_database()
    except OperationalError as e:
        print(f"❌ Could not connect to ShaktiDB: {e}")
        print("\nMake sure:")
        print("  1. shaktidb.service is running  →  sudo systemctl status shaktidb")
        print("  2. Your .env file has correct DB_USER and DB_PASSWORD")
        raise
