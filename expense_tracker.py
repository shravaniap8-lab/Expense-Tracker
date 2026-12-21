"""
Expense Tracker
---------------
A console-based Expense Tracker built with Python and SQLite.

Features:
1. Add Expense
2. Add Income
3. View All Expenses
4. View Expenses by Category
5. Monthly Expense Summary
6. Set Monthly Budget
7. View Monthly Balance
8. Delete Expense
9. Exit
"""

import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"


# ============================================================
# DATABASE SETUP
# ============================================================

def create_table():
    """Create all required database tables."""

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Expenses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT
        )
    """)

    # Income table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            source TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    # Monthly budgets table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT UNIQUE NOT NULL,
            amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_valid_date():
    """Get a valid date from the user."""

    date_input = input(
        "Enter date (YYYY-MM-DD) or press Enter for today: "
    ).strip()

    if date_input == "":
        return datetime.now().strftime("%Y-%m-%d")

    try:
        datetime.strptime(date_input, "%Y-%m-%d")
        return date_input

    except ValueError:
        print("Invalid date format. Using today's date instead.")
        return datetime.now().strftime("%Y-%m-%d")


def get_valid_month():
    """Get a valid month in YYYY-MM format."""

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
        return month

    except ValueError:
        print("Invalid month format. Please use YYYY-MM.\n")
        return None


# ============================================================
# EXPENSE FUNCTIONS
# ============================================================

def add_expense():
    """Add a new expense."""

    print("\n========== ADD EXPENSE ==========")

    try:
        amount = float(input("Enter amount spent: "))

        if amount <= 0:
            print("Amount must be greater than zero.\n")
            return

    except ValueError:
        print("Invalid amount. Please enter a number.\n")
        return

    category = input(
        "Enter category (Food, Travel, Shopping, etc.): "
    ).strip().title()

    if not category:
        print("Category cannot be empty.\n")
        return

    date_input = get_valid_date()

    description = input(
        "Enter a short description (optional): "
    ).strip()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (amount, category, date, description)
        VALUES (?, ?, ?, ?)
    """, (amount, category, date_input, description))

    conn.commit()
    conn.close()

    print("Expense added successfully! ✓\n")


def view_all_expenses():
    """Display all expenses."""

    print("\n========== ALL EXPENSES ==========")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, date, description
        FROM expenses
        ORDER BY date DESC, id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No expenses recorded yet.\n")
        return

    print(
        f"{'ID':<5}"
        f"{'Amount':<12}"
        f"{'Category':<18}"
        f"{'Date':<13}"
        f"{'Description':<30}"
    )

    print("-" * 78)

    for row in rows:
        exp_id, amount, category, date, description = row

        print(
            f"{exp_id:<5}"
            f"₹{amount:<11.2f}"
            f"{category:<18}"
            f"{date:<13}"
            f"{(description or '-'):<30}"
        )

    print()


def view_by_category():
    """Display expenses belonging to a category."""

    print("\n========== CATEGORY SEARCH ==========")

    category = input(
        "Enter category to filter by: "
    ).strip().title()

    if not category:
        print("Category cannot be empty.\n")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, date, description
        FROM expenses
        WHERE LOWER(category) = LOWER(?)
        ORDER BY date DESC
    """, (category,))

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"No expenses found for category '{category}'.\n")
        return

    total = sum(row[1] for row in rows)

    print(f"\nExpenses for category: {category}")

    print(
        f"{'ID':<5}"
        f"{'Amount':<12}"
        f"{'Date':<13}"
        f"{'Description':<30}"
    )

    print("-" * 60)

    for row in rows:
        exp_id, amount, date, description = row

        print(
            f"{exp_id:<5}"
            f"₹{amount:<11.2f}"
            f"{date:<13}"
            f"{(description or '-'):<30}"
        )

    print("-" * 60)
    print(f"Total spent on {category}: ₹{total:.2f}\n")


def monthly_summary():
    """Display total expenses grouped by month."""

    print("\n========== MONTHLY SUMMARY ==========")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT substr(date, 1, 7), SUM(amount)
        FROM expenses
        GROUP BY substr(date, 1, 7)
        ORDER BY substr(date, 1, 7)
    """)

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No expenses recorded yet.\n")
        return

    print(f"{'Month':<15}{'Total Expenses':<20}")
    print("-" * 35)

    for month, total in rows:
        print(f"{month:<15}₹{total:.2f}")

    print()


# ============================================================
# INCOME FUNCTIONS
# ============================================================

