import os
from db.connection import get_cursor, ShaktiDBPool

SCHEMA_FILE = os.path.join(os.path.dirname(__file__), "schema.sql")

def apply_schema():
    print("=" * 50)
    print("  SpendSense - Applying Schema to ShaktiDB")
    print("=" * 50)

    with open(SCHEMA_FILE, "r") as f:
        sql = f.read()

    with get_cursor(dict_cursor=False) as cur:
        cur.execute(sql)

    print("\nSchema applied successfully!\n")

    with get_cursor() as cur:
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cur.fetchall()
        print("Tables in spendsense database:")
        for t in tables:
            print(f"   -> {t['table_name']}")

    with get_cursor() as cur:
        cur.execute("SELECT name, icon FROM categories ORDER BY id;")
        cats = cur.fetchall()
        print("\nDefault categories seeded:")
        for c in cats:
            print(f"   {c['icon']}  {c['name']}")

    ShaktiDBPool.close()
    print("\nSpendSense database is ready!\n")

if __name__ == "__main__":
    apply_schema()
