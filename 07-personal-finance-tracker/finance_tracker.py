import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


DB_PATH = Path(__file__).with_name("finance.db")


def connect():
    return sqlite3.connect(DB_PATH)


def initialize():
    with closing(connect()) as db:
        with db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS transactions ("
                "id INTEGER PRIMARY KEY, entry_date TEXT NOT NULL, "
                "kind TEXT NOT NULL, category TEXT NOT NULL, "
                "amount_cents INTEGER NOT NULL)"
            )


def to_cents(value):
    amount = Decimal(value)
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be positive and finite.")
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise ValueError("Use at most two decimal places.")
    return int(cents)


def main():
    parser = argparse.ArgumentParser(description="Personal finance tracker")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add")
    add.add_argument("kind", choices=["income", "expense"])
    add.add_argument("category")
    add.add_argument("amount")
    add.add_argument("--date", default=date.today().isoformat())

    commands.add_parser("list")
    commands.add_parser("summary")

    export = commands.add_parser("export")
    export.add_argument("output", type=Path)

    args = parser.parse_args()
    initialize()

    if args.command == "add":
        try:
            date.fromisoformat(args.date)
            cents = to_cents(args.amount)
        except (ValueError, InvalidOperation) as exc:
            parser.error(str(exc))

        with closing(connect()) as db:
            with db:
                db.execute(
                    "INSERT INTO transactions"
                    "(entry_date, kind, category, amount_cents)"
                    " VALUES (?, ?, ?, ?)",
                    (args.date, args.kind, args.category, cents),
                )
        print("Transaction saved.")
        return

    with closing(connect()) as db:
        rows = db.execute(
            "SELECT id, entry_date, kind, category, amount_cents "
            "FROM transactions ORDER BY entry_date, id"
        ).fetchall()

    if args.command == "list":
        for identifier, day, kind, category, cents in rows:
            print(f"{identifier} | {day} | {kind} | {category} | {cents / 100:.2f}")

    elif args.command == "summary":
        income = sum(row[4] for row in rows if row[2] == "income")
        expenses = sum(row[4] for row in rows if row[2] == "expense")
        print(f"Income:   {income / 100:.2f}")
        print(f"Expenses: {expenses / 100:.2f}")
        print(f"Balance:  {(income - expenses) / 100:.2f}")

    elif args.command == "export":
        with args.output.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "date", "kind", "category", "amount"])
            for identifier, day, kind, category, cents in rows:
                writer.writerow(
                    [identifier, day, kind, category, f"{cents / 100:.2f}"]
                )
        print(f"Exported to {args.output}")


if __name__ == "__main__":
    main()
