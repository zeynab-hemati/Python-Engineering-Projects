import argparse
import base64
import getpass
import json
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


VAULT_PATH = Path(__file__).with_name("vault.json")
ITERATIONS = 600_000


def make_cipher(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
    return Fernet(key)


def load_vault(password):
    if not VAULT_PATH.exists():
        salt = os.urandom(16)
        return {}, salt, make_cipher(password, salt)

    document = json.loads(VAULT_PATH.read_text(encoding="utf-8"))
    salt = base64.b64decode(document["salt"])
    cipher = make_cipher(password, salt)

    try:
        plaintext = cipher.decrypt(document["data"].encode("ascii"))
    except InvalidToken as exc:
        raise ValueError("Wrong master password or damaged vault.") from exc

    return json.loads(plaintext), salt, cipher


def save_vault(records, salt, cipher):
    plaintext = json.dumps(records, ensure_ascii=False).encode("utf-8")
    document = {
        "salt": base64.b64encode(salt).decode("ascii"),
        "data": cipher.encrypt(plaintext).decode("ascii"),
    }
    temporary = VAULT_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(document), encoding="utf-8")
    os.replace(temporary, VAULT_PATH)


def main():
    parser = argparse.ArgumentParser(description="Local encrypted password vault")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add")
    add.add_argument("service")
    add.add_argument("username")

    get = commands.add_parser("get")
    get.add_argument("service")

    commands.add_parser("list")

    delete = commands.add_parser("delete")
    delete.add_argument("service")

    args = parser.parse_args()
    password = getpass.getpass("Master password: ")

    if not password:
        parser.error("Master password cannot be empty.")

    if not VAULT_PATH.exists() and args.command != "add":
        parser.error("Vault does not exist. Use 'add' first.")

    try:
        records, salt, cipher = load_vault(password)
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        parser.error(str(exc))

    if args.command == "add":
        secret = getpass.getpass("Password to store: ")
        if not secret:
            parser.error("Stored password cannot be empty.")
        records[args.service] = {"username": args.username, "password": secret}
        save_vault(records, salt, cipher)
        print("Credential saved.")

    elif args.command == "get":
        record = records.get(args.service)
        if record is None:
            parser.error("Service not found.")
        print("Username:", record["username"])
        print("Password:", record["password"])

    elif args.command == "list":
        for service in sorted(records):
            print(service)

    elif args.command == "delete":
        if args.service not in records:
            parser.error("Service not found.")
        del records[args.service]
        save_vault(records, salt, cipher)
        print("Credential deleted.")


if __name__ == "__main__":
    main()
