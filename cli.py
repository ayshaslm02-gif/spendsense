from models.students   import register_student, login_student
from models.categories import list_categories, get_category_by_name
from models.expenses   import add_expense, list_expenses, delete_expense, get_monthly_total
from models.budgets    import set_budget, get_budget_status, list_budgets
from models.analytics  import category_breakdown, top_categories, weekly_trend, monthly_summary
from db.connection     import ShaktiDBPool
from datetime          import date

def clear():
    print("\n" * 2)

def header(title):
    print("\n" + "=" * 50)
    print(f"  {title}")
    print("=" * 50)

def prompt(msg, required=True):
    while True:
        val = input(f"  {msg}: ").strip()
        if val or not required:
            return val
        print("  This field is required.")

def current_month():
    return date.today().strftime("%Y-%m")

def pause():
    input("\n  Press Enter to continue...")

def screen_register():
    header("Register New Account")
    name    = prompt("Full name")
    email   = prompt("Email")
    pw      = prompt("Password")
    college = prompt("College (optional)", required=False)
    try:
        student = register_student(name, email, pw, college or None)
        print(f"\n  Welcome, {student['full_name']}! Account created.")
        return student
    except ValueError as e:
        print(f"\n  Error: {e}")
        return None

def screen_login():
    header("Login")
    email = prompt("Email")
    pw    = prompt("Password")
    try:
        student = login_student(email, pw)
        print(f"\n  Welcome back, {student['full_name']}!")
        return student
    except ValueError as e:
        print(f"\n  Error: {e}")
        return None

def screen_add_expense(student_id):
    header("Add Expense")
    cats = list_categories()
    print("\n  Categories:")
    for c in cats:
        print(f"    [{c['id']}] {c['icon']} {c['name']}")
    cat_input = prompt("\n  Enter category number")
    try:
        cat_id = int(cat_input)
        if cat_id not in [c["id"] for c in cats]:
            raise ValueError
    except ValueError:
        print("  Invalid category.")
        return
    amount_input = prompt("Amount (Rs.)")
    try:
        amount = float(amount_input)
        if amount <= 0:
            raise ValueError
    except ValueError:
        print("  Invalid amount.")
        return
    desc       = prompt("Description (optional)", required=False)
    date_input = prompt(f"Date (YYYY-MM-DD) [blank for today]", required=False)
    add_expense(student_id, cat_id, amount, desc or None, date_input or None)
    print(f"\n  Expense of Rs.{amount:.2f} added!")
    pause()

def screen_list_expenses(student_id):
    header("My Expenses")
    month    = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
    expenses = list_expenses(student_id, month=month)
    if not expenses:
        print(f"\n  No expenses found for {month}.")
        pause()
        return
    print(f"\n  Expenses for {month}:\n")
    print(f"  {'#':<4} {'Date':<12} {'Category':<16} {'Amount':>10}  Description")
    print("  " + "-" * 62)
    total = 0
    for i, e in enumerate(expenses, 1):
        desc = (e["description"] or "")[:20]
        print(f"  {i:<4} {str(e['expense_date']):<12} {e['category_icon']+' '+e['category']:<16} Rs.{float(e['amount']):>8.2f}  {desc}")
        total += float(e["amount"])
    print("  " + "-" * 62)
    print(f"  {'Total:':<34} Rs.{total:>8.2f}")
    pause()

def screen_delete_expense(student_id):
    header("Delete Expense")
    month    = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
    expenses = list_expenses(student_id, month=month)
    if not expenses:
        print(f"\n  No expenses found for {month}.")
        pause()
        return
    print(f"\n  Expenses for {month}:\n")
    for i, e in enumerate(expenses, 1):
        print(f"  [{i}] {e['expense_date']} | {e['category_icon']} {e['category']} | Rs.{float(e['amount']):.2f} | {e['description'] or ''}")
    choice = prompt("\n  Enter number to delete (or 0 to cancel)")
    try:
        idx = int(choice)
        if idx == 0:
            return
        expense = expenses[idx - 1]
    except (ValueError, IndexError):
        print("  Invalid choice.")
        return
    confirm = prompt(f"  Delete Rs.{float(expense['amount']):.2f} on {expense['expense_date']}? (yes/no)")
    if confirm.lower() == "yes":
        delete_expense(str(expense["id"]), student_id)
        print("  Expense deleted.")
    else:
        print("  Cancelled.")
    pause()

def screen_set_budget(student_id):
    header("Set Monthly Budget")
    month  = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
    amount = prompt("Budget amount (Rs.)")
    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except ValueError:
        print("  Invalid amount.")
        return
    set_budget(student_id, month, amount)
    print(f"\n  Budget of Rs.{amount:.2f} set for {month}.")
    pause()

