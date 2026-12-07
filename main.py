
import json
from datetime import date, datetime
from pathlib import Path

EXPENSE_FILE = "expenses.json"
BUDGET_FILE = "budget.json"


# -------------------------------
# LOAD AND SAVE DATA
# -------------------------------

def load_expenses():
    try:
        with open(EXPENSE_FILE, "r") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print("Invalid expense data. Starting with an empty list.")
            return []

        # Upgrade older expense records
        for index, expense in enumerate(data, start=1):
            expense.setdefault("id", index)
            expense.setdefault("date", date.today().isoformat())

        return data

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        print("Warning: expenses.json contains invalid JSON.")
        return []


def save_expenses():
    with open(EXPENSE_FILE, "w") as file:
        json.dump(expenses, file, indent=4)


def load_budget():
    try:
        with open(BUDGET_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_budget():
    with open(BUDGET_FILE, "w") as file:
        json.dump(budget, file, indent=4)


# -------------------------------
# HELPER FUNCTIONS
# -------------------------------

def get_amount(message):
    while True:
        try:
            amount = float(input(message))

            if amount <= 0:
                print("Amount must be greater than zero.")
                continue

            return amount

        except ValueError:
            print("Please enter a valid amount.")


def find_expense(expense_id):
    for expense in expenses:
        if expense["id"] == expense_id:
            return expense
    return None


def next_expense_id():
    return max(
        (expense["id"] for expense in expenses),
        default=0
    ) + 1


# -------------------------------
# 1. ADD EXPENSE
# -------------------------------

def add_expense():
    category = input("Enter category: ").strip()

    if not category:
        print("Category cannot be empty.")
        return

    amount = get_amount("Enter amount: ₹")

    expense_date = input(
        "Enter date (YYYY-MM-DD), or press Enter for today: "
    ).strip()

    if expense_date == "":
        expense_date = date.today().isoformat()
    else:
        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format.")
            return

    expense = {
        "id": next_expense_id(),
        "category": category.title(),
        "amount": amount,
        "date": expense_date
    }

    expenses.append(expense)
    save_expenses()

    print("Expense added successfully!")


# -------------------------------
# 2. VIEW ALL EXPENSES
# -------------------------------

def view_expenses():
    if not expenses:
        print("No expenses found.")
        return

    print("\n----- YOUR EXPENSES -----")

    for expense in expenses:
        print(
            f"ID: {expense['id']} | "
            f"Date: {expense['date']} | "
            f"Category: {expense['category']} | "
            f"Amount: ₹{expense['amount']:.2f}"
        )


# -------------------------------
# 3. UPDATE EXPENSE
# -------------------------------

def update_expense():
    view_expenses()

    if not expenses:
        return

    try:
        expense_id = int(input("Enter expense ID to update: "))
    except ValueError:
        print("Please enter a valid ID.")
        return

    expense = find_expense(expense_id)

    if expense is None:
        print("Expense not found.")
        return

    print("1. Update Category")
    print("2. Update Amount")
    print("3. Update Date")

    choice = input("Choose what to update: ")

    if choice == "1":
        category = input("Enter new category: ").strip()

        if not category:
            print("Category cannot be empty.")
            return

        expense["category"] = category.title()

    elif choice == "2":
        expense["amount"] = get_amount("Enter new amount: ₹")

    elif choice == "3":
        new_date = input("Enter new date (YYYY-MM-DD): ")

        try:
            datetime.strptime(new_date, "%Y-%m-%d")
            expense["date"] = new_date
        except ValueError:
            print("Invalid date format.")
            return

    else:
        print("Invalid choice.")
        return

    save_expenses()
    print("Expense updated successfully!")


# -------------------------------
# 4. DELETE EXPENSE
# -------------------------------

def delete_expense():
    view_expenses()

    if not expenses:
        return

    try:
        expense_id = int(input("Enter expense ID to delete: "))
    except ValueError:
        print("Please enter a valid ID.")
        return

    expense = find_expense(expense_id)

    if expense is None:
        print("Expense not found.")
        return

    confirm = input(
        f"Delete {expense['category']} expense? (yes/no): "
    ).strip().lower()

    if confirm == "yes":
        expenses.remove(expense)
        save_expenses()
        print("Expense deleted successfully!")
    else:
        print("Deletion cancelled.")


# -------------------------------
# 5. SEARCH BY CATEGORY
# -------------------------------

def search_category():
    category = input("Enter category to search: ").strip().lower()

    results = [
        expense for expense in expenses
        if expense["category"].lower() == category
    ]

    if not results:
        print("No expenses found in this category.")
        return

    print("\n----- SEARCH RESULTS -----")

    for expense in results:
        print(
            f"ID: {expense['id']} | "
            f"{expense['date']} | "
            f"{expense['category']} | "
            f"₹{expense['amount']:.2f}"
        )


# -------------------------------
# 6. SHOW TOTAL SPENDING
# -------------------------------

def show_total():
    total = sum(expense["amount"] for expense in expenses)

    print(f"Total spending: ₹{total:.2f}")


# -------------------------------
# 7. MONTHLY REPORT
# -------------------------------

def monthly_report():
    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Please enter month in YYYY-MM format.")
        return

    monthly_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month)
    ]

    if not monthly_expenses:
        print("No expenses found for this month.")
        return

    total = sum(
        expense["amount"] for expense in monthly_expenses
    )

    print(f"\n----- REPORT FOR {month} -----")

    for expense in monthly_expenses:
        print(
            expense["category"],
            "₹",
            f"{expense['amount']:.2f}"
        )

    print(f"Monthly total: ₹{total:.2f}")


# -------------------------------
# 8. SET MONTHLY BUDGET
# -------------------------------

def set_budget():
    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Please enter month in YYYY-MM format.")
        return

    amount = get_amount("Enter monthly budget: ₹")

    budget[month] = amount
    save_budget()

    print("Monthly budget saved successfully!")


# -------------------------------
# 9. VIEW BUDGET STATUS
# -------------------------------

def budget_status():
    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Please enter month in YYYY-MM format.")
        return

    if month not in budget:
        print("No budget set for this month.")
        return

    total = sum(
        expense["amount"]
        for expense in expenses
        if expense["date"].startswith(month)
    )

    limit = budget[month]
    remaining = limit - total

    print(f"\nBudget: ₹{limit:.2f}")
    print(f"Spent: ₹{total:.2f}")

    if remaining >= 0:
        print(f"Remaining: ₹{remaining:.2f}")
    else:
        print(f"Exceeded budget by: ₹{-remaining:.2f}")


# -------------------------------
# MAIN MENU
# -------------------------------

expenses = load_expenses()
budget = load_budget()

while True:

    print("\n================================")
    print("     PERSONAL EXPENSE TRACKER")
    print("================================")

    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Update Expense")
    print("4. Delete Expense")
    print("5. Search by Category")
    print("6. Show Total Spending")
    print("7. Monthly Expense Report")
    print("8. Set Monthly Budget")
    print("9. View Budget Status")
    print("10. Exit")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        add_expense()

    elif choice == "2":
        view_expenses()

    elif choice == "3":
        update_expense()

    elif choice == "4":
        delete_expense()

    elif choice == "5":
        search_category()

    elif choice == "6":
        show_total()

    elif choice == "7":
        monthly_report()

    elif choice == "8":
        set_budget()

    elif choice == "9":
        budget_status()

    elif choice == "10":
        print("Thank you for using Expense Tracker!")
        break

    else:
        print("Invalid choice. Try again.")