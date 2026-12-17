# Python Mission 2: Coaching Fee Book that never forgets

import csv
import json
from datetime import datetime
from pathlib import Path

# All files live in a "data" folder next to this script
DATA_DIR = Path(__file__).parent / "data"
FEES_FILE = DATA_DIR / "fees.json"
BACKUP_FILE = DATA_DIR / "fees_backup.json"
LOG_FILE = DATA_DIR / "payments.log"
CSV_FILE = DATA_DIR / "fee_report.csv"

DATA_DIR.mkdir(exist_ok=True)  # create the folder if it doesn't exist


# 1. Load data when the program starts
def load_data():
    try:
        with open(FEES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("File is corrupted, starting a new fee book")
        # Bonus: keep the broken file as a backup instead of deleting it
        FEES_FILE.replace(BACKUP_FILE)
        print(f"The broken file was saved as {BACKUP_FILE.name}")
        return {}


# 2. Save after every change
def save_data(data):
    with open(FEES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# 3. Payment log (append mode)
def log_payment(name, amount):
    time = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{time} | {name} | {amount}\n")


def read_amount(prompt):
    """Ask for a number. Raise ValueError with a clear message if it isn't one."""
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        raise ValueError("Numbers only") from None


# Menu 1: Add student
def add_student(data):
    name = input("Student name: ").strip()
    if not name:
        print("Name cannot be empty")
        return
    if name in data:
        print("A student with this name already exists")
        return
    try:
        fee = read_amount("Monthly fee: ")
        if fee <= 0:
            raise ValueError("Fee must be greater than 0")
    except ValueError as e:
        print(e)
        return
    data[name] = {"fee": fee, "paid": 0}
    save_data(data)
    print(f"{name} added (monthly fee Tk {fee})")


# Menu 2: Pay fee
def pay_fee(data):
    name = input("Student name: ").strip()
    try:
        student = data[name]  # KeyError if the name isn't in the book
        amount = read_amount("Amount: ")
        due = student["fee"] - student["paid"]
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        if amount > due:
            raise ValueError(f"Amount is more than the due (due: Tk {due})")
    except KeyError:
        print("No student with this name")
        return
    except ValueError as e:
        print(e)
        return

    student["paid"] += amount
    save_data(data)
    log_payment(name, amount)
    print(f"Tk {amount} received from {name}. Due now: Tk {due - amount}")


# Menu 3: Report
def show_report(data):
    if not data:
        print("The fee book is empty")
        return
    total_paid = 0
    total_due = 0
    for name, info in data.items():
        due = info["fee"] - info["paid"]
        print(f"{name}: fee Tk {info['fee']} | paid Tk {info['paid']} | due Tk {due}")
        total_paid += info["paid"]
        total_due += due
    print(f"-> Total paid Tk {total_paid} | Total due Tk {total_due}")


# Menu 4: CSV report
def make_csv(data):
    with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Monthly Fee", "Paid", "Due"])
        for name, info in data.items():
            writer.writerow([name, info["fee"], info["paid"], info["fee"] - info["paid"]])
    print(f"CSV report saved: {CSV_FILE}")


def main():
    data = load_data()
    while True:
        print("\n===== Fee Book =====")
        print("1. Add student")
        print("2. Pay fee")
        print("3. Show report")
        print("4. Make CSV report")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            add_student(data)
        elif choice == "2":
            pay_fee(data)
        elif choice == "3":
            show_report(data)
        elif choice == "4":
            make_csv(data)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Please choose 0-4")


if __name__ == "__main__":
    main()