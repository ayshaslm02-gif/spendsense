from db.connection import get_cursor

def add_expense(student_id, category_id, amount, description=None, expense_date=None):
    with get_cursor() as cur:
        if expense_date:
            cur.execute("""
                INSERT INTO expenses (student_id, category_id, amount, description, expense_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, student_id, category_id, amount, description, expense_date, created_at;
            """, (student_id, category_id, amount, description, expense_date))
        else:
            cur.execute("""
                INSERT INTO expenses (student_id, category_id, amount, description)
                VALUES (%s, %s, %s, %s)
                RETURNING id, student_id, category_id, amount, description, expense_date, created_at;
            """, (student_id, category_id, amount, description))
        expense = dict(cur.fetchone())
    print(f"Expense added: Rs.{amount} | Category ID {category_id}")
    return expense

def list_expenses(student_id, month=None, category_id=None):
    filters = ["e.student_id = %s"]
    params  = [student_id]
    if month:
        filters.append("TO_CHAR(e.expense_date, 'YYYY-MM') = %s")
        params.append(month)
    if category_id:
        filters.append("e.category_id = %s")
        params.append(category_id)
    where = " AND ".join(filters)
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT e.id, e.amount, e.description, e.expense_date,
                   e.created_at, c.name AS category, c.icon AS category_icon
            FROM expenses e
            JOIN categories c ON c.id = e.category_id
            WHERE {where}
            ORDER BY e.expense_date DESC, e.created_at DESC;
        """, params)
        return [dict(r) for r in cur.fetchall()]

def delete_expense(expense_id, student_id):
    with get_cursor() as cur:
        cur.execute("""
            DELETE FROM expenses WHERE id = %s AND student_id = %s RETURNING id;
        """, (expense_id, student_id))
        deleted = cur.fetchone()
    if deleted:
        print(f"Expense {expense_id} deleted.")
        return True
    print(f"Expense {expense_id} not found or not owned by this student.")
    return False

def get_monthly_total(student_id, month):
    with get_cursor() as cur:
        cur.execute("""
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM expenses
            WHERE student_id = %s AND TO_CHAR(expense_date, 'YYYY-MM') = %s;
        """, (student_id, month))
        row = cur.fetchone()
    return float(row["total"])
