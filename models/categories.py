from db.connection import get_cursor

def list_categories():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, icon FROM categories ORDER BY id;")
        return [dict(r) for r in cur.fetchall()]

def get_category_by_name(name):
    with get_cursor() as cur:
        cur.execute(
            "SELECT id, name, icon FROM categories WHERE LOWER(name) = LOWER(%s);",
            (name,)
        )
        row = cur.fetchone()
    return dict(row) if row else None
