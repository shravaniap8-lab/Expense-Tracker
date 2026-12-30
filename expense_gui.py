import math
import sqlite3
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

DB = Path(__file__).resolve().with_name("expenses.db")


def query(sql, params=()):
    with sqlite3.connect(DB) as conn:
        return conn.execute(sql, params).fetchall()


def setup():
    query("CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, amount REAL NOT NULL, category TEXT NOT NULL, date TEXT NOT NULL, description TEXT)")
    query("CREATE TABLE IF NOT EXISTS income (id INTEGER PRIMARY KEY AUTOINCREMENT, amount REAL NOT NULL, source TEXT NOT NULL, date TEXT NOT NULL)")
    query("CREATE TABLE IF NOT EXISTS budgets (id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT UNIQUE NOT NULL, amount REAL NOT NULL)")


class Tracker:
    def __init__(self, root):
        self.root = root
        root.title("Expense Tracker")
        root.geometry("820x540")
        self.month = tk.StringVar(value=date.today().strftime("%Y-%m"))
        self.kind = tk.StringVar(value="Expense")
        self.amount = tk.StringVar()
        self.category = tk.StringVar()
        self.day = tk.StringVar(value=date.today().isoformat())
        self.description = tk.StringVar()
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Expense Tracker", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        summary = ttk.Frame(frame)
        summary.pack(fill="x", pady=12)
        ttk.Label(summary, text="Month (YYYY-MM)").pack(side="left")
        ttk.Entry(summary, textvariable=self.month, width=10).pack(side="left", padx=8)
        ttk.Button(summary, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(summary, text="Set budget", command=self.budget).pack(side="left", padx=8)
        self.totals = ttk.Label(frame, font=("Segoe UI", 11))
        self.totals.pack(anchor="w", pady=(0, 12))
        form = ttk.LabelFrame(frame, text="Add a transaction", padding=10)
        form.pack(fill="x")
        fields = [("Type", self.kind), ("Amount", self.amount), ("Category / source", self.category), ("Date", self.day), ("Description", self.description)]
        for col, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=col, sticky="w", padx=4)
            widget = ttk.Combobox(form, textvariable=var, values=("Expense", "Income"), state="readonly", width=9) if col == 0 else ttk.Entry(form, textvariable=var, width=15)
            widget.grid(row=1, column=col, sticky="ew", padx=4, pady=4)
            form.columnconfigure(col, weight=1)
        ttk.Button(form, text="Add", command=self.add).grid(row=2, column=0, sticky="w", padx=4, pady=5)
        self.tree = ttk.Treeview(frame, columns=("type", "date", "amount", "category", "description"), show="headings")
        for key in self.tree["columns"]:
            self.tree.heading(key, text=key.title())
            self.tree.column(key, width=120, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=12)
        ttk.Button(frame, text="Delete selected", command=self.delete).pack(anchor="e")
        self.records = {}
        self.refresh()

    def valid_month(self):
        try:
            value = self.month.get()
            if len(value) != 7 or date.fromisoformat(value + "-01").strftime("%Y-%m") != value:
                raise ValueError
            return value
        except ValueError:
            messagebox.showerror("Invalid month", "Enter a month as YYYY-MM.")
            return None

    def refresh(self):
        month = self.valid_month()
        if not month:
            return
        expenses = query("SELECT id,date,amount,category,description FROM expenses WHERE substr(date,1,7)=?", (month,))
        income = query("SELECT id,date,amount,source FROM income WHERE substr(date,1,7)=?", (month,))
        spent = sum(r[2] for r in expenses)
        earned = sum(r[2] for r in income)
        budgets = query("SELECT amount FROM budgets WHERE month=?", (month,))
        budget = f"₹{budgets[0][0]:.2f}" if budgets else "Not set"
        self.totals.config(text=f"Income ₹{earned:.2f}    Expenses ₹{spent:.2f}    Balance ₹{earned-spent:.2f}    Budget {budget}")
        self.tree.delete(*self.tree.get_children())
        self.records.clear()
        rows = [("Expense", r[0], r[1], r[2], r[3], r[4] or "") for r in expenses]
        rows += [("Income", r[0], r[1], r[2], r[3], "") for r in income]
        for kind, ident, day, amount, category, desc in sorted(rows, key=lambda r: r[2], reverse=True):
            item = self.tree.insert("", "end", values=(kind, day, f"₹{amount:.2f}", category, desc))
            self.records[item] = (kind, ident)

    def add(self):
        try:
            amount = float(self.amount.get())
            if not math.isfinite(amount) or amount <= 0:
                raise ValueError
            day = date.fromisoformat(self.day.get()).isoformat()
            category = self.category.get().strip()
            if not category:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid entry", "Enter a positive amount, category and date as YYYY-MM-DD.")
            return
        if self.kind.get() == "Expense":
            query("INSERT INTO expenses(amount,category,date,description) VALUES(?,?,?,?)", (amount, category, day, self.description.get()))
        else:
            query("INSERT INTO income(amount,source,date) VALUES(?,?,?)", (amount, category, day))
        self.amount.set("")
        self.category.set("")
        self.description.set("")
        self.month.set(day[:7])
        self.refresh()

    def budget(self):
        month = self.valid_month()
        if not month:
            return
        amount = simpledialog.askfloat("Monthly budget", f"Budget for {month}:", minvalue=0.01)
        if amount is None or not math.isfinite(amount):
            return
        query("INSERT INTO budgets(month,amount) VALUES(?,?) ON CONFLICT(month) DO UPDATE SET amount=excluded.amount", (month, amount))
        self.refresh()

    def delete(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a row", "Select a transaction first.")
            return
        if messagebox.askyesno("Delete", "Delete this transaction permanently?"):
            kind, ident = self.records[selected[0]]
            table = "expenses" if kind == "Expense" else "income"
            query(f"DELETE FROM {table} WHERE id=?", (ident,))
            self.refresh()


if __name__ == "__main__":
    setup()
    root = tk.Tk()
    Tracker(root)
    root.mainloop()
