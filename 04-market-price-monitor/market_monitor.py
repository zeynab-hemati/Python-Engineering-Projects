import argparse
import os
import re
import smtplib
from decimal import Decimal
from email.message import EmailMessage

import requests
from bs4 import BeautifulSoup


def parse_price(text):
    match = re.search(r"\d[\d,]*(?:\.\d+)?", text)
    if not match:
        raise ValueError("No number found in selected element.")
    return Decimal(match.group().replace(",", ""))


def send_email(subject, body):
    host = os.environ.get("SMTP_HOST")
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    recipient = os.environ.get("ALERT_TO")

    if not all((host, user, password, recipient)):
        return False

    message = EmailMessage()
    message["From"] = user
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP_SSL(host, 465, timeout=15) as server:
        server.login(user, password)
        server.send_message(message)

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Check a publicly accessible product price"
    )
    parser.add_argument("url")
    parser.add_argument("css_selector")
    parser.add_argument("threshold", type=Decimal)
    args = parser.parse_args()

    if not args.url.startswith(("https://", "http://")):
        parser.error("URL must start with http:// or https://")
    if args.threshold < 0:
        parser.error("Threshold must not be negative.")

    try:
        response = requests.get(
            args.url,
            headers={"User-Agent": "PersonalPriceMonitor/1.0"},
            timeout=15,
        )
        response.raise_for_status()
        element = BeautifulSoup(response.text, "html.parser").select_one(
            args.css_selector
        )
        if element is None:
            raise ValueError("CSS selector did not match any element.")
        price = parse_price(element.get_text(" ", strip=True))
    except (requests.RequestException, ValueError) as exc:
        parser.error(str(exc))

    print(f"Observed price: {price}")
    if price <= args.threshold:
        alert = f"Price {price} is at or below {args.threshold}: {args.url}"
        print("ALERT:", alert)
        if send_email("Price threshold reached", alert):
            print("Email notification sent.")
    else:
        print("Price is above the threshold.")


if __name__ == "__main__":
    main()
