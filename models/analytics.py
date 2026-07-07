from db.connection import get_cursor

def monthly_summary(student_id, month=None):
    with get_cursor() as cur:
        if month:
            cur.execute("""
                SELECT * FROM vw_monthly_summary
                WHERE student_id = %s AND TO_CHAR(month, 'YYYY-MM') = %s;
            """, (student_id, month))
        else:
            cur.execute("""
                SELECT * FROM vw_monthly_summary
                WHERE student_id = %s ORDER BY month DESC;
            """, (student_id,))
        return [dict(r) for r in cur.fetchall()]

def category_breakdown(student_id, month=None):
    with get_cursor() as cur:
        if month:
            cur.execute("""
                SELECT * FROM vw_category_breakdown
                WHERE student_id = %s AND TO_CHAR(month, 'YYYY-MM') = %s
                ORDER BY total DESC;
            """, (student_id, month))
        else:
            cur.execute("""
                SELECT * FROM vw_category_breakdown
                WHERE student_id = %s ORDER BY month DESC, total DESC;
            """, (student_id,))
        return [dict(r) for r in cur.fetchall()]

def top_categories(student_id, month, limit=3):
    with get_cursor() as cur:
        cur.execute("""
            SELECT category, icon, total, transactions
            FROM vw_category_breakdown
            WHERE student_id = %s AND TO_CHAR(month, 'YYYY-MM') = %s
            ORDER BY total DESC LIMIT %s;
        """, (student_id, month, limit))
        return [dict(r) for r in cur.fetchall()]

def weekly_trend(student_id, month):
    with get_cursor() as cur:
        cur.execute("""
            SELECT
                DATE_TRUNC('week', expense_date)::DATE AS week_start,
                SUM(amount)  AS total,
                COUNT(id)    AS transactions
            FROM expenses
            WHERE student_id = %s AND TO_CHAR(expense_date, 'YYYY-MM') = %s
            GROUP BY DATE_TRUNC('week', expense_date)
            ORDER BY week_start;
        """, (student_id, month))
        return [dict(r) for r in cur.fetchall()]