def add_income():
    """Add a new income record."""

    print("\n========== ADD INCOME ==========")

    try:
        amount = float(input("Enter income amount: "))

        if amount <= 0:
            print("Amount must be greater than zero.\n")
            return

    except ValueError:
        print("Invalid amount. Please enter a number.\n")
        return

    source = input(
        "Enter income source (Salary, Freelance, Scholarship, etc.): "
    ).strip().title()

    if not source:
        print("Income source cannot be empty.\n")
        return

    date_input = get_valid_date()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO income
        (amount, source, date)
        VALUES (?, ?, ?)
    """, (amount, source, date_input))

    conn.commit()
    conn.close()

    print("Income added successfully! ✓\n")


# ============================================================
# BUDGET FUNCTIONS
# ============================================================

def set_monthly_budget():
    """Set or update a monthly budget."""

    print("\n========== SET MONTHLY BUDGET ==========")

    month = get_valid_month()

    if month is None:
        return

    try:
        amount = float(input("Enter monthly budget amount: "))

        if amount <= 0:
            print("Budget must be greater than zero.\n")
            return

    except ValueError:
        print("Invalid amount. Please enter a number.\n")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO budgets (month, amount)
        VALUES (?, ?)
        ON CONFLICT(month)
        DO UPDATE SET amount = excluded.amount
    """, (month, amount))

    conn.commit()
    conn.close()

    print(
        f"Monthly budget for {month} "
        f"set to ₹{amount:.2f} ✓\n"
    )


# ============================================================
# BALANCE FUNCTION
# ============================================================

def show_balance():
    """Display income, expenses, balance and budget status."""

    print("\n========== FINANCIAL SUMMARY ==========")

    month = get_valid_month()

    if month is None:
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Calculate total income
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM income
        WHERE date LIKE ?
    """, (month + "%",))

    total_income = cursor.fetchone()[0]

    # Calculate total expenses
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE date LIKE ?
    """, (month + "%",))

    total_expenses = cursor.fetchone()[0]

    # Get monthly budget
    cursor.execute("""
        SELECT amount
        FROM budgets
        WHERE month = ?
    """, (month,))

    result = cursor.fetchone()

    if result:
        budget = result[0]
    else:
        budget = 0

    conn.close()

    # Calculations
    remaining_balance = total_income - total_expenses

    if budget > 0:
        budget_remaining = budget - total_expenses
    else:
        budget_remaining = 0

    # Display results
    print("\n" + "=" * 50)
    print(f"        FINANCIAL SUMMARY - {month}")
    print("=" * 50)

    print(f"Total Income       : ₹{total_income:.2f}")
    print(f"Total Expenses     : ₹{total_expenses:.2f}")
    print(f"Remaining Balance  : ₹{remaining_balance:.2f}")

    print("-" * 50)

    if budget > 0:

        print(f"Monthly Budget     : ₹{budget:.2f}")
        print(f"Budget Remaining   : ₹{budget_remaining:.2f}")

        if budget_remaining < 0:
            print("\n⚠ WARNING: Monthly budget exceeded!")

            print(
                f"You exceeded your budget by "
                f"₹{abs(budget_remaining):.2f}"
            )

        else:
            print("\n✓ You are within your monthly budget.")

    else:
        print("Monthly Budget     : Not set")

    print("=" * 50)
    print()


# ============================================================
# DELETE EXPENSE
# ============================================================

def delete_expense():
    """Delete an expense using its ID."""

    print("\n========== DELETE EXPENSE ==========")

    # Display expenses first
    view_all_expenses()

    try:
        exp_id = int(
            input("Enter the ID of the expense to delete: ")
        )

    except ValueError:
        print("Invalid ID. Please enter a number.\n")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (exp_id,)
    )

    expense = cursor.fetchone()

    if expense is None:
        print(
            f"No expense found with ID {exp_id}.\n"
        )
        conn.close()
        return

    # Delete expense
    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (exp_id,)
    )

    conn.commit()
    conn.close()

    print("Expense deleted successfully! ✓\n")


# ============================================================
# MAIN MENU
# ============================================================

def print_menu():
    """Display the main menu."""

    print("=" * 50)
    print("              EXPENSE TRACKER")
    print("=" * 50)

    print("1. Add Expense")
    print("2. Add Income")
    print("3. View All Expenses")
    print("4. View Expenses by Category")
    print("5. Monthly Expense Summary")
    print("6. Set Monthly Budget")
    print("7. View Monthly Balance")
    print("8. Delete Expense")
    print("9. Exit")

    print("=" * 50)


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():
    """Start the Expense Tracker application."""

    create_table()

    while True:

        print_menu()

        choice = input(
            "Enter your choice (1-9): "
        ).strip()

        if choice == "1":
            add_expense()

        elif choice == "2":
            add_income()

        elif choice == "3":
            view_all_expenses()

        elif choice == "4":
            view_by_category()

        elif choice == "5":
            monthly_summary()

        elif choice == "6":
            set_monthly_budget()

        elif choice == "7":
            show_balance()

        elif choice == "8":
            delete_expense()

        elif choice == "9":
            print(
                "\nThank you for using Expense Tracker. "
                "Goodbye! 👋"
            )
            break

        else:
            print(
                "Invalid choice. "
                "Please enter a number between 1 and 9.\n"
            )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
    