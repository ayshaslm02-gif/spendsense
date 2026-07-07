from models.students   import register_student, login_student
from models.categories import list_categories, get_category_by_name
from models.expenses   import add_expense, list_expenses, get_monthly_total
from models.budgets    import set_budget, get_budget_status
from models.analytics  import category_breakdown, top_categories, weekly_trend
from db.connection     import ShaktiDBPool

def run():
    print("\n" + "=" * 55)
    print("  SpendSense - Full CRUD Test")
    print("=" * 55)

    print("\n[1] Registering student...")
    try:
        student = register_student("Aysha Saleem", "aysha@spendsense.com", "test1234", "Model Engineering College")
        student_id = student["id"]
    except ValueError as e:
        print(f"    Already exists, logging in: {e}")
        student = login_student("aysha@spendsense.com", "test1234")
        student_id = student["id"]
    print(f"    Student ID: {student_id}")

    print("\n[2] Available categories:")
    for c in list_categories():
        print(f"    [{c['id']}] {c['icon']} {c['name']}")

    print("\n[3] Adding sample expenses...")
    food_id      = get_category_by_name("Food")["id"]
    transport_id = get_category_by_name("Transport")["id"]
    books_id     = get_category_by_name("Books")["id"]
    add_expense(student_id, food_id,      250.00, "Lunch at canteen", "2026-06-10")
    add_expense(student_id, food_id,      180.00, "Dinner",           "2026-06-12")
    add_expense(student_id, transport_id, 120.00, "Bus pass",         "2026-06-05")
    add_expense(student_id, books_id,     450.00, "Python textbook",  "2026-06-08")
    add_expense(student_id, food_id,      300.00, "Grocery shopping", "2026-06-20")

    print("\n[4] Monthly total for June 2026:")
    total = get_monthly_total(student_id, "2026-06")
    print(f"    Total spent: Rs.{total}")

    print("\n[5] Setting budget and checking status...")
    set_budget(student_id, "2026-06", 2000.00)
    status = get_budget_status(student_id, "2026-06")
    print(f"    Budget   : Rs.{status['budget']}")
    print(f"    Spent    : Rs.{status['spent']}")
    print(f"    Remaining: Rs.{status['remaining']}")
    print(f"    Used     : {status['used_pct']}%")
    print(f"    Status   : {status['status']}")

    print("\n[6] Category breakdown for June 2026:")
    for row in category_breakdown(student_id, "2026-06"):
        print(f"    {row['icon']} {row['category']:15} Rs.{row['total']}  ({row['transactions']} transactions)")

    print("\n[7] Top 3 spending categories:")
    for i, row in enumerate(top_categories(student_id, "2026-06", 3), 1):
        print(f"    {i}. {row['icon']} {row['category']} - Rs.{row['total']}")

    print("\n[8] Weekly trend (June 2026):")
    for w in weekly_trend(student_id, "2026-06"):
        print(f"    Week of {w['week_start']}: Rs.{w['total']} ({w['transactions']} transactions)")

    ShaktiDBPool.close()
    print("\n" + "=" * 55)
    print("  All CRUD tests passed!")
    print("=" * 55 + "\n")

if __name__ == "__main__":
    run()
