from datetime import datetime


class InvalidExpenseError(Exception):
    pass



class Transaction:
    def __init__(self, amount: float, category: str, date: datetime, note: str = ""):
        if amount <= 0:
            raise InvalidExpenseError("Amount must be greater than zero")

        self.amount = amount
        self.category = category
        self.date = date
        self.note = note

    def to_dict(self) -> dict:
        return {
            "amount": self.amount,
            "category": self.category,
            "date": self.date.strftime("%Y-%m-%d"),
            "note": self.note
        }
    
class Expense(Transaction):
    def __init__(self, amount: float, category: str, date: datetime, note: str = ""):
        super().__init__(amount, category, date, note)

import csv
from collections import defaultdict
from datetime import datetime
import os

class ExpenseManager:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.expenses: list[Expense] = []

    def add_expense(self, expense: Expense):
        if not isinstance(expense, Expense):
            raise InvalidExpenseError("Only Expense objects allowed")
        self.expenses.append(expense)

    # -------- CLI INPUT --------
    def take_user_input(self):
        while True:
            try:
                date_str = input("Enter date (YYYY-MM-DD): ")
                date = datetime.strptime(date_str, "%Y-%m-%d")

                category = input("Enter category: ")
                amount = float(input("Enter amount: "))
                note = input("Enter description: ")

                expense = Expense(amount, category, date, note)
                self.add_expense(expense)

                choice = input("Add another? (y/n): ").lower()
                if choice != "y":
                    break

            except ValueError:
                print("❌ Invalid date or amount format.")
            except InvalidExpenseError as e:
                print(f"❌ {e}")
    
    def save_to_csv(self):
        file_exists = os.path.exists(self.file_path)

        with open(self.file_path, "a", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["amount", "category", "date", "note"]
            )

            if not file_exists:
                writer.writeheader()

            for expense in self.expenses:
                writer.writerow(expense.to_dict())

        self.expenses.clear()  # prevent duplicates
    
    def monthly_summary_by_category(self, year: int, month: int) -> dict:
        summary = defaultdict(float)

        for expense in self.expenses:
            if expense.date.year == year and expense.date.month == month:
                summary[expense.category] += expense.amount

        return dict(summary)
    
    def total_spending(self) -> float:
        return sum(expense.amount for expense in self.expenses)
    
    
    def highest_spending_category(self):
        summary = self.category_summary()
        if not summary:
            return None
        return max(summary, key=summary.get)
    
    def category_summary(self) -> dict:
        summary = defaultdict(float)
        for expense in self.expenses:
            summary[expense.category] += expense.amount
        return dict(summary)
    
class FinanceManager:
    def __init__(self, file_path: str):
            self.file_path = file_path
            self.transactions: list[Transaction] = []
            self.load_from_csv()
    def load_from_csv(self):
        if not os.path.exists(self.file_path):
            return

        with open(self.file_path, "r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                date = datetime.strptime(row["date"], "%Y-%m-%d")
                amount = float(row["amount"])
                category = row["category"]
                note = row["note"]

                if row["type"] == "Expense":
                    self.transactions.append(
                        Expense(amount, category, date, note)
                    )
                elif row["type"] == "Income":
                    self.transactions.append(
                        Income(amount, category, date, note)
                    )
    
    def add_transaction(self, transaction: Transaction):
        if not isinstance(transaction, Transaction):
            raise InvalidTransactionError("Invalid transaction type")
        self.transactions.append(transaction)




    def save_to_csv(self):
        file_exists = os.path.exists(self.file_path)

        with open(self.file_path, "a", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["type", "amount", "category", "date", "note"]
            )

            if not file_exists:
                writer.writeheader()

            for txn in self.transactions:
                writer.writerow(txn.to_dict())



    def net_balance(self) -> float:
        income = sum(
            t.amount for t in self.transactions if isinstance(t, Income)
        )
        expense = sum(
            t.amount for t in self.transactions if isinstance(t, Expense)
        )
        return income - expense
    

    def yearly_summary(self, year: int) -> dict:
        summary = defaultdict(float)

        for txn in self.transactions:
            if txn.date.year == year:
                key = f"{txn.__class__.__name__}:{txn.category}"
                summary[key] += txn.amount

        return dict(summary)
    

    def yearly_totals(self, year: int) -> dict:
        totals = {"income": 0.0, "expense": 0.0}

        for txn in self.transactions:
            if txn.date.year == year:
                if isinstance(txn, Income):
                    totals["income"] += txn.amount
                elif isinstance(txn, Expense):
                    totals["expense"] += txn.amount

        return totals
    















if __name__ == "__main__":
    manager = ExpenseManager("expenses.csv")
    manager.take_user_input()
    manager.save_to_csv()

    print("\nCategory Summary:", manager.category_summary())
    print("Total Spending:", manager.total_spending())
    print("Highest Spending Category:", manager.highest_spending_category())