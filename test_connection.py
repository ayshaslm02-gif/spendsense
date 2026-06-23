"""
SpendSense - Connection Test
Run this to verify your ShaktiDB setup is working correctly.
"""

from db.connection import ShaktiDBPool, ping, get_cursor


def test_connection():
    print("=" * 50)
    print("  SpendSense — ShaktiDB Connection Test")
    print("=" * 50)

    print("\n[1] Initializing connection pool...")
    ShaktiDBPool.initialize()

    print("\n[2] Pinging ShaktiDB...")
    if ping():
        print("    ✅ Ping successful!")
    else:
        print("    ❌ Ping failed. Check your .env credentials.")
        return

    print("\n[3] Running test query...")
    with get_cursor() as cur:
        cur.execute("SELECT current_database(), current_user, now();")
        row = cur.fetchone()
        print(f"    Database : {row['current_database']}")
        print(f"    User     : {row['current_user']}")
        print(f"    Time     : {row['now']}")

    ShaktiDBPool.close()
    print("\n✅ All checks passed! ShaktiDB is ready for SpendSense.\n")


if __name__ == "__main__":
    test_connection()