def screen_budget_status(student_id):
    header("Budget Status")
    month = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
    s     = get_budget_status(student_id, month)
    print(f"\n  Month     : {s['month']}")
    if s["budget"] is None:
        print(f"  No budget set for {month}.")
        print(f"  Spent so far: Rs.{s['spent']:.2f}")
    else:
        bar_filled = int(min(s["used_pct"], 100) / 5)
        bar = "X" * bar_filled + "-" * (20 - bar_filled)
        print(f"  Budget    : Rs.{s['budget']:.2f}")
        print(f"  Spent     : Rs.{s['spent']:.2f}")
        print(f"  Remaining : Rs.{s['remaining']:.2f}")
        print(f"  Progress  : [{bar}] {s['used_pct']}%")
        print(f"  Status    : {s['status']}")
    pause()

def screen_analytics(student_id):
    while True:
        header("Analytics & Reports")
        print("  [1] Category breakdown")
        print("  [2] Top spending categories")
        print("  [3] Weekly spending trend")
        print("  [4] Monthly summary (all months)")
        print("  [0] Back")
        choice = prompt("\n  Choose")
        if choice == "1":
            month = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
            rows  = category_breakdown(student_id, month)
            header(f"Category Breakdown - {month}")
            if not rows:
                print("  No data found.")
            else:
                print(f"\n  {'Category':<18} {'Total':>10}  {'Transactions':>12}")
                print("  " + "-" * 45)
                for r in rows:
                    print(f"  {r['icon']+' '+r['category']:<18} Rs.{float(r['total']):>8.2f}  {r['transactions']:>12}")
            pause()
        elif choice == "2":
            month = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
            rows  = top_categories(student_id, month, limit=5)
            header(f"Top Categories - {month}")
            if not rows:
                print("  No data found.")
            else:
                for i, r in enumerate(rows, 1):
                    print(f"  {i}. {r['icon']} {r['category']:<15} Rs.{float(r['total']):.2f}")
            pause()
        elif choice == "3":
            month = prompt(f"Month (YYYY-MM) [blank for {current_month()}]", required=False) or current_month()
            rows  = weekly_trend(student_id, month)
            header(f"Weekly Trend - {month}")
            if not rows:
                print("  No data found.")
            else:
                for r in rows:
                    bar = "#" * int(float(r["total"]) / 50)
                    print(f"  {r['week_start']}  Rs.{float(r['total']):>8.2f}  {bar}")
            pause()
        elif choice == "4":
            rows = monthly_summary(student_id)
            header("Monthly Summary - All Time")
            if not rows:
                print("  No data found.")
            else:
                print(f"\n  {'Month':<12} {'Total Spent':>12}  {'Transactions':>12}")
                print("  " + "-" * 40)
                for r in rows:
                    print(f"  {str(r['month']):<12} Rs.{float(r['total_spent']):>10.2f}  {r['total_transactions']:>12}")
            pause()
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")

def main_menu(student):
    student_id = str(student["id"])
    while True:
        header(f"SpendSense  |  {student['full_name']}")
        print("  [1] Add Expense")
        print("  [2] View Expenses")
        print("  [3] Delete Expense")
        print("  [4] Set Monthly Budget")
        print("  [5] Budget Status")
        print("  [6] Analytics & Reports")
        print("  [0] Logout")
        choice = prompt("\n  Choose")
        if   choice == "1": screen_add_expense(student_id)
        elif choice == "2": screen_list_expenses(student_id)
        elif choice == "3": screen_delete_expense(student_id)
        elif choice == "4": screen_set_budget(student_id)
        elif choice == "5": screen_budget_status(student_id)
        elif choice == "6": screen_analytics(student_id)
        elif choice == "0":
            print(f"\n  Goodbye, {student['full_name']}!\n")
            break
        else:
            print("  Invalid choice.")

def main():
    header("Welcome to SpendSense")
    print("  Student Expense Analytics & Budget Management\n")
    print("  [1] Login")
    print("  [2] Register")
    print("  [0] Exit")
    choice  = prompt("\n  Choose")
    student = None
    if choice == "1":
        student = screen_login()
    elif choice == "2":
        student = screen_register()
    elif choice == "0":
        print("\n  Goodbye!\n")
        ShaktiDBPool.close()
        return
    else:
        print("  Invalid choice.")
        return
    if student:
        main_menu(student)
    ShaktiDBPool.close()

if __name__ == "__main__":
    main()
