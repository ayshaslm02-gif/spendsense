from db.connection import get_cursor
from models.expenses import get_monthly_total

def set_budget(student_id, month, amount):
    month_date = f"{month}-01"
    with get_cursor() as cur:
        cur.execute("""
            INSERT INTO budgets (student_id, month, amount)
            VALUES (%s, %s, %s)
            ON CONFLICT (student_id, month)
            DO UPDATE SET amount = EXCLUDED.amount, updated_at = NOW()
            RETURNING id, student_id, month, amount, updated_at;
        """, (student_id, month_date, amount))
        budget = dict(cur.fetchone())
    print(f"Budget set: Rs.{amount} for {month}")
    return budget

def get_budget(student_id, month):
    month_date = f"{month}-01"
    with get_cursor() as cur:
        cur.execute("""
            SELECT id, student_id, month, amount, created_at, updated_at
            FROM budgets WHERE student_id = %s AND month = %s;
        """, (student_id, month_date))
        row = cur.fetchone()
    return dict(row) if row else None

def get_budget_status(student_id, month):
    budget = get_budget(student_id, month)
    spent  = get_monthly_total(student_id, month)
    if not budget:
        return {"month": month, "budget": None, "spent": spent,
                "remaining": None, "used_pct": None,
                "status": "No budget set for this month."}
    budget_amt = float(budget["amount"])
    remaining  = budget_amt - spent
    used_pct   = round((spent / budget_amt) * 100, 2) if budget_amt > 0 else 0
    if used_pct >= 100:
        status = "Budget exceeded!"
    elif used_pct >= 80:
        status = "Warning: Over 80% of budget used."
    else:
        status = "Within budget."
    return {"month": month, "budget": budget_amt, "spent": spent,
            "remaining": remaining, "used_pct": used_pct, "status": status}

def list_budgets(student_id):
    with get_cursor() as cur:
        cur.execute("""
            SELECT id, month, amount, created_at, updated_at
            FROM budgets WHERE student_id = %s ORDER BY month DESC;
        """, (student_id,))
        return [dict(r) for r in cur.fetchall()]
