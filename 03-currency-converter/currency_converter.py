import argparse
from decimal import Decimal, InvalidOperation

import requests


def main():
    parser = argparse.ArgumentParser(
        description="Convert using the latest published Frankfurter rate"
    )
    parser.add_argument("amount")
    parser.add_argument("from_currency")
    parser.add_argument("to_currency")
    args = parser.parse_args()

    try:
        amount = Decimal(args.amount)
        if not amount.is_finite() or amount < 0:
            raise InvalidOperation
    except InvalidOperation:
        parser.error("Amount must be a non-negative finite number.")

    source = args.from_currency.upper()
    target = args.to_currency.upper()

    if source == target:
        print(f"{amount:.2f} {source} = {amount:.2f} {target}")
        return

    try:
        response = requests.get(
            "https://api.frankfurter.app/latest",
            params={"from": source, "to": target},
            timeout=15,
        )
        response.raise_for_status()
        payload = response.json()
        rate = Decimal(str(payload["rates"][target]))
    except (requests.RequestException, KeyError, ValueError) as exc:
        parser.error(f"Could not obtain a published rate: {exc}")

    result = amount * rate
    print(f"Rate date: {payload['date']}")
    print(f"{amount:.2f} {source} = {result:.2f} {target}")
    print("Rates are published reference rates, not live trading quotes.")


if __name__ == "__main__":
    main()
